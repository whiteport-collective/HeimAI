"""Clips for the client's media bank: each chosen clip becomes a timeline in Resolve in two versions, the whole frame
and upright 9:16 with its own tracking as real keyframes, neutral colour (balancing, no look), a .drt archive in the
folder beside the clip, and a render at full resolution, 10 bit.

    python media_bank.py "<media>/projects/<project>" [--only <id>,...] [--replace] [--render] [--out <folder>] [--start]
    python media_bank.py "<media>/projects/<project>" --open <id>[-9x16]

The selection is <project>/resolve/media-bank-selection.json, one clip per entry:
  [{"id": "<stem>-01", "recording": "<date>-<place>", "stem": "<camera file name>", "in": 0.4, "out": 31.0,
    "title": "...", "description": "...", "keywords": ["..."], "x": [[0.4, 0.70], [5.0, 0.35], [30.0, 0.40]]}]
"x" is the frame's centre across the width (0 to 1) at a time in the raw clip; a number gives a fixed framing. Between
the points the frame glides (smooth). In Resolve they are ordinary keyframes on Position (Inspector, Transform).

Each clip:
  1. two timelines in the bin media-bank: <id> at the raw clip's resolution, and <id>-9x16 upright with the tracking as
     keyframes (written as FCPXML and imported, ImportTimelineFromFile). A timeline that exists is not touched without
     --replace, so adjustments made in Resolve stay.
  2. neutral colour on node 1: the clip is measured over time (looks.light_segments); where the light shifts it is
     split into light zones with a balancing each, and a cross dissolve where the light shifts, so the colour glides.
     "look" on an entry forces one look.
  3. a .drt per timeline in the folder beside the clip, <stem>/<stem>.media-bank-01.drt and .9x16.drt
  4. with --render: <id>_<title>.mp4 and ..._9x16.mp4, HEVC Main 10, rendered locally (--out, default
     ~/Videos/heim-renders/<project>/<recording>/), and a row per file in <project>/media-bank/media-bank.csv with the
     render's path and its name in the media bank. A file that exists gets the next number; nothing is overwritten.
     The exiftool tool's guard then makes the media bank file from each render (tag --out), with title, description,
     keywords, credit and copyright from media-bank.csv and the photographer's soul file.
--out <folder>  render there (an external disk when the system disk is full)
--open <id> or <id>-9x16  makes the timeline current in Resolve, to correct after feedback (imports the .drt if missing)
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import quoteattr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import looks  # noqa: E402
from clip_layers import index_row  # noqa: E402


def fcpxml(e, src: Path, w, h, fps, dur_src, zones, vertical=False):
    """One version's timeline: the whole frame, or upright 9:16 with the tracking as keyframes. One part per light zone,
    with a cross dissolve (same frames, other colour) where the light shifts."""
    fr = Fraction(fps).limit_denominator(1001)              # times as rational numbers: "443/25s", never "25.0"
    t = lambda sec: f"{int(round(sec * fps)) * fr.denominator}/{fr.numerator}s"
    fdur = f"{fr.denominator}/{fr.numerator}s"
    d = e["out"] - e["in"]
    vw = int(round(h * 9 / 16 / 2)) * 2 if vertical else w
    half = (w - vw) / 2 / w                                 # how far the centre may go before the frame leaves the image
    clamp = lambda x: min(1 - half, max(half, x))
    pos = lambda x: f"{(0.5 - clamp(x)) * w / h * 100:.3f} 0"   # FCPXML: percent of the image's height
    transform = ""
    if vertical:
        conform = '            <adjust-conform type="fill"/>\n'   # Final Cut fits by default (black round); fill fills
        xs = e.get("x", 0.5)
        if isinstance(xs, list):
            kf = "\n".join(f'                  <keyframe time="{t(s)}" value="{pos(x)}" curve="smooth"/>' for s, x in xs)
            transform = conform + (f'            <adjust-transform position="{pos(xs[0][1])}">\n              <param name="position">\n'
                                   f'                <keyframeAnimation>\n{kf}\n                </keyframeAnimation>\n              </param>\n'
                                   f'            </adjust-transform>')
        else:
            transform = conform + f'            <adjust-transform position="{pos(xs)}"/>'
    uri = "file:///" + quote(str(src).replace("\\", "/").lstrip("/"), safe="/:")
    parts = []
    for i, (s, en, _, fade, *_) in enumerate(zones):
        body = f">\n{transform}\n            </asset-clip>" if transform else "/>"
        parts.append(f'            <asset-clip ref="r2" name={quoteattr(e["id"] + " " + str(i + 1))} offset="{t(s - e["in"])}" '
                     f'start="{t(s)}" duration="{t(en - s)}" format="r1"{body}')
        if fade and i < len(zones) - 1:
            parts.append(f'            <transition name="Cross Dissolve" offset="{t(en - e["in"] - fade / 2)}" duration="{t(fade)}">'
                         f'<filter-video ref="r4" name="Cross Dissolve"/></transition>')
    spine = "\n".join(parts)
    name = e["id"] + ("-9x16" if vertical else "")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.9">
  <resources>
    <format id="r1" frameDuration="{fdur}" width="{w}" height="{h}"/>
    <format id="r3" frameDuration="{fdur}" width="{vw}" height="{h}"/>
    <asset id="r2" name={quoteattr(src.stem)} start="0s" duration="{t(dur_src)}" hasVideo="1" hasAudio="1" format="r1" src="{uri}"/>
    <effect id="r4" name="Cross Dissolve" uid="FxPlug:4731E73A-8DAC-4113-9A30-AE85B1761265"/>
  </resources>
  <library>
    <event name="media-bank">
      <project name={quoteattr(name)}>
        <sequence format="r3" duration="{t(d)}" tcStart="0s" tcFormat="NDF">
          <spine>
{spine}
          </spine>
        </sequence>
      </project>
    </event>
  </library>
</fcpxml>
"""


def number(eid: str) -> str:
    return eid.rsplit("-", 1)[-1]


def drt_path(src: Path, eid: str, vertical=False) -> Path:
    return common.clip_dir(src, make=True) / f"{src.stem}.media-bank-{number(eid)}{'.9x16' if vertical else ''}.drt"


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("--only", help="only these ids, comma separated")
    ap.add_argument("--replace", action="store_true", help="rebuild timelines that exist (adjustments in Resolve are lost)")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--open", help="make this clip's timeline current in Resolve")
    ap.add_argument("--out", type=Path, help="render here (default ~/Videos/heim-renders/<project>)")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    sel_path = a.project / "resolve" / "media-bank-selection.json"
    if not sel_path.exists():
        print(f"no selection: {sel_path}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    sel = json.loads(sel_path.read_text(encoding="utf-8"))
    r = common.connect(start=a.start)
    project = common.open_project(r, a.project.name)
    mp = project.GetMediaPool()
    root = mp.GetRootFolder()
    mp.SetCurrentFolder(common.subfolder(mp, root, "media-bank"))

    if a.open:
        eid = a.open.removesuffix("-9x16")
        e = next((x for x in sel if x["id"] == eid), None)
        if not e:
            print(f"{eid} is not in the selection", file=sys.stderr)
            raise SystemExit(common.EXIT_ARGS)
        src = common.original(a.project, e["recording"], e["stem"], e.get("source"))
        tl = common.find_timeline(project, a.open) or mp.ImportTimelineFromFile(
            str(drt_path(src, eid, a.open.endswith("-9x16"))), {"timelineName": a.open})
        project.SetCurrentTimeline(tl)
        r.OpenPage("edit")
        print(f"opened: {a.open}")
        return

    only = set(a.only.split(",")) if a.only else None
    last = None
    for e in sel:
        if only and e["id"] not in only:
            continue
        src = common.original(a.project, e["recording"], e["stem"], e.get("source"))
        w, h, fps, dur_src = common.probe(src)
        cdir = common.clip_dir(src, make=True)
        zones, luts, tls = None, [], []
        for vertical in (False, True):
            name = e["id"] + ("-9x16" if vertical else "")
            tl = common.find_timeline(project, name)
            if tl and a.replace:
                mp.DeleteTimelines([tl])
                tl = None
            if not tl:
                if zones is None:
                    zones = looks.light_segments(src, e["in"], e["out"])
                    for i, (_, _, gn, _, rb, *_) in enumerate(zones):
                        cube = cdir / f"{src.stem}.media-bank-{number(e['id'])}.light-{i + 1}.cube"
                        looks.write_cube(cube, gn, looks.LOOKS[e.get("look") or looks.character(rb)])
                        luts.append(common.lut_rel(a.project.name, cube, "neutral", e["recording"]))
                    project.RefreshLUTList()
                with tempfile.TemporaryDirectory() as td:
                    x = Path(td) / f"{name}.fcpxml"
                    x.write_text(fcpxml(e, src, w, h, fps, dur_src, zones, vertical), encoding="utf-8")
                    tl = mp.ImportTimelineFromFile(str(x), {"timelineName": name, "importSourceClips": True})
                if not tl:
                    sys.exit(f"the import failed: {name} (is Resolve rendering? then it needs a restart)")
                items = [it for it in tl.GetItemListInTrack("video", 1) or [] if it.GetMediaPoolItem()]   # not the dissolves
                for k, it in enumerate(items):
                    it.SetLUT(1, luts[min(k, len(luts) - 1)])
                print(f"{name}: {tl.GetSetting('timelineResolutionWidth')}x{tl.GetSetting('timelineResolutionHeight')}, "
                      f"light zones: {', '.join(e.get('look') or looks.character(z[4]) for z in zones)}", flush=True)
            else:
                print(f"{name}: the timeline exists and is not touched (--replace rebuilds it)", flush=True)
            drt = drt_path(src, e["id"], vertical)
            tl.Export(str(drt), r.EXPORT_DRT)
            print(f"  {src.stem}/{drt.name}", flush=True)
            tls.append((tl, "_9x16" if vertical else ""))
        if a.render:
            base = f"{e['id']}_{common.slug(e.get('title', ''))}".rstrip("_")
            files = common.render(project, [(tl, base + s) for tl, s in tls], common.render_dir(a.project.name, a.out) / e["recording"],
                                  codec=("mp4", "H265"), extra={"EncodingProfile": "Main10"})
            index_row(a.project / "media-bank" / "media-bank.csv", e, files, src, e["recording"])
        last = tls[-1][0]
    if last:
        project.SetCurrentTimeline(last)
    r.GetProjectManager().SaveProject()


if __name__ == "__main__":
    main()
