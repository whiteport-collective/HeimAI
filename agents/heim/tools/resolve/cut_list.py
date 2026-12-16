"""A cut list, checked against the transcripts and laid as a timeline in the project's Resolve project
(skills/film-assembly, the radio cut; skills/video-edit, a talk's highlights):

    python cut_list.py segments <stem>.words.json ... [--pause 0.7] [--max-seconds 30]
    python cut_list.py check <cut list> [--project "<media>/projects/<project>"] [--words <stem>.words.json ...]
    python cut_list.py lay "<media>/projects/<project>" <cut list> [--start]

segments prints each transcript as text with rough times, a line per sentence or stretch of speech, so a story can be
read from what was said without the word times (the Story Selector and Story Reviewer workers):

  # <recording> <stem> (<camera folder>)
  [35.9-38.9] Honestly, five years ago we nearly closed the orchard.

A segment ends after a word ending in . ? or !, at a pause of --pause seconds or more, or once it has run
--max-seconds; its times are its first word's start and its last word's end, to a tenth of a second. The recording is
the folder above original/ in the transcript's path ("?" when there is none).

The cut list (JSON), written by the Story Cutter worker from a Story Selector's selection, or by hand:

  {"timeline": "<film>-rough-1",
   "script": "<the approved script or plan it was cut against>",
   "pieces": [{"recording": "<date>-<place>", "stem": "<camera file name>", "in": 12.30, "out": 19.85,
               "says": "<the words heard between in and out>", "beat": "<the script's beat it serves>"}],
   "reorderings": [{"piece": 3, "why": "<why it is heard before what was said earlier>"}],
   "uncovered": ["<a beat no quote covers, and why>"]}

"in" and "out" are seconds in the original clip, as in the transcript's word times; "source" names the camera folder
when two cameras share a stem. Pieces are numbered from 1 in the order they are heard.

check runs without Resolve and refuses a cut list (exit 1, a line per reason) when:
  - a key is missing, a piece's in is not before its out, or no transcript is found for a piece's clip
  - a piece's recording is not the folder above original/ where its transcript lies
  - in or out cuts through a word of the transcript (a clipped word)
  - "says" is not the words wholly between in and out, case and punctuation aside: nothing is heard that was not said
  - two pieces of one clip share a stretch (the same words used twice)
  - a piece is heard before an earlier-said piece of the same clip, and "reorderings" does not list its number
The transcript of a clip is <stem>.words.json (transcribe --words, media-worker batch): given with --words, or found
with --project in the folder beside the clip.

lay checks first, then builds the timeline named in the cut list in the Resolve project with the project folder's name:
every piece in order on V1 and A1, at the project's resolution and frame rate. A clip whose layer <stem>-1-raw exists
(video-edit, clip_layers.py) is nested from it, so its colour follows; otherwise the original is imported into the bin
clips/<recording>/<stem>. A timeline that exists is never touched: a new version gets a new name (exit 4).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

EPS = 0.01                                                   # seconds: a word touching in or out is not clipped
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def norm(s: str) -> list[str]:
    """Words for comparing what is said: lowercase, no punctuation (apostrophes kept)."""
    return re.sub(r"[^\w\s']", " ", s.lower()).split()


def load(path: Path) -> dict:
    try:
        cl = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"no cut list: {path}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    except json.JSONDecodeError as e:
        print(f"the cut list is not JSON: {e}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    return cl


def words_files(cl: dict, given: list[Path], project: Path | None) -> dict[str, Path]:
    """stem -> its words.json: the files given, else the folder beside each clip in the project."""
    out = {p.name[: -len(".words.json")]: p for p in given if p.name.endswith(".words.json")}
    if project:
        for p in cl.get("pieces") or []:
            stem = p.get("stem")
            if stem and stem not in out and p.get("recording"):
                base = project / p["recording"] / "original"
                hits = sorted((base / p["source"]).glob(f"{stem}/{stem}.words.json") if p.get("source")
                              else base.glob(f"*/{stem}/{stem}.words.json"))
                if hits:
                    out[stem] = hits[0]
    return out


def problems(cl: dict, words: dict[str, Path]) -> list[str]:
    """Every reason the cut list is refused; empty when it passes."""
    bad: list[str] = []
    if not isinstance(cl, dict):
        return ["the cut list is not a JSON object"]
    name = str(cl.get("timeline") or "")
    if not NAME.match(name):
        bad.append(f"timeline: {name!r} is not a name of letters, digits, '.', '-' and '_'")
    pieces = cl.get("pieces")
    if not isinstance(pieces, list) or not pieces:
        return bad + ["pieces: none"]
    listed = {r.get("piece") for r in cl.get("reorderings") or [] if isinstance(r, dict)}
    cache: dict[str, list[dict]] = {}
    seen: dict[str, list[tuple[float, float, int]]] = {}
    for n, p in enumerate(pieces, 1):
        miss = [k for k in ("recording", "stem", "in", "out", "says") if p.get(k) in (None, "")]
        if miss:
            bad.append(f"piece {n}: missing {', '.join(miss)}")
            continue
        stem, a, b = p["stem"], float(p["in"]), float(p["out"])
        if not 0 <= a < b:
            bad.append(f"piece {n} ({stem}): in {a} is not before out {b}")
            continue
        if stem not in words:
            bad.append(f"piece {n} ({stem}): no transcript {stem}.words.json")
            continue
        parts = [x.lower() for x in words[stem].parts]
        if "original" in parts:                            # <recording>/original/<camera>/<stem>/<stem>.words.json
            rec = words[stem].parts[len(parts) - 1 - parts[::-1].index("original") - 1]
            if p["recording"] != rec:
                bad.append(f"piece {n} ({stem}): recording {p['recording']!r}, but its transcript lies in {rec!r}")
        if stem not in cache:
            cache[stem] = json.loads(words[stem].read_text(encoding="utf-8"))
        ws = cache[stem]
        for t, side in ((a, "in"), (b, "out")):
            cut = [w for w in ws if w["start"] + EPS < t < w["end"] - EPS]
            if cut:
                bad.append(f"piece {n} ({stem}): {side} {t} cuts through the word {cut[0]['word'].strip()!r} "
                           f"({cut[0]['start']}-{cut[0]['end']})")
        heard = norm(" ".join(w["word"] for w in ws if w["start"] >= a - EPS and w["end"] <= b + EPS))
        if heard != norm(p["says"]):
            bad.append(f"piece {n} ({stem}): says {p['says']!r}, but between {a} and {b} is heard "
                       f"{' '.join(heard)!r}")
        for (x, y, m) in seen.get(stem, []):
            if a < y - EPS and x < b - EPS:
                bad.append(f"piece {n} ({stem}): shares {max(a, x)}-{min(b, y)} with piece {m}")
            elif a < x and n not in listed:
                bad.append(f"piece {n} ({stem}): heard after piece {m} but said before it; list it in reorderings")
                listed.add(n)                              # once per piece
        seen.setdefault(stem, []).append((a, b, n))
    return bad


def segments_of(ws: list[dict], pause: float = 0.7, max_seconds: float = 30.0) -> list[tuple[float, float, str]]:
    """The words grouped into segments: (start, end, text)."""
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        text = w["word"].strip()
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        if (nxt is None or text.endswith((".", "?", "!")) or nxt["start"] - w["end"] >= pause - EPS
                or w["end"] - cur[0]["start"] >= max_seconds):
            out.append((cur[0]["start"], w["end"], " ".join(x["word"].strip() for x in cur)))
            cur = []
    return out


def where(path: Path) -> tuple[str, str]:
    """(recording, camera folder) of a transcript at <recording>/original/<camera>/<stem>/<stem>.words.json."""
    parts = list(path.parts)
    low = [x.lower() for x in parts]
    if "original" not in low:
        return "?", ""
    i = len(low) - 1 - low[::-1].index("original")
    return (parts[i - 1] if i > 0 else "?"), (parts[i + 1] if i + 3 < len(parts) else "")


def segments(a) -> int:
    loaded = []
    for path in a.words:
        if not path.name.endswith(".words.json"):
            print(f"not a transcript with word times (<stem>.words.json): {path}", file=sys.stderr)
            return common.EXIT_ARGS
        try:
            loaded.append((path, json.loads(path.read_text(encoding="utf-8"))))
        except (OSError, json.JSONDecodeError) as e:
            print(f"{path}: {e}", file=sys.stderr)
            return common.EXIT_ARGS
    for n, (path, ws) in enumerate(loaded):
        rec, cam = where(path)
        print(("\n" if n else "") + f"# {rec} {path.name[: -len('.words.json')]}" + (f" ({cam})" if cam else ""))
        for s, e, text in segments_of(ws, a.pause, a.max_seconds):
            print(f"[{s:.1f}-{e:.1f}] {text}")
    return common.EXIT_OK


def check(a) -> int:
    cl = load(a.cut_list)
    bad = problems(cl, words_files(cl, a.words or [], a.project))
    for line in bad:
        print(line)
    if bad:
        print(f"refused: {len(bad)} problem(s) in {a.cut_list}")
        return common.EXIT_FAIL
    pieces = cl["pieces"]
    secs = sum(float(p["out"]) - float(p["in"]) for p in pieces)
    print(f"ok: {cl['timeline']}, {len(pieces)} piece(s), {secs:.1f} s, "
          f"{len(cl.get('reorderings') or [])} reordering(s), {len(cl.get('uncovered') or [])} beat(s) uncovered")
    return common.EXIT_OK


def lay(a) -> int:
    cl = load(a.cut_list)
    if not a.project.is_dir():
        print(f"no project folder: {a.project}", file=sys.stderr)
        return common.EXIT_ARGS
    bad = problems(cl, words_files(cl, [], a.project))
    if bad:
        for line in bad:
            print(line)
        print(f"refused: {len(bad)} problem(s) in {a.cut_list}; nothing laid")
        return common.EXIT_FAIL
    srcs = [common.original(a.project, p["recording"], p["stem"], p.get("source")) for p in cl["pieces"]]
    r = common.connect(start=a.start)
    project = common.open_project(r, a.project.name)
    mp = project.GetMediaPool()
    name = cl["timeline"]
    if common.find_timeline(project, name):
        raise common.Refused(f"the timeline {name} exists; a new version gets a new name (-rough-2, -fine-1)")
    root = mp.GetRootFolder()
    items, nested = [], 0
    for p, src in zip(cl["pieces"], srcs):
        fps = common.probe(src)[2]
        item = common.find_clip(root, name=f"{p['stem']}-1-raw", kind="Timeline")
        if item:
            nested += 1
        else:
            item = common.find_clip(root, path=src)
            if not item:
                clips = common.subfolder(mp, common.subfolder(mp, root, "clips"), p["recording"])
                mp.SetCurrentFolder(common.subfolder(mp, clips, p["stem"]))
                item = (mp.ImportMedia([str(src)]) or [None])[0]
            if not item:
                print(f"{src}: Resolve did not import it", file=sys.stderr)
                return common.EXIT_FAIL
        # endFrame is exclusive in AppendToTimeline (references/api-notes.md)
        items.append({"mediaPoolItem": item, "startFrame": int(round(float(p["in"]) * fps)),
                      "endFrame": int(round(float(p["out"]) * fps))})
    w = int(project.GetSetting("timelineResolutionWidth"))
    h = int(project.GetSetting("timelineResolutionHeight"))
    fps = float(str(project.GetSetting("timelineFrameRate")).split()[0])
    common.new_timeline(mp, project, name, w, h, fps)
    laid = mp.AppendToTimeline(items) or []
    if len(laid) < len(items):
        print(f"{name}: Resolve laid {len(laid)} of {len(items)} pieces", file=sys.stderr)
        return common.EXIT_FAIL
    r.GetProjectManager().SaveProject()
    r.OpenPage("edit")
    secs = sum(float(p["out"]) - float(p["in"]) for p in cl["pieces"])
    print(f"{name}: {len(items)} piece(s), {secs:.1f} s, {nested} nested in their -1-raw layer, "
          f"{len(items) - nested} from the original; saved in the Resolve project {a.project.name}")
    return common.EXIT_OK


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sg = sub.add_parser("segments", help="print transcripts as text with rough times, a line per segment")
    sg.add_argument("words", type=Path, nargs="+", help="the transcripts, <stem>.words.json")
    sg.add_argument("--pause", type=float, default=0.7, help="a pause this long, in seconds, ends a segment (0.7)")
    sg.add_argument("--max-seconds", type=float, default=30.0, help="a segment ends once it has run this long (30)")
    c = sub.add_parser("check", help="check a cut list against the transcripts, without Resolve")
    c.add_argument("cut_list", type=Path)
    c.add_argument("--project", type=Path, help="find each clip's <stem>.words.json in the folder beside it")
    c.add_argument("--words", type=Path, nargs="*", help="the transcripts, <stem>.words.json")
    lp = sub.add_parser("lay", help="check, then lay the cut list as a new timeline in Resolve")
    lp.add_argument("project", type=Path, help="the project folder on the media root")
    lp.add_argument("cut_list", type=Path)
    lp.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    raise SystemExit({"segments": segments, "check": check, "lay": lay}[a.cmd](a))


if __name__ == "__main__":
    main()
