"""Builds a HyperFrames film from a Heim template, the client's design system and a transcript with word times.

    python film.py build <film.json> <work folder> [--overlay] [--dry]
    python film.py sheet <video> <contact-sheet.jpg> [--every 1.0]

build writes an ordinary HyperFrames folder (index.html with the client's CSS inlined, assets/) that npx hyperframes
renders. The graphics land on the words: each box is in place when its word is heard. A phrase that is not in the
transcript, or a number that is neither spoken nor listed under "proven" with a source, stops the build. --overlay
leaves the plate out and makes the background transparent, for a graphics layer over footage in Resolve. --dry checks
film.json, the transcript and the brand files and prints the plan without writing anything.
sheet: a contact sheet of a finished film, one frame every --every seconds, four across, with the real time stamped.
The templates are in agents/heim/templates/<name>/ (index.html and template.md); film.json's keys are in template.md.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"
FILM_ROLES = ["--film-ground", "--film-ink", "--film-card", "--film-accent", "--film-accent-ink", "--film-on-plate",
              "--film-font", "--film-heavy", "--film-text", "--film-shadow", "--film-radius", "--film-line",
              "--film-margin", "--film-size-word", "--film-size-then", "--film-size-end", "--film-logo"]


class Stop(SystemExit):
    def __init__(self, msg: str, code: int = 1):
        print(msg, file=sys.stderr)
        super().__init__(code)


def norm(w: str) -> str:
    return re.sub(r"[^\w°%]", "", w.lower())


def find_phrase(words, phrase, after=0.0):
    """The first time the phrase is said after the time `after`; returns its words with their times."""
    want = [norm(w) for w in phrase.split() if norm(w)]
    toks = [(norm(w["word"]), w) for w in words if norm(w["word"])]
    for i in range(len(toks) - len(want) + 1):
        if toks[i][1]["start"] < after:
            continue
        if [t for t, _ in toks[i:i + len(want)]] == want:
            return [w for _, w in toks[i:i + len(want)]]
    raise Stop(f'The phrase "{phrase}" is not in the transcript after {after} s. The graphics show only what is said.')


def check_numbers(texts, words, proven):
    spoken = {norm(w["word"]) for w in words}
    ok = {n for p in proven for n in re.findall(r"\d+", p.get("text", "")) if p.get("source")}
    for t in texts:
        for n in re.findall(r"\d+", t):
            if not any(n in re.findall(r"\d+", s) for s in spoken) and n not in ok:
                raise Stop(f'The number {n} in "{t}" is not spoken and not listed under "proven" with a source. No invented numbers.')


def words_html(text, prefix):
    return "".join(f'<span class="w" id="{prefix}{k}">{html.escape(w)}</span>' for k, w in enumerate(text.split()))


def guard(out: Path):
    if "original" in (p.lower() for p in out.resolve().parts):
        raise Stop(f"refused: {out} is under original/; originals are never written to", 4)


def build(film_path, out, overlay, dry):
    film_path = Path(film_path).resolve()
    if not film_path.exists():
        raise Stop(f"no such film.json: {film_path}", 2)
    base = film_path.parent
    f = json.loads(film_path.read_text(encoding="utf-8"))
    tpl = TEMPLATES / f["template"] / "index.html"
    if not tpl.exists():
        raise Stop(f"The template {f['template']} is not in {TEMPLATES}", 2)
    brand = (base / f["brand"]).resolve()
    tokens, roles = brand / "tokens.css", brand / "film.css"
    for p in (tokens, roles):
        if not p.exists():
            raise Stop(f"{p} is missing. The look comes from the client's brand/design-system/; write film.css there "
                       "(the roles are in the template's template.md).", 2)
    missing = [r for r in FILM_ROLES if r not in roles.read_text(encoding="utf-8")]
    if missing:
        raise Stop(f"film.css lacks {', '.join(missing)}", 2)

    words = json.loads((base / f["words"]).read_text(encoding="utf-8"))
    fps, W, H, D = f.get("fps", 25), f.get("width", 1080), f.get("height", 1920), f["duration"]
    cuts = sorted(f.get("cuts", []))
    end_at = f["end"]["at"] if f.get("end") else D
    out = Path(out)
    guard(out)

    texts, beats, markup, copies = [], [], [], []
    if not overlay:
        copies.append((base / f["plate"], "plate.mp4"))
        markup.append('      <video id="plate" class="clip" src="assets/plate.mp4" data-start="0" '
                      f'data-duration="{D}" data-has-audio="true" data-track-index="0"></video>')

    for i, b in enumerate(f.get("beats", [])):
        hit = find_phrase(words, b["word"], b.get("after", 0.0))
        start = hit[0]["start"]
        until = b.get("until") or next((c for c in cuts if c > start), end_at)
        beat = {"word_start": round(start, 3), "until": round(until, 3)}
        texts.append(b["word"])
        if b.get("line"):
            lw = find_phrase(words, b["line"], start)
            beat["line"] = {"start": lw[0]["start"], "end": lw[-1]["end"]}
        then_html = ""
        if b.get("then"):
            tw = find_phrase(words, b["then"], start)
            beat["then"] = [{"start": w["start"]} for w in tw]
            texts.append(b["then"])
            then_html = f'<span class="then" id="b{i}-then">{words_html(b["then"], f"b{i}-t")}</span>'
        t_in = max(0.0, start - 0.5)
        dur = round(until - t_in, 3)
        y = b.get("y", 0.62)
        line_html = f'<span class="line" id="b{i}-line"></span>' if b.get("line") else ""
        markup.append(
            f'      <div id="b{i}" class="beat clip" data-start="{t_in:.3f}" data-duration="{dur}" data-track-index="{i + 1}">\n'
            f'        <div class="box" id="b{i}-box" style="top:{y * 100:.1f}%">\n'
            f'          <div id="b{i}-wrap" style="position:relative;display:inline-block">\n'
            f'            <span class="box-shadow" id="b{i}-shadow"></span><span class="box-card" id="b{i}-card"></span>\n'
            f'            <div class="box-text" id="b{i}-text">{html.escape(b["word"])}{line_html}</div>\n'
            f'          </div>\n'
            f'          {then_html}\n'
            f'        </div>\n'
            f'      </div>')
        beats.append(beat)

    end = None
    if f.get("end"):
        e = f["end"]
        for key in ("photo", "logo"):
            if e.get(key):
                copies.append((base / e[key], Path(e[key]).name))
        texts += [e.get("title", ""), e.get("sub", "")]
        end = {"at": e["at"], "title_words": e.get("title", "").split(), "sub_words": e.get("sub", "").split()}
        photo = f'<div id="end-photo-frame"><img id="end-photo" src="assets/{Path(e["photo"]).name}" alt="" ' \
                f'style="object-position:{e.get("focus", "50% 50%")}" /></div>' if e.get("photo") else ""
        logo = f'<img id="end-logo" src="assets/{Path(e["logo"]).name}" alt="" style="top:{e.get("logo_y", 0.86) * 100:.1f}%" />' if e.get("logo") else ""
        t0 = max(0.0, e["at"] - 1.0)
        markup.append(
            f'      <div id="end-host" class="clip" data-start="{t0:.3f}" data-duration="{round(D - t0, 3)}" data-track-index="9" style="position:absolute;inset:0;z-index:3">\n'
            f'        <div id="end"><div id="end-line"></div>\n'
            f'          {photo}\n'
            f'          <div id="end-text" style="top:{e.get("text_y", 0.68) * 100:.1f}%">\n'
            f'            <div id="end-title">{words_html(e.get("title", ""), "end-t")}</div>\n'
            f'            <div id="end-sub">{words_html(e.get("sub", ""), "end-s")}</div>\n'
            f'          </div>\n'
            f'          {logo}\n'
            f'        </div>\n'
            f'      </div>')

    check_numbers([t for t in texts if t], words, f.get("proven", []))
    for src, _ in copies:
        if not src.exists():
            raise Stop(f"missing: {src}", 2)

    summary = (f"{len(beats)} words on screen, end {'at ' + str(end['at']) + ' s' if end else 'none'}"
               f"{', overlay without plate' if overlay else ''}")
    if dry:
        for i, b in enumerate(beats):
            print(f"  beat {i}: \"{f['beats'][i]['word']}\" lands at {b['word_start']} s, leaves at {b['until']} s")
        print(f"dry run, nothing written: {out / 'index.html'} would get {summary}")
        return

    # The client's CSS goes into the page: HyperFrames does not find fonts in linked files and falls back to Arial
    brand_css = tokens.read_text(encoding="utf-8") + "\n" + roles.read_text(encoding="utf-8")
    (out / "assets").mkdir(parents=True, exist_ok=True)
    for src, name in copies:
        shutil.copy2(src, out / "assets" / name)
    data = {"fps": fps, "width": W, "height": H, "duration": D, "beats": beats, "end": end}
    page = tpl.read_text(encoding="utf-8")
    for k, v in {"%%LANG%%": html.escape(f.get("lang", "en")), "%%WIDTH%%": str(W), "%%HEIGHT%%": str(H), "%%DURATION%%": str(D),
                 "%%PAGE_BG%%": "transparent" if overlay else "#000", "%%BRAND_CSS%%": brand_css, "%%MARKUP%%": "\n".join(markup),
                 "%%FILM_JSON%%": json.dumps(data, ensure_ascii=False)}.items():
        page = page.replace(k, v)
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "hyperframes.json").write_text(json.dumps({"paths": {"blocks": "compositions", "assets": "assets"}}, indent=2), encoding="utf-8")
    print(f"{out / 'index.html'}: {summary}")


def sheet(video, out, every):
    """A contact sheet: one frame every `every` seconds, four across, with the time in the corner."""
    out_p = Path(out)
    guard(out_p)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True, check=True).stdout.strip())
    n = int(dur // every) + 1
    rows = -(-n // 4)
    # drawtext needs a font file on Windows (ffmpeg without fontconfig crashes otherwise)
    font = next((p for p in ("C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
                             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if Path(p).exists()), None)
    stamp = (f"drawtext=fontfile='{font.replace(':', chr(92) + ':')}':text='%{{pts\\:hms}}':x=8:y=8:fontsize=18:"
             f"fontcolor=white:box=1:boxcolor=black@0.6," if font else "")
    # the stamp is drawn before the selection, so it shows the chosen frame's real time
    vf = f"scale=270:-2,{stamp}select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{every}-0.001)',tile=4x{rows}:padding=4:color=white"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", vf, "-fps_mode", "passthrough", "-frames:v", "1", str(out_p)], check=True)
    print(out_p)


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the HyperFrames folder from film.json")
    b.add_argument("film"); b.add_argument("out")
    b.add_argument("--overlay", action="store_true", help="no plate, transparent background")
    b.add_argument("--dry", action="store_true", help="check and print the plan, write nothing")
    s = sub.add_parser("sheet", help="a contact sheet of a rendered film")
    s.add_argument("video"); s.add_argument("out"); s.add_argument("--every", type=float, default=1.0)
    a = ap.parse_args()
    build(a.film, a.out, a.overlay, a.dry) if a.cmd == "build" else sheet(a.video, a.out, a.every)
