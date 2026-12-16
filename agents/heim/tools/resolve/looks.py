"""Colour in two steps per clip, as LUT files: balancing (white balance and exposure) and a look.

    python looks.py "<media>/projects/<project>" [--map "<recording>=<look>,*=<look>"] [--preview] [--apply]
    python looks.py "<media>/projects/<project>" --neutral          # balancing only, the LUT in the clip's folder

Step 1, balancing: mean R, G, B and luminance are measured on five frames of the clip (its proxy when there is one).
The channels are drawn towards neutral grey (STRENGTH) and the brightness towards TARGET_Y, with ceilings so a weak
channel is not boosted into noise.
Step 2, the look (LOOKS below):
  warm         warm and pleasant: golden highlights, softly lifted shadows, a little more colour
  fresh-warm   fresh yet warm: clean whites, warm skin and food, steel leaning warm, more clarity
  sterile      fluorescent kitchens and offices: a little clinical
  restaurant   incandescent rooms: clearly warmer
  glow         incandescent light that should feel warm and cosy, not like a conference room
  neutral      no look
Both steps are baked into one LUT per clip: <project>/resolve/lut/<recording>/<stem>.cube (33 cubed).
--preview     a before-and-after image per recording: <project>/resolve/lut/<recording>-before-after.jpg
--apply       puts the LUT on node 1 of each clip in the project's timelines in Resolve Studio (TimelineItem.SetLUT);
              the LUTs are copied into Resolve's LUT folder first, since SetLUT refuses others
--apply-only  applies existing LUTs without measuring again
--neutral     balancing only, no look; the LUT goes to the folder beside the clip, <stem>/<stem>.cube
No camera file is written. The client's own looks belong in the client's settings; these are starting points.
"""
from __future__ import annotations

import argparse
import array
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

STRENGTH, TARGET_Y = 0.55, 0.42
N = 33

LOOKS = {
    # temp: + warm (R up, B down) in highlights, mids and shadows; lift: the shadows' floor; contrast: mid contrast;
    # sat: saturation; clean: how far near-white surfaces are drawn to neutral white; roll: the highlight roll-off
    "warm": {"temp_hi": 0.03, "temp_mid": 0.03, "temp_lo": 0.01, "lift": 0.02, "contrast": 1.0, "sat": 1.08, "clean": 0.35, "roll": 0.98},
    "fresh-warm": {"temp_hi": 0.025, "temp_mid": 0.05, "temp_lo": 0.0, "lift": 0.02, "contrast": 1.06, "sat": 1.14, "clean": 0.6, "roll": 0.985},
    "sterile": {"temp_hi": -0.01, "temp_mid": -0.005, "temp_lo": 0.0, "lift": 0.0, "contrast": 1.04, "sat": 1.0, "clean": 0.6, "roll": 0.99},
    "restaurant": {"temp_hi": 0.05, "temp_mid": 0.07, "temp_lo": 0.025, "lift": 0.02, "contrast": 1.03, "sat": 1.12, "clean": 0.3, "roll": 0.98},
    "glow": {"temp_hi": 0.06, "temp_mid": 0.11, "temp_lo": 0.05, "lift": 0.025, "contrast": 1.02, "sat": 1.12, "clean": 0.2, "roll": 0.98},
    "neutral": {"temp_hi": 0.0, "temp_mid": 0.0, "temp_lo": 0.0, "lift": 0.0, "contrast": 1.0, "sat": 1.0, "clean": 0.0, "roll": 1.0},
}


def duration(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 1)


def measure(p: Path):
    d = duration(p)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"fps=5/{max(d, 0.5)},scale=96:64",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = array.array("B", raw)
    n = len(a) // 3 or 1
    return [sum(a[c::3]) / n / 255 for c in range(3)]


def gains(rgb, max_expo=1.3, strength=None):
    r, g, b = rgb
    gray = (r + g + b) / 3
    s = STRENGTH if strength is None else strength          # a lower strength keeps the light's colour (incandescent)
    wb = [min(1.5, max(0.7, (gray / max(c, 1e-3)) ** s)) for c in rgb]
    luma = lambda gs: 0.2126 * r * gs[0] + 0.7152 * g * gs[1] + 0.0722 * b * gs[2]
    keep = luma([1, 1, 1]) / max(luma(wb), 1e-3)
    wb = [x * keep for x in wb]
    expo = min(max_expo, max(0.9, (TARGET_Y / max(luma(wb), 1e-3)) ** 0.6))
    return [min(1.9, x * expo) for x in wb]


def look_fn(L):
    def f(r, g, b):
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b

        def tone(v):                                        # a soft lifted floor, contrast round the middle, a soft top
            v = L["lift"] + (1 - L["lift"]) * v
            v = 0.5 + (v - 0.5) * L["contrast"]
            v = v if v < 0.8 else 0.8 + (v - 0.8) * L["roll"] / (1 + (v - 0.8) * 0.5)
            return min(1.0, max(0.0, v))
        r, g, b = tone(r), tone(g), tone(b)
        hi, lo = max(0.0, (y - 0.5) * 2), max(0.0, (0.5 - y) * 2)
        mid = 1 - hi - lo
        t = L["temp_hi"] * hi + L["temp_mid"] * mid + L["temp_lo"] * lo
        r, g, b = r * (1 + t), g * (1 + t * 0.35), b * (1 - t)
        y2 = 0.2126 * r + 0.7152 * g + 0.0722 * b
        r, g, b = (y2 + (c - y2) * L["sat"] for c in (r, g, b))
        if L["clean"] and y2 > 0.7:                         # near-white surfaces drawn to neutral: white, not yellow
            k = L["clean"] * min(1.0, (y2 - 0.7) / 0.25)
            r, g, b = (c + (y2 - c) * k for c in (r, g, b))
        return [min(1.0, max(0.0, c)) for c in (r, g, b)]
    return f


def character(rb: float) -> str:
    """The look by the light's colour in the original (log R/B): fluorescent and daylight sterile, incandescent warm."""
    return "restaurant" if rb > 0.3 else "sterile" if rb < 0.15 else "neutral"


def light_segments(clip: Path, t_in: float, t_out: float, fps=2, jump=0.18, min_len=2.0, max_fade=4.0, min_dark=0.5):
    """Light zones in the clip between t_in and t_out, where the light shifts (a fluorescent kitchen, an incandescent
    hall): [(start, end, gains, fade to the next zone, log R/B, dark, mean RGB)]. The colour temperature is followed as
    log(R/B) twice a second. Dark stretches (a doorway) become zones of their own with stronger exposure, to lift them."""
    src = common.measure_source(clip)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t_in}", "-t", f"{t_out - t_in}", "-i", str(src),
                          "-vf", f"fps={fps},scale=96:64", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr, samples = 96 * 64 * 3, []
    for k in range(len(raw) // fr):
        a = array.array("B", raw[k * fr:(k + 1) * fr])
        n = len(a) // 3
        rgb = [sum(a[c::3]) / n / 255 for c in range(3)]
        y = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
        samples.append((t_in + k / fps, rgb, math.log(max(rgb[0], 1e-3) / max(rgb[2], 1e-3)), y > 0.25))
    if not samples:
        return [(t_in, t_out, [1.0, 1.0, 1.0], 0.0, 0.2, False, [0.5, 0.5, 0.5])]
    zones, cur = [], []                                     # a new zone when the temperature jumps, or it turns dark or light
    for s in samples:
        lit = [x[2] for x in cur if x[3]]
        ref = sorted(lit)[len(lit) // 2] if lit else s[2]
        if cur and (s[3] != cur[-1][3] or (s[3] and abs(s[2] - ref) > jump)):
            zones.append(cur)
            cur = []
        cur.append(s)
    if cur:
        zones.append(cur)
    # short light zones (transitions) join a neighbour; dark zones are kept from min_dark, to be lifted
    # (a lift shorter than a second reads as a pulse)
    keep = [z for z in zones if (z[-1][0] - z[0][0] + 1 / fps) >= (min_dark if not z[0][3] else min_len)]
    zones = keep or [max(zones, key=len)]
    out = []
    for i, z in enumerate(zones):
        rgb = [sum(s[1][c] for s in z) / len(z) for c in range(3)]
        dark = not z[0][3]
        pad = 0.4 if dark else 0.0                          # dark zones widen, so the lift eases up and down
        out.append([t_in if i == 0 else None, z[0][0] - pad, z[-1][0] + 1 / fps + pad, gains(rgb, 1.8 if dark else 1.3),
                    sum(s[2] for s in z) / len(z), dark, rgb])
    segs = []
    for i, (start, first, last, gn, rb, dark, rgb) in enumerate(out):
        if i:
            gap = first - out[i - 1][2]                     # the time between zones: the light shifts here
            cut = (first + out[i - 1][2]) / 2
            prev_len = cut - segs[-1][0]
            next_len = (out[i + 1][1] if i + 1 < len(out) else t_out) - cut
            fade = min(max_fade, max(2.5, gap), 0.8 * prev_len, 0.8 * next_len)   # never longer than the zones
            segs[-1][1] = cut
            segs[-1][3] = round(fade, 2)
            start = cut
        segs.append([start, t_out, gn, 0.0, rb, dark, rgb])
    return [tuple(s) for s in segs]


def write_cube(path: Path, gn, L):
    """The LUT: gains before the look, then the look."""
    f = look_fn(L)
    common.guard_write(path).parent.mkdir(parents=True, exist_ok=True)
    lines = [f'TITLE "{path.stem}"', f"LUT_3D_SIZE {N}"]
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                r, g, b = ri / (N - 1) * gn[0], gi / (N - 1) * gn[1], bi / (N - 1) * gn[2]
                lines.append("%.6f %.6f %.6f" % tuple(f(min(r, 1.0), min(g, 1.0), min(b, 1.0))))
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def neutral_cube(clip: Path) -> Path:
    """The balancing for one clip, in the folder beside it: <stem>/<stem>.cube. Measured and written when missing."""
    lut = common.clip_dir(clip, make=True) / f"{clip.stem}.cube"
    if not lut.exists():
        write_cube(lut, gains(measure(common.measure_source(clip))), LOOKS["neutral"])
    return lut


def preview(rec: Path, items, out: Path):
    tiles = []
    tmp = out.parent / f".{rec.name}-tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    for i, (clip, lut) in enumerate(items[:6]):
        s = common.measure_source(clip)
        d = duration(s)
        a, b = tmp / f"{i}a.jpg", tmp / f"{i}b.jpg"
        lutp = str(lut).replace("\\", "/").replace(":", "\\:")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d / 2:.2f}", "-i", str(s), "-frames:v", "1", "-vf", "scale=480:-2", str(a)])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d / 2:.2f}", "-i", str(s), "-frames:v", "1",
                        "-vf", f"scale=480:-2,lut3d='{lutp}'", str(b)])
        tiles += [a, b]
    inputs = sum((["-i", str(t)] for t in tiles), [])
    layout = "|".join(f"{(k % 2) * 480}_{(k // 2) * 320}" for k in range(len(tiles)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
                    f"{''.join(f'[{k}:v]scale=480:320,setsar=1[t{k}];' for k in range(len(tiles)))}"
                    f"{''.join(f'[t{k}]' for k in range(len(tiles)))}xstack=inputs={len(tiles)}:layout={layout}",
                    "-frames:v", "1", str(out)])
    shutil.rmtree(tmp, ignore_errors=True)


def apply(project_dir: Path, luts: dict, start: bool):
    resolve = common.connect(start=start)
    project = common.open_project(resolve, project_dir.name)
    rel = {name: common.lut_rel(project_dir.name, lut, lut.parent.name) for name, lut in luts.items()}
    project.RefreshLUTList()
    done = 0
    for i in range(project.GetTimelineCount()):
        tl = project.GetTimelineByIndex(i + 1)
        for item in tl.GetItemListInTrack("video", 1) or []:
            mpi = item.GetMediaPoolItem()
            lut = rel.get(Path(mpi.GetClipProperty("File Path") if mpi else "").name)
            if lut and item.SetLUT(1, lut):
                done += 1
    resolve.GetProjectManager().SaveProject()
    print(f"LUT set on {done} clips in the timelines")


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("--map", default="*=neutral", help='"<recording>=fresh-warm,*=warm"')
    ap.add_argument("--neutral", action="store_true", help="balancing only, the LUT in the clip's folder")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--apply-only", action="store_true", help="apply existing LUTs without measuring again")
    ap.add_argument("--only", help="only these recordings, comma separated")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running (with --apply)")
    a = ap.parse_args()
    if not a.project.is_dir():
        print(f"no such project folder: {a.project}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    mapping = dict(x.split("=") for x in a.map.split(","))
    bad = [v for v in mapping.values() if v not in LOOKS]
    if bad:
        print(f"unknown look: {', '.join(bad)} (known: {', '.join(LOOKS)})", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    lutdir = a.project / "resolve" / "lut"
    luts, log = {}, {}
    if a.apply_only:
        by_stem = {p.stem: p for p in common.originals(a.project)}
        for lut in lutdir.glob("*/*.cube"):
            if lut.stem in by_stem:
                luts[by_stem[lut.stem].name] = lut
        apply(a.project, luts, a.start)
        return
    recs = common.recordings(a.project)
    if a.only:
        recs = [r for r in recs if r.name in a.only.split(",")]
    for rec in recs:
        look = "neutral" if a.neutral else mapping.get(rec.name, mapping.get("*", "neutral"))
        items = []
        for clip in sorted(p for p in (rec / "original").glob("*/*") if p.suffix.lower() in common.VIDEO_EXT and common.is_original(p)):
            rgb = measure(common.measure_source(clip))
            gn = gains(rgb)
            lut = common.clip_dir(clip, make=True) / f"{clip.stem}.cube" if a.neutral else lutdir / rec.name / f"{clip.stem}.cube"
            write_cube(lut, gn, LOOKS[look])
            luts[clip.name] = lut
            items.append((clip, lut))
            log[clip.name] = {"recording": rec.name, "look": look, "rgb": [round(x, 3) for x in rgb], "gains": [round(x, 3) for x in gn]}
            print(f"{rec.name}/{clip.name}: {look}, gains {gn[0]:.2f}/{gn[1]:.2f}/{gn[2]:.2f}", flush=True)
        if a.preview and items:
            preview(rec, items, lutdir / f"{rec.name}-before-after.jpg")
    lutdir.mkdir(parents=True, exist_ok=True)
    (lutdir / "looks.json").write_text(json.dumps({"looks": LOOKS, "clips": log}, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.apply:
        apply(a.project, luts, a.start)


if __name__ == "__main__":
    main()
