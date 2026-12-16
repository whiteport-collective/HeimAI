"""The media worker: does the long jobs on a client's media, without AI and without a server.

    python worker.py run    --media <media root> [--every 300] [--once] [--lang sv|en|auto]
    python worker.py status --media <media root>
    python worker.py batch  <folder> [--lang sv|en|auto]
    python worker.py clean  <clip> [--out <folder>] [--words <words.json>] [--lang sv|en] [--no-render]
    python worker.py check  <clip>-cleaned.mp4 <clip>.words.json [--lang sv|en|auto]
    python worker.py cuts   <cuts.json> [--yes]

run     goes through the recordings in <media>/projects/*/<date>-<place>/ and does two kinds of job:
        1. Transcripts: every clip without one is transcribed, with the time of every word (the transcribe tool).
        2. Cleaning: every job file <project>/jobs/*.clean (one line: the clip's path under the project) cleans a
           chosen clip, and is then moved to jobs/done/. Only chosen clips are cleaned.
        Each finished job gives a line in the project's log.md. --once runs one round and stops.
status  shows what waits and what is done, per project.
batch   transcribes every clip in a folder and makes a proxy for each, without AI (run at ingest).
clean   cleans one clip now: hesitations, pure filler words, a word repeated at once and pauses over 0.6 s are taken
        out, leaving 0.15 s of air at each joint, joints on whole frames. Needs the transcript with word times.
        Writes <clip>-cleaned.mp4 (the clip's resolution and frame rate, HEVC 10-bit), -cleaned.csv (the time map
        both ways, with every removed piece), -cleaned.srt and -cleaned.xml (the same cut as an FCP 7 timeline
        against the raw clip, for Resolve: File > Import > Timeline).
check   transcribes the cleaned version again, compares it word by word with what should remain, and measures the
        sound level at each joint (loud on both sides means the joint is in the middle of speech).
cuts    cuts parts of clips into their own files, <clip>/<clip>.cut-<n>.mp4 (H.264, the clip's sound), from a list:
        [{"clip": "<path>", "cuts": [{"in": 7.75, "out": 13.75}, ...]}, ...], paths relative to the list. An existing
        cut is never overwritten: the new one gets the next version (<clip>.cut-<n>.v2.mp4). A dry run without --yes.

Everything made from a clip lies in the folder of the same name beside it:
    P1000708.MP4
    P1000708/P1000708.srt, .words.json, .proxy.mov, .cut-1.mp4, P1000708-cleaned.mp4 (+ .csv, .srt, .xml)
Originals are never touched. A job that stops is done again next round; a finished job is never redone.
Exit codes: 0 done, 2 bad arguments or a missing file, 4 a job failed.
"""
import argparse, csv, datetime as dt, json, os, re, socket, subprocess, sys, time
from collections import Counter
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
TRANSCRIBE = HERE.parent / "transcribe" / "transcribe.py"
sys.path.insert(0, str(HERE.parent / "video-reframe"))
import encoders  # noqa: E402  Heim's video-reframe tool: which H.264 encoder this computer has

VIDEO = {".mp4", ".mov", ".mts", ".m2ts", ".mxf"}
NOT_RECORDINGS = {"inbox", "media-bank", "export", "delivery", "film", "jobs", "inspiration"}
NOT_ORIGINALS = {"export", "delivery", "media-bank", "film"}
# Hesitations and pure filler words per language. Words that often carry meaning stay
# (Swedish "ju", "alltså", "typ"; English "like", "you know").
HESITATION = {
    "sv": re.compile(r"^(e+h+m*|ö+h+m*|ä+h+m*|h+m+|m+h?m+|u+h+m*|u+m+|a+h+)$"),
    "en": re.compile(r"^(u+h+m*|u+m+|e+r+m+|e+h+|h+m+|m+h?m+|a+h+)$"),
}
FILLERS = {"sv": {"liksom", "asså", "ba"}, "en": set()}
REPEAT_GAP = 0.3   # a word counts as repeated only when it follows the same word at once
PAUSE = 0.6        # longer silence than this is shortened
KEEP = 0.15        # the air left at each joint
NAME = "media-worker"


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def made_by(step: str) -> str:
    """Which computer made a file, for its metadata: results can differ between computers."""
    return f"Heim {NAME} {step}, {socket.gethostname()}"


def hevc10(bitrate="50M"):
    """HEVC Main 10 for full-resolution working copies: Apple VideoToolbox, Intel Quick Sync, or the processor."""
    if not os.environ.get("HEIM_NO_HW"):
        if encoders.MAC and encoders._works("hevc_videotoolbox"):
            return ["-c:v", "hevc_videotoolbox", "-profile:v", "main10", "-pix_fmt", "p010le", "-b:v", bitrate]
        if encoders._works("hevc_qsv"):
            return ["-c:v", "hevc_qsv", "-profile:v", "main10", "-pix_fmt", "p010le", "-b:v", bitrate,
                    "-maxrate", bitrate, "-bufsize", "100M"]
    return ["-c:v", "libx265", "-pix_fmt", "yuv420p10le", "-crf", "18", "-preset", "fast"]


def projects(media: Path):
    return sorted(p for p in (media / "projects").glob("*") if p.is_dir())


def recordings(project: Path):
    return sorted(p for p in project.iterdir()
                  if p.is_dir() and p.name not in NOT_RECORDINGS and re.match(r"\d{4}-\d{2}-\d{2}", p.name))


def is_original(p: Path) -> bool:
    """An original clip: a video file straight in the camera folder, not a proxy, a cleaned version, a cut, a .part
    file or anything inside a clip's own folder."""
    return (p.suffix.lower() in VIDEO and ".proxy." not in p.name and "-cleaned" not in p.name and ".cut-" not in p.name
            and ".part" not in p.name and p.parent.name != p.stem and not p.name.startswith(p.parent.name + ".")
            and not any(x.name in NOT_ORIGINALS for x in p.parents))


def clips(folder: Path):
    return sorted(p for p in folder.rglob("*") if p.is_file() and is_original(p))


def clip_dir(clip: Path) -> Path:
    """The folder of the same name beside the clip, where everything made from it lies."""
    return clip.parent / clip.stem


def sidecar(clip: Path, ext: str) -> Path:
    return clip_dir(clip) / (clip.stem + ext)


def log(project: Path, text: str):
    """A line at the top of the project's log.md, newest first."""
    f = project / "log.md"
    lines = f.read_text(encoding="utf-8").splitlines() if f.exists() else ["# Log", ""]
    i = next((n for n, l in enumerate(lines) if l.startswith("- ")), len(lines))
    lines.insert(i, f"- {now()[:10]} · {NAME} · {text}")
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")


def pending_transcripts(rec: Path):
    return [c for c in clips(rec) if not sidecar(c, ".srt").exists()]


def transcribe(clip: Path, lang: str) -> bool:
    clip_dir(clip).mkdir(exist_ok=True)
    r = subprocess.run([sys.executable, str(TRANSCRIBE), str(clip), str(clip_dir(clip)), "--words", "--lang", lang])
    return r.returncode == 0 and sidecar(clip, ".words.json").exists()


def probe(clip: Path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(clip)],
                       capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    rate = Fraction(v.get("r_frame_rate", "25/1"))
    return {"rate": rate, "w": int(v["width"]), "h": int(v["height"]), "dur": float(info["format"]["duration"])}


# ---------- cleaning ----------

def norm(w: str):
    return re.sub(r"[^\w]", "", w.lower())


def classify(word: str, prev: str, gap: float, lang: str):
    w = norm(word)
    if HESITATION.get(lang, HESITATION["en"]).match(w):
        return "hesitation"
    if w in FILLERS.get(lang, set()):
        return "filler"
    if w and w == prev and gap <= REPEAT_GAP:
        return "repeat"
    return None


def clean(clip: Path, out: Path | None = None, words_f: Path | None = None, lang: str = "sv", render: bool = True):
    words_f = words_f or sidecar(clip, ".words.json")
    words = json.loads(words_f.read_text(encoding="utf-8"))
    info = probe(clip)
    out = out or clip_dir(clip)
    out.mkdir(parents=True, exist_ok=True)

    cuts, keep, prev, t, seg_start = [], [], "", 0.0, None
    for w in words:
        kind = classify(w["word"], prev, w["start"] - t, lang)
        prev = norm(w["word"])
        if kind:
            cuts.append((w["start"], w["end"], w["word"].strip(), kind))
            if seg_start is not None:
                keep.append((seg_start, min(w["start"], t + KEEP)))
                seg_start = None
            t = w["end"]
            continue
        if seg_start is None:
            seg_start = max(0.0, w["start"] - KEEP) if keep or w["start"] > KEEP else 0.0
        elif w["start"] - t > PAUSE:
            keep.append((seg_start, t + KEEP))
            cuts.append((t + KEEP, w["start"] - KEEP, "", f"pause {w['start'] - t:.1f} s"))
            seg_start = w["start"] - KEEP
        t = w["end"]
    if seg_start is not None:
        keep.append((seg_start, min(info["dur"], t + KEEP)))
    fps = float(info["rate"])                      # joints on whole frames, so picture, sound and map agree
    snap = lambda s: round(s * fps) / fps
    keep = [(snap(a), snap(b)) for a, b in keep if snap(b) > snap(a)]

    rows, pos = [], 0.0                            # the time map: raw time <-> cleaned time
    for a, b in keep:
        rows.append({"kind": "keep", "start_raw": round(a, 2), "end_raw": round(b, 2),
                     "start_cleaned": round(pos, 2), "end_cleaned": round(pos + b - a, 2), "word": "", "reason": ""})
        pos += b - a
    for a, b, word, why in cuts:
        rows.append({"kind": "cut", "start_raw": round(a, 2), "end_raw": round(b, 2),
                     "start_cleaned": "", "end_cleaned": "", "word": word, "reason": why})
    rows.sort(key=lambda r: r["start_raw"])
    base = out / f"{clip.stem}-cleaned"
    with open(f"{base}.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["kind", "start_raw", "end_raw", "start_cleaned", "end_cleaned", "word", "reason"])
        wr.writeheader(); wr.writerows(rows)
    Path(f"{base}.xml").write_text(xmeml(clip, info, keep, cuts), encoding="utf-8")
    Path(f"{base}.srt").write_text(cleaned_srt(words, keep), encoding="utf-8")
    if render:
        render_cleaned(clip, keep, Path(f"{base}.mp4"))
    return {"clip": clip.name, "kept": len(keep), "cut": len(cuts), "seconds_cut": round(info["dur"] - pos, 1),
            "csv": f"{base}.csv", "xml": f"{base}.xml", "mp4": f"{base}.mp4" if render else ""}


def to_cleaned(t: float, keep):
    """Raw time -> time in the cleaned version, or None when that time is cut."""
    pos = 0.0
    for a, b in keep:
        if a <= t <= b:
            return pos + t - a
        pos += b - a
    return None


def srt_time(t):
    return f"{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02},{int(round(t % 1 * 1000)) % 1000:03}"


def cleaned_srt(words, keep, max_words=8, gap=0.6):
    """Subtitles for the cleaned version: the kept words, at their cleaned times."""
    lines, cur = [], []
    for w in words:
        s, e = to_cleaned(w["start"], keep), to_cleaned(w["end"], keep)
        if s is None or e is None:
            continue
        if cur and (len(cur) >= max_words or s - cur[-1][1] > gap or cur[-1][2].rstrip().endswith((".", "?", "!"))):
            lines.append(cur); cur = []
        cur.append((s, e, w["word"]))
    if cur:
        lines.append(cur)
    return "".join(f"{n}\n{srt_time(l[0][0])} --> {srt_time(l[-1][1])}\n{''.join(x[2] for x in l).strip()}\n\n"
                   for n, l in enumerate(lines, 1))


def render_cleaned(clip: Path, keep, mp4: Path):
    """Renders the cleaned version as one continuous clip, in the clip's resolution and frame rate: one pass with
    select/aselect, through a .part file renamed when done."""
    expr = "+".join(f"between(t,{a:.4f},{b - 0.0005:.4f})" for a, b in keep)
    script = mp4.with_suffix(".filter.txt")
    script.write_text(f"[0:v]select='{expr}',setpts=N/FRAME_RATE/TB[v];[0:a]aselect='{expr}',asetpts=N/SR/TB[a]",
                      encoding="utf-8")
    part = mp4.with_name(mp4.stem + ".part.mp4")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(clip), "-/filter_complex", str(script),
           "-map", "[v]", "-map", "[a]", *hevc10("50M"), "-tag:v", "hvc1", "-c:a", "aac", "-b:a", "320k",
           "-map_metadata", "0", "-metadata", f"comment={made_by('clean')}", "-movflags", "+faststart", str(part)]
    try:
        subprocess.run(cmd, check=True)
        os.replace(part, mp4)
    finally:
        script.unlink(missing_ok=True)
        part.unlink(missing_ok=True)


def xml_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def xmeml(clip: Path, info, keep, cuts):
    """FCP 7 XML, which DaVinci Resolve and Premiere read (File > Import > Timeline)."""
    rate = info["rate"]
    ntsc = rate.denominator == 1001
    tb = round(float(rate))
    fr = lambda s: int(round(s * float(rate)))
    url = "file://localhost/" + quote(clip.resolve().as_posix(), safe="/:")
    name = xml_escape(clip.name)
    rate_x = f"<rate><timebase>{tb}</timebase><ntsc>{'TRUE' if ntsc else 'FALSE'}</ntsc></rate>"
    file_x = (f'<file id="f1"><name>{name}</name><pathurl>{url}</pathurl>{rate_x}<duration>{fr(info["dur"])}</duration>'
              f'<media><video><samplecharacteristics><width>{info["w"]}</width><height>{info["h"]}</height></samplecharacteristics></video>'
              f'<audio><channelcount>2</channelcount></audio></media></file>')
    vid, aud, markers, pos = [], [], [], 0
    for n, (a, b) in enumerate(keep, 1):
        ln = fr(b) - fr(a)
        f = file_x if n == 1 else '<file id="f1"/>'
        vid.append(f"<clipitem id=\"v{n}\"><name>{xml_escape(clip.stem)} {n}</name>{rate_x}<start>{pos}</start><end>{pos + ln}</end>"
                   f"<in>{fr(a)}</in><out>{fr(b)}</out>{f}</clipitem>")
        aud.append(f"<clipitem id=\"a{n}\"><name>{xml_escape(clip.stem)} {n}</name>{rate_x}<start>{pos}</start><end>{pos + ln}</end>"
                   f"<in>{fr(a)}</in><out>{fr(b)}</out><file id=\"f1\"/><sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>")
        pos += ln
        if n < len(keep):
            nxt = keep[n][0]
            what = ", ".join((c[2] or c[3]) for c in cuts if b - KEEP <= c[0] < nxt + KEEP) or "pause"
            markers.append(f"<marker><name>cut: {xml_escape(what)}</name><comment>raw {b:.2f} to {nxt:.2f} s</comment>"
                           f"<in>{pos}</in><out>-1</out></marker>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence>'
            f"<name>{xml_escape(clip.stem)} cleaned</name>{rate_x}<duration>{pos}</duration>{''.join(markers)}"
            f"<media><video><format><samplecharacteristics>{rate_x}<width>{info['w']}</width><height>{info['h']}</height></samplecharacteristics></format>"
            f"<track>{''.join(vid)}</track></video><audio><track>{''.join(aud)}</track></audio></media></sequence></xmeml>\n")


def check(cleaned: Path, words_f: Path, map_f: Path, lang: str):
    """Listens to a cleaned version: transcribes it again, compares with the words that should remain, and measures
    the sound level at each joint (loud on both sides means the joint is in the middle of speech)."""
    import array, difflib, math, tempfile, wave
    words = json.loads(words_f.read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(map_f, encoding="utf-8")))
    keep = [(float(r["start_raw"]), float(r["end_raw"])) for r in rows if r["kind"] == "keep"]
    removed = Counter(r["word"].strip().lower() for r in rows if r["kind"] == "cut" and r["word"].strip())
    expected = [norm(w["word"]) for w in words if to_cleaned((w["start"] + w["end"]) / 2, keep) is not None]
    expected = [w for w in expected if w]
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([sys.executable, str(TRANSCRIBE), str(cleaned), td, "--words", "--lang", lang], capture_output=True)
        wf = Path(td) / (cleaned.stem + ".words.json")
        heard = [w for w in (norm(x["word"]) for x in json.loads(wf.read_text(encoding="utf-8"))) if w] if wf.exists() else []
        wav = Path(td) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(cleaned), "-ac", "1", "-ar", "16000", str(wav)], check=True)
        with wave.open(str(wav)) as w:
            pcm = array.array("h", w.readframes(w.getnframes()))
    sm = difflib.SequenceMatcher(a=expected, b=heard, autojunk=False)
    lost = [" ".join(expected[i1:i2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("delete", "replace")]

    def db(t0, t1):
        seg = pcm[max(0, int(t0 * 16000)):int(t1 * 16000)]
        if not seg:
            return -99.0
        rms = math.sqrt(sum(x * x for x in seg) / len(seg)) or 1
        return 20 * math.log10(rms / 32768)

    levels = sorted(db(i * 0.5, i * 0.5 + 0.5) for i in range(int(len(pcm) / 16000 / 0.5)))
    loud = levels[int(len(levels) * 0.7)] if levels else -20   # the clip's typical speech level
    joints, pos, hot = 0, 0.0, []
    for a, b in keep[:-1]:
        pos += b - a
        joints += 1
        if db(pos - 0.06, pos - 0.01) > loud - 6 and db(pos + 0.01, pos + 0.06) > loud - 6:
            hot.append(round(pos, 2))
    return {"clip": cleaned.name, "words_expected": len(expected), "words_heard": len(heard),
            "similarity": round(sm.ratio(), 3), "words_missing": lost[:15], "joints": joints,
            "joints_in_speech": hot, "words_cut": dict(removed.most_common())}


# ---------- at ingest ----------

def proxy(clip: Path, dst: Path, height: int = 1080):
    """An H.264 proxy 1080 high (the aspect kept), a keyframe every twelfth frame, on the graphics chip when it can."""
    if dst.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    part = dst.with_name(dst.stem + ".part.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", f"scale=-2:{height}", *encoders.h264(23),
                    "-g", "12", "-c:a", "aac", "-b:a", "160k", "-map_metadata", "0", str(part)], check=True)
    os.replace(part, dst)


def batch(src: Path, lang: str):
    """Transcribes every clip in a folder and makes a proxy for each, in the clip's folder, without AI. What exists
    is skipped. Cleaning is done only for chosen clips."""
    todo = clips(src)
    failed = 0
    for n, clip in enumerate(todo, 1):
        t0 = time.time()
        ok = sidecar(clip, ".words.json").exists() or transcribe(clip, lang)
        failed += not ok
        print(f"{n}/{len(todo)} {clip.name}: {'transcribed' if ok else 'the transcript failed'} ({time.time() - t0:.0f} s)", flush=True)
    for clip in todo:
        try:
            proxy(clip, sidecar(clip, ".proxy.mov"))
        except subprocess.CalledProcessError as e:
            failed += 1
            print(f"{clip.name}: the proxy failed ({e})", flush=True)
    print(f"{now()} done: {len(todo)} clips in {src}, transcript and proxy in the folder beside each clip", flush=True)
    return 4 if failed else 0


# ---------- cuts ----------

def free_name(out: Path) -> Path:
    """out, or the next version beside it when out exists: an existing file is never overwritten or moved."""
    if not out.exists():
        return out
    n = 2
    while out.with_name(f"{out.stem}.v{n}{out.suffix}").exists():
        n += 1
    return out.with_name(f"{out.stem}.v{n}{out.suffix}")


def cuts(listfile: Path, apply: bool):
    items = json.loads(listfile.read_text(encoding="utf-8"))
    plan = []
    for item in items:
        clip = (listfile.parent / item["clip"]).resolve()
        if not clip.is_file():
            print(f"No such clip: {clip}")
            return 2
        for k, c in enumerate([c for c in item.get("cuts", []) if not c.get("off")], 1):
            if c.get("out") is None:
                continue
            plan.append((clip, float(c["in"]), float(c["out"]), free_name(sidecar(clip, f".cut-{k}.mp4"))))
    for clip, t0, t1, out in plan:
        print(f"{clip.name} {t0:.2f} to {t1:.2f} s -> {out.parent.name}/{out.name}")
    if not apply:
        print(f"Dry run: {len(plan)} cuts. Run again with --yes to make them.")
        return 0
    for clip, t0, t1, out in plan:
        out.parent.mkdir(exist_ok=True)
        part = out.with_name(out.stem + ".part.mp4")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(clip),
                            *encoders.h264(18), "-c:a", "aac", "-b:a", "192k", "-metadata", f"comment={made_by('cuts')}",
                            "-movflags", "+faststart", str(part)], capture_output=True, text=True)
        if r.returncode:
            part.unlink(missing_ok=True)
            print(f"{clip.name}: the cut failed: {r.stderr[-300:]}")
            return 4
        os.replace(part, out)
    print(f"Done: {len(plan)} cuts.")
    return 0


# ---------- the job queue ----------

def clean_jobs(project: Path):
    d = project / "jobs"
    return sorted(d.glob("*.clean")) if d.is_dir() else []


def run_once(media: Path, lang: str):
    done = 0
    for project in projects(media):
        for rec in recordings(project):
            ok = [c for c in pending_transcripts(rec) if transcribe(c, lang)]
            if ok:
                log(project, f"Transcripts: {rec.name}, {len(ok)} clips ({', '.join(c.name for c in ok[:5])}{' …' if len(ok) > 5 else ''})")
                done += len(ok)
        for job in clean_jobs(project):
            clip = project / job.read_text(encoding="utf-8").strip().replace("\\", "/")
            try:
                if not sidecar(clip, ".words.json").exists():
                    transcribe(clip, lang)
                r = clean(clip, lang=lang if lang in HESITATION else "sv")
            except Exception as e:  # the job stays and is done again next round
                print(f"{job.name}: {e}", flush=True)
                continue
            (project / "jobs" / "done").mkdir(exist_ok=True)
            os.replace(job, project / "jobs" / "done" / job.name)
            log(project, f"Cleaned: {r['clip']}, {r['cut']} pieces out ({r['seconds_cut']} s), timeline in "
                         f"{Path(r['xml']).parent.name}/{Path(r['xml']).name}")
            done += 1
    return done


def status(media: Path):
    for project in projects(media):
        recs = recordings(project)
        n_clips = sum(len(clips(r)) for r in recs)
        n_todo = sum(len(pending_transcripts(r)) for r in recs)
        jobs = clean_jobs(project)
        if n_clips or jobs:
            print(f"{project.name}: {n_clips} clips, {n_clips - n_todo} transcribed, {n_todo} waiting, "
                  f"{len(jobs)} cleaning jobs waiting")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    langs = ["sv", "en", "auto"]
    r = sub.add_parser("run", help="the job queue, every --every seconds")
    r.add_argument("--media", type=Path, required=True, help="the media root, as this computer sees it")
    r.add_argument("--every", type=int, default=300); r.add_argument("--once", action="store_true")
    r.add_argument("--lang", default="sv", choices=langs)
    s = sub.add_parser("status", help="what waits, per project"); s.add_argument("--media", type=Path, required=True)
    b = sub.add_parser("batch", help="transcripts and proxies for a folder"); b.add_argument("src", type=Path)
    b.add_argument("--lang", default="sv", choices=langs)
    c = sub.add_parser("clean", help="clean one clip"); c.add_argument("clip", type=Path)
    c.add_argument("--out", type=Path); c.add_argument("--words", type=Path)
    c.add_argument("--lang", default="sv", choices=["sv", "en"]); c.add_argument("--no-render", action="store_true")
    k = sub.add_parser("check", help="listen to a cleaned version"); k.add_argument("cleaned", type=Path); k.add_argument("words", type=Path)
    k.add_argument("--lang", default="sv", choices=langs)
    u = sub.add_parser("cuts", help="cut parts of clips into their own files"); u.add_argument("list", type=Path)
    u.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    for attr in ("src", "clip", "cleaned", "words", "list", "media"):
        p = getattr(a, attr, None)
        if p is not None and not p.exists():
            print(f"No such file or folder: {p}")
            return 2
    if a.cmd == "check":
        print(json.dumps(check(a.cleaned, a.words, a.cleaned.with_suffix(".csv"), a.lang), ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "batch":
        return batch(a.src, a.lang)
    if a.cmd == "status":
        return status(a.media)
    if a.cmd == "clean":
        print(json.dumps(clean(a.clip, a.out, a.words, a.lang, not a.no_render), ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "cuts":
        return cuts(a.list, a.yes)
    while True:
        n = run_once(a.media, a.lang)
        print(f"{now()} round done, {n} jobs", flush=True)
        if a.once:
            return 0
        time.sleep(a.every)


if __name__ == "__main__":
    sys.exit(main())
