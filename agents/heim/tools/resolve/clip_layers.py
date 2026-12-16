"""A clip's layers in the project's Resolve project, as an editor builds them by hand (skills/video-edit):

    python clip_layers.py "<media>/projects/<project>" [--selection resolve/clip-selection.json] [--only <stem>,...]
                          [--render] [--out <local folder>] [--replace] [--vertical] [--start]

  1. <stem>-1-raw     the whole clip untouched, its colour in light zones (looks.light_segments, one LUT per zone)
  2. <stem>-2-clean   layer 1 nested in pieces: only what is kept ("keep", seconds in the raw clip), for example without
                      filler sounds and pauses from the transcript, or the sharp and steady stretch
  3. <id>             the moment: layer 2 nested between in and out, the whole frame at the raw clip's resolution
     <id>-9x16        upright 1440x2560 from the raw clip with the same pieces and LUTs, the frame filled, the subject at
                      "x"; Resolve crops a nested timeline to the outer size before Pan, so it cannot be nested
Every timeline gets the clip's frame rate. A timeline that exists is not touched without --replace, so what was adjusted
by hand in Resolve stays. Each moment is exported as <id>.drt in the folder beside the clip (with the nested layers, no media).
--render  renders the moments locally (--out, default ~/Videos/heim-renders/<project>/<recording>/) as <id>_<title>.mp4
          and _9x16.mp4, H.264 at full resolution, and adds a row per file to <project>/media-bank/media-bank.csv with
          the render's path and its name in the media bank. A file that exists gets the next number. The exiftool tool's
          guard then makes the media bank file from the render (tag --out), with credit, client, title and keywords.

The selection (resolve/clip-selection.json), one clip per entry:
  [{"recording": "<date>-<place>", "stem": "<camera file name>", "keep": [[0, 3.32], [5.04, 9.16]],
    "moments": [{"id": "<stem>-01", "in": 0, "out": 15, "x": 0.5, "title": "...", "keywords": ["..."]}]}]
"in" and "out" are seconds in the raw clip; they are converted to the clean clip's time. Without "keep" the whole clip
stays. "source" names the camera folder when two cameras share a file name; "look" forces a look for every zone.

Limit: the scripting API cannot set keyframes on Transform, so the upright version has one fixed framing per moment
("x"). Tracking is added by hand in Resolve (Inspector, Position) where the subject moves, or use media_bank.py, which
writes keyframes through FCPXML.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import looks  # noqa: E402

VERT = (1440, 2560)


def to_clean(t, keep):
    """Seconds in the raw clip to seconds in the clean clip (layer 2)."""
    pos = 0.0
    for a, b in keep:
        if t < a:
            return pos
        if t <= b:
            return pos + t - a
        pos += b - a
    return pos


def index_row(index: Path, m, files, src: Path, rec: str):
    """A row per rendered file in media-bank.csv: its name in the media bank, where the render lies, and its metadata."""
    common.guard_write(index).parent.mkdir(parents=True, exist_ok=True)
    rows = []
    if index.exists():
        with index.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    for f in files:
        rows.append({"id": m["id"], "file": f"{rec}/{f.name}", "render": str(f), "title": m.get("title", ""), "description": m.get("description", ""),
                     "keywords": ";".join(m.get("keywords", [])), "recording": rec, "original": src.name,
                     "in": m["in"], "out": m["out"], "format": "9x16" if "_9x16" in f.stem else "full",
                     "date": time.strftime("%Y-%m-%d")})
    cols = ["id", "file", "render", "title", "description", "keywords", "recording", "original", "in", "out", "format", "date"]
    with index.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def replace_or_find(mp, project, name, replace):
    tl = common.find_timeline(project, name)
    if tl and replace:
        mp.DeleteTimelines([tl])
        tl = None
    return tl


def build(r, project, mp, a, e):
    rec, stem = e["recording"], e["stem"]
    src = common.original(a.project, rec, stem, e.get("source"))
    w, h, fps, dur = common.probe(src)
    root = mp.GetRootFolder()
    bin_ = common.subfolder(mp, common.subfolder(mp, common.subfolder(mp, root, "clips"), rec), stem)
    mp.SetCurrentFolder(bin_)
    clip = common.find_clip(root, path=src) or mp.ImportMedia([str(src)])[0]
    proxy = common.proxy_for(src)
    if proxy:
        clip.LinkProxyMedia(str(proxy))
    cdir = common.clip_dir(src, make=True)
    fr = lambda s: int(round(s * fps))                      # endFrame is exclusive in AppendToTimeline

    # layer 1: the whole clip, colour in light zones
    name1 = f"{stem}-1-raw"
    t1 = replace_or_find(mp, project, name1, a.replace)
    if not t1:
        zones = looks.light_segments(src, 0.0, dur)
        t1 = common.new_timeline(mp, project, name1, w, h, fps)
        luts = []
        for i, z in enumerate(zones):
            cube = cdir / f"{stem}.light-{i + 1}.cube"
            looks.write_cube(cube, z[2], looks.LOOKS[e.get("look") or looks.character(z[4])])
            luts.append(common.lut_rel(a.project.name, cube, "layers", rec))
        project.RefreshLUTList()
        bounds = [0.0] + [zones[i][0] for i in range(1, len(zones))] + [dur]
        (cdir / f"{stem}.light-zones.json").write_text(json.dumps({"bounds": bounds, "luts": luts}), encoding="utf-8")
        mp.AppendToTimeline([{"mediaPoolItem": clip, "startFrame": fr(bounds[i]), "endFrame": fr(bounds[i + 1])}
                             for i in range(len(zones))])
        for it, lut in zip(t1.GetItemListInTrack("video", 1) or [], luts):
            it.SetLUT(1, lut)
        print(f"{name1}: {len(zones)} light zone(s): {', '.join(e.get('look') or looks.character(z[4]) for z in zones)}", flush=True)
    t1_clip = common.find_clip(root, name=name1, kind="Timeline")

    # layer 2: what is kept
    keep = e.get("keep") or [[0.0, dur]]
    name2 = f"{stem}-2-clean"
    t2 = replace_or_find(mp, project, name2, a.replace)
    if not t2:
        t2 = common.new_timeline(mp, project, name2, w, h, fps)
        mp.AppendToTimeline([{"mediaPoolItem": t1_clip, "startFrame": fr(x), "endFrame": fr(y)} for x, y in keep])
        print(f"{name2}: {len(keep)} piece(s), {sum(y - x for x, y in keep):.1f} of {dur:.1f} s", flush=True)
    t2_clip = common.find_clip(root, name=name2, kind="Timeline")

    # layer 3: the moments, the whole frame and upright
    for m in e.get("moments", []):
        made = []
        name3 = m["id"]
        t3 = replace_or_find(mp, project, name3, a.replace)
        if not t3:
            t3 = common.new_timeline(mp, project, name3, w, h, fps)
            mp.AppendToTimeline([{"mediaPoolItem": t2_clip, "startFrame": fr(to_clean(m["in"], keep)),
                                  "endFrame": fr(to_clean(m["out"], keep))}])
        made.append((t3, ""))
        name4 = f"{name3}-9x16"
        t4 = replace_or_find(mp, project, name4, a.replace or a.vertical)
        if not t4:
            t4 = common.new_timeline(mp, project, name4, *VERT, fps)
            # built from the raw clip: the clean clip's pieces inside the moment and the same LUT per zone
            zf = json.loads((cdir / f"{stem}.light-zones.json").read_text(encoding="utf-8"))
            parts, plut = [], []
            for x, y in keep:
                x, y = max(x, m["in"]), min(y, m["out"])
                if y - x < 1 / fps:
                    continue
                parts.append({"mediaPoolItem": clip, "startFrame": fr(x), "endFrame": fr(y)})
                k = max(i for i, b in enumerate(zf["bounds"][:-1]) if b <= x + 1e-6)
                plut.append(zf["luts"][k])
            mp.AppendToTimeline(parts)
            fill = max(VERT[0] / w, VERT[1] / h)
            fit = min(VERT[0] / w, VERT[1] / h)
            base = fill if t4.GetSetting("timelineInputResMismatchBehavior") == "scaleToCrop" else fit
            zoom = fill / base
            shown_w = w * fill
            shift = max(-(shown_w - VERT[0]) / 2, min((shown_w - VERT[0]) / 2, (0.5 - m.get("x", 0.5)) * shown_w))
            pan = shift * VERT[0] / shown_w                 # Resolve scales Pan with the image's magnification
            for it, lut in zip(t4.GetItemListInTrack("video", 1) or [], plut):
                it.SetLUT(1, lut)
                common.set_props(it, {"ZoomX": zoom, "ZoomY": zoom, "Pan": pan})
        made.append((t4, "_9x16"))
        t3.Export(str(cdir / f"{name3}.drt"), r.EXPORT_DRT)
        t4.Export(str(cdir / f"{name4}.drt"), r.EXPORT_DRT)
        print(f"{name3}: {m['out'] - m['in']:.1f} s, upright framed at x={m.get('x', 0.5)}", flush=True)
        if a.vertical:
            made = [x for x in made if x[1] == "_9x16"]
        if a.render:
            base_name = f"{name3}_{common.slug(m.get('title', ''), 48)}".rstrip("_")
            files = common.render(project, [(t, base_name + s) for t, s in made], common.render_dir(a.project.name, a.out) / rec)
            index_row(a.project / "media-bank" / "media-bank.csv", m, files, src, rec)


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("--selection", type=Path, help="default <project>/resolve/clip-selection.json")
    ap.add_argument("--only", help="only these stems, comma separated")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--out", type=Path, help="render here (default ~/Videos/heim-renders/<project>)")
    ap.add_argument("--replace", action="store_true", help="rebuild timelines that exist (adjustments in Resolve are lost)")
    ap.add_argument("--vertical", action="store_true", help="rebuild and render only the upright versions")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    sel_path = a.selection or a.project / "resolve" / "clip-selection.json"
    if not sel_path.exists():
        print(f"no selection: {sel_path}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    sel = json.loads(sel_path.read_text(encoding="utf-8"))
    r = common.connect(start=a.start)
    project = common.open_project(r, a.project.name)
    mp = project.GetMediaPool()
    only = set(a.only.split(",")) if a.only else None
    for e in sel:
        if only and e["stem"] not in only:
            continue
        build(r, project, mp, a, e)
        r.GetProjectManager().SaveProject()


if __name__ == "__main__":
    main()
