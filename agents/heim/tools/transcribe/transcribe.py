"""Transcribes the speech in video and audio files to SubRip (.srt) on the computer, with KB-Whisper.

    python transcribe.py <folder or file> <out folder> [--model KBLab/kb-whisper-medium] [--lang sv|en|auto]
                         [--words] [--device auto|gpu|cpu] [--start <s>] [--end <s>]

Each file gets <out>/<stem>.srt. A file that already has an .srt is skipped, so a run can be stopped and started
again. A file without speech gets an empty .srt, so it is not run again. --words also writes <stem>.words.json
(start, end, word), which an edit cuts on. --start and --end transcribe only that part of a single file (seconds),
with times counted from the file's start. The audio is taken out with ffmpeg to a temporary wav; nothing is ever
written next to the source files.

--device auto (default): the graphics card when possible. Intel graphics run the model in OpenVINO, the same path,
model and speech detection (VAD) as meeting-live's refine.py, in pieces of at most 28 seconds, so only speech is
transcribed. It runs in a child process, so a native crash there costs nothing: without a graphics card, or when it
fails or crashes, the processor (faster-whisper, int8) takes the files that are left.

Exit codes: 0 done, 2 bad arguments or a missing source, 3 (only with --device gpu) no graphics card.
"""
import argparse, json, os, subprocess, sys, tempfile, time
from pathlib import Path

MEETING_LIVE = Path(__file__).resolve().parents[1] / "meeting-live"   # Heim's tool, next to this one
CHILD = "HEIM_TRANSCRIBE_GPU_CHILD"

MEDIA = {".mp4", ".mov", ".mts", ".m2ts", ".mxf", ".avi", ".mkv", ".webm", ".wav", ".mp3", ".m4a", ".aac", ".flac"}


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def load_gpu(a):
    """The OpenVINO pipeline on Intel graphics, or None (no graphics card, packages missing)."""
    try:
        sys.path.insert(0, str(MEETING_LIVE))
        import refine  # the same model folder, VAD and graphics check as the meeting transcript
        if not refine.gpu_available():
            return None
        import openvino_genai
        kw = {"word_timestamps": True} if a.words else {}
        pipe = openvino_genai.WhisperPipeline(str(refine.ov_model_dir(a.model)), "GPU", **kw)
        print("Transcribing on the graphics card (OpenVINO)", flush=True)
        return pipe, refine
    except Exception as e:
        print(f"The graphics card cannot be used ({e}); running on the processor", flush=True)
        return None


def transcribe_gpu(gpu, wav: Path, lang: str, words: bool):
    """The speech (VAD) in pieces of at most 28 s on the graphics card. Segments with .start .end .text .words."""
    import wave
    from types import SimpleNamespace as NS
    import numpy as np
    pipe, refine = gpu
    w = wave.open(str(wav))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    cfg = pipe.get_generation_config()
    cfg.task, cfg.return_timestamps = "transcribe", True
    if lang != "auto":
        cfg.language = f"<|{lang}|>"
    if words:
        cfg.word_timestamps = True
    rate, pad, segs = 16000, 3200, []
    for a0, b0 in refine.speech_chunks(x):
        s0 = max(0, a0 - pad)
        off = s0 / rate
        r = pipe.generate(x[s0:b0 + pad].tolist(), cfg)
        ws = [NS(start=off + v.start_ts, end=off + v.end_ts, word=v.word) for v in (getattr(r, "words", None) or [])]
        for c in (r.chunks or [NS(start_ts=0.0, end_ts=(b0 + pad - s0) / rate, text=r.texts[0])]):
            if not c.text.strip():
                continue
            st, en = off + c.start_ts, off + (c.end_ts if c.end_ts > c.start_ts else c.start_ts)
            mine = [v for v in ws if st - 0.05 <= v.start < en + 0.05]
            segs.append(NS(start=st, end=max(en, mine[-1].end if mine else en), text=c.text, words=mine))
    return segs


def cpu_model(name):
    from faster_whisper import WhisperModel
    return WhisperModel(name, device="cpu", compute_type="int8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--model", default="KBLab/kb-whisper-medium")
    ap.add_argument("--lang", default="sv", help="sv, en … or auto")
    ap.add_argument("--words", action="store_true")
    ap.add_argument("--device", default="auto", choices=["auto", "gpu", "cpu"])
    ap.add_argument("--start", type=float, help="only from this second (a single file)")
    ap.add_argument("--end", type=float, help="only to this second (a single file)")
    a = ap.parse_args()

    if not a.source.exists():
        print(f"Not found: {a.source}", file=sys.stderr)
        return 2
    if (a.start is not None or a.end is not None) and not a.source.is_file():
        print("--start and --end take a single file", file=sys.stderr)
        return 2
    files = [a.source] if a.source.is_file() else sorted(
        p for p in a.source.rglob("*") if p.suffix.lower() in MEDIA and ".proxy." not in p.name)
    todo = [p for p in files if not (a.out / (p.stem + ".srt")).exists()]
    print(f"{len(files)} files, {len(files) - len(todo)} already transcribed, {len(todo)} left", flush=True)
    if not todo:
        return 0
    a.out.mkdir(parents=True, exist_ok=True)

    if a.device == "auto" and not os.environ.get(CHILD):
        # The graphics card in a child process: OpenVINO can crash natively (0xC0000005 on Intel graphics,
        # 2026-11-15), which Python cannot catch. Whatever the child finished is kept; the processor takes the rest.
        r = subprocess.run([sys.executable, *sys.argv[:1], *[x for x in sys.argv[1:]], "--device", "gpu"],
                           env={**os.environ, CHILD: "1"})
        if r.returncode in (0, 2):
            return r.returncode
        print(f"The graphics card stopped (exit {r.returncode}); the rest on the processor", flush=True)
        todo = [p for p in files if not (a.out / (p.stem + ".srt")).exists()]
        a.device = "cpu"

    gpu = load_gpu(a) if a.device in ("auto", "gpu") else None
    if a.device == "gpu" and gpu is None and os.environ.get(CHILD):
        return 3   # no graphics card: the parent runs it on the processor
    model = cpu_model(a.model) if gpu is None else None
    t_all = time.time()
    for i, f in enumerate(todo, 1):
        cut = [*(["-ss", str(a.start)] if a.start is not None else []), *(["-to", str(a.end)] if a.end is not None else [])]
        offset = a.start or 0.0
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "a.wav"
            r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *cut, "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
            if r.returncode or not wav.exists():
                print(f"  {f.name}: no audio", flush=True)
                (a.out / (f.stem + ".srt")).write_text("", encoding="utf-8")
                continue
            segs = None
            if gpu is not None:
                try:
                    segs = transcribe_gpu(gpu, wav, a.lang, a.words)
                except Exception as e:  # the graphics card fails: the rest on the processor
                    print(f"  graphics card: {e}; continuing on the processor", flush=True)
                    gpu, model = None, cpu_model(a.model)
            if segs is None:
                segs, _ = model.transcribe(str(wav), language=None if a.lang == "auto" else a.lang,
                                           vad_filter=True, word_timestamps=a.words)
                segs = list(segs)
        lines, words = [], []
        for n, s in enumerate(segs, 1):
            lines += [str(n), f"{ts(offset + s.start)} --> {ts(offset + s.end)}", s.text.strip(), ""]
            if a.words and s.words:
                words += [{"start": round(offset + w.start, 2), "end": round(offset + w.end, 2), "word": w.word} for w in s.words]
        part = a.out / (f.stem + ".srt.part")
        part.write_text("\n".join(lines), encoding="utf-8")
        part.replace(a.out / (f.stem + ".srt"))
        if a.words:
            (a.out / (f.stem + ".words.json")).write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
        print(f"  {i}/{len(todo)} {f.name}: {len(segs)} lines ({'graphics card' if gpu else 'processor'})", flush=True)
    print(f"Done in {time.time() - t_all:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
