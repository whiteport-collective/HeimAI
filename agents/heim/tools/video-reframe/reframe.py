"""Reframes video to an upright format (9:16, 4:5 or any ratio) with tracking: each part of a cut list is cropped
along keypoints that glide smoothly between each other, gets its LUT and colour, and is saved as a clip of its own.

    python reframe.py <cut list.json> <out folder> [--aspect 9:16] [--size 1080x1920] [--audio] [--only 0,3]

The cut list is a JSON list of parts, in order. A part:

    {"source": "<file>", "start": "1:20:45", "end": "1:21:47", "x": [0.42, 0.5], "name": "bank"}

- source: the file, absolute or relative to the cut list's folder. Never written to.
- start, and end or dur: seconds or h:mm:ss(.ff) in the source; dur is the length in the result.
- x: the crop's centre across the width (0 = left edge, 1 = right edge). A list is keypoints spread evenly through
  the part (the first at 0.1 s, the last 0.1 s before the end), and the crop glides between them with smoothstep,
  as Ease In/Out in an editor. [[seconds, x], ...] puts each keypoint at its own time from the part's start, to
  follow a shot change or pan across a slide; two keypoints a moment apart make a near cut. A single number is a
  fixed crop. Default 0.5.
- speed (1.7), or ramp ([[0, 1], [1.2, 1], [3, 6], [23.5, 6], [25.6, 1]], seconds from start and speed, linear
  between the points): the length in the result follows the curve.
- rotate (degrees clockwise, zooms in so the corners do not show), eq (an ffmpeg eq string, after the LUT),
  lut (a .cube file, relative to the cut list's folder).
- name: the clip's name; default the source's stem.

The crop is as tall as the picture when the ratio is narrower than the source, else as wide. Each part is saved as
<out>/segNN-<name>.mp4, NN its place in the list, through a .part file, so a stopped run leaves no half file.
--audio keeps the sound (AAC 160 kb/s); not with speed or ramp. Without it the clips are silent, for a reel with music.
"""
import argparse, json, math, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import encoders  # noqa: E402


def seconds(v) -> float:
    if isinstance(v, (int, float)):
        return float(v)
    parts = [float(p) for p in str(v).split(":")]
    return sum(p * 60 ** k for k, p in enumerate(reversed(parts)))


def x_expr(xs, dur):
    """ffmpeg expression for the crop's centre (share of the width) over time t, smooth between keypoints.
    Keypoints are numbers spread evenly through the part, or [seconds, x] pairs at their own times."""
    if not isinstance(xs, list):
        xs = [xs]
    if xs and isinstance(xs[0], list):
        ts, xs = [float(t) for t, _ in xs], [x for _, x in xs]
        if len(xs) == 1:
            return f"{xs[0]}"
    elif len(xs) == 1:
        return f"{xs[0]}"
    else:
        ts = [0.1 + (dur - 0.2) * k / (len(xs) - 1) for k in range(len(xs))]
    if len(ts) == 1:
        return f"{xs[0]}"
    expr = f"{xs[-1]}"
    for k in range(len(xs) - 2, -1, -1):
        a, b, t0, t1 = xs[k], xs[k + 1], ts[k], ts[k + 1]
        u = f"clip((t-{t0:.3f})/{t1 - t0:.3f},0,1)"
        expr = f"if(lt(t,{t1:.3f}),({a}+({b - a})*({u})*({u})*(3-2*({u}))),{expr})"
    return expr


def ramp_parts(ramp):
    """The speed curve [[t, speed], ...] as parts (t0, t1, speed0, speed1, time out at t0)."""
    parts, out = [], 0.0
    for (t0, a), (t1, b) in zip(ramp, ramp[1:]):
        parts.append((t0, t1, a, b, out))
        out += (t1 - t0) / a if a == b else (t1 - t0) / (b - a) * math.log(b / a)
    return parts, out


def ramp_duration(ramp):
    return ramp_parts(ramp)[1]


def ramp_setpts(ramp):
    """setpts expression placing each frame at its time out along the curve (the integral of 1/speed)."""
    parts, _ = ramp_parts(ramp)
    u = "(T-STARTT)"
    expr = None
    for t0, t1, a, b, c in reversed(parts):
        if a == b:
            seg = f"({c:.4f}+({u}-{t0})/{a})"
        else:
            seg = f"({c:.4f}+{(t1 - t0) / (b - a):.5f}*log(({a}+{(b - a) / (t1 - t0):.5f}*({u}-{t0}))/{a}))"
        expr = seg if expr is None else f"if(lt({u},{t1}),{seg},{expr})"
    return f"({expr})/TB"


def ffpath(p: Path) -> str:
    """A path inside an ffmpeg filter argument."""
    return "'" + str(p).replace("\\", "/").replace(":", "\\:") + "'"


def render(part: dict, base: Path, out: Path, aspect: float, w: int, h: int, fps: int, audio: bool):
    src = Path(part["source"]) if Path(part["source"]).is_absolute() else base / part["source"]
    start = seconds(part["start"])
    speed, ramp = float(part.get("speed", 1.0)), part.get("ramp")
    if "dur" in part:
        dur = seconds(part["dur"])
    elif "end" in part:
        dur = (seconds(part["end"]) - start) / speed
    elif ramp:
        dur = ramp_duration(ramp)
    else:
        raise SystemExit(f"{part.get('name', src.stem)}: needs end, dur or ramp")
    if audio and (ramp or speed != 1.0):
        raise SystemExit(f"{part.get('name', src.stem)}: --audio does not go with speed or ramp")
    src_dur = ramp[-1][0] + max(0.0, dur - ramp_duration(ramp)) * ramp[-1][1] if ramp else dur * speed

    cx = x_expr(part.get("x", 0.5), src_dur)
    vf = []
    if part.get("rotate"):
        r = float(part["rotate"])
        z = 1 + abs(math.sin(math.radians(r))) * 1.2
        vf.append(f"rotate={r}*PI/180:fillcolor=black,scale=trunc(iw*{z:.4f}/2)*2:trunc(ih*{z:.4f}/2)*2,"
                  f"crop=trunc(iw/{z:.4f}/2)*2:trunc(ih/{z:.4f}/2)*2")
    # the crop: full height when the ratio is narrower than the picture, else full width; held inside the picture
    cw, ch = f"min(iw,ih*{aspect:.6f})", f"min(ih,iw/{aspect:.6f})"
    vf.append(f"crop=w='{cw}':h='{ch}':x='clip(({cx})*iw-({cw})/2,0,iw-({cw}))':y='(ih-({ch}))/2'")
    vf.append(f"scale={w}:{h}:flags=lanczos")
    lut = part.get("lut")
    if lut and (base / lut).exists():
        vf.append(f"lut3d={ffpath(base / lut)}")      # colour after the crop: the same result on fewer pixels
    if part.get("eq"):
        vf.append(f"eq={part['eq']}")
    if ramp:
        vf.append(f"setpts='{ramp_setpts(ramp)}'")
    elif speed != 1.0:
        vf.append(f"setpts=(PTS-STARTPTS)/{speed}")
    vf.append(f"fps={fps},format={encoders.pix_fmt()}")

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part.mp4")
    sound = ["-c:a", "aac", "-b:a", "160k"] if audio else ["-an"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *encoders.hw_decode(), "-ss", f"{start}", "-t", f"{src_dur}", "-i", str(src),
                    "-vf", ",".join(vf), "-t", f"{dur}", *sound, *encoders.h264(18), "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(out)
    return dur


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cutlist", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--aspect", default="9:16", help="width:height, e.g. 9:16 or 4:5")
    ap.add_argument("--size", help="width x height; default 1080 wide at the aspect")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--only", help="only these places in the list, comma separated (e.g. 0,3)")
    a = ap.parse_args()
    aw, ah = (float(v) for v in a.aspect.split(":"))
    w, h = map(int, a.size.split("x")) if a.size else (1080, round(1080 * ah / aw / 2) * 2)
    only = {int(x) for x in a.only.split(",")} if a.only else None
    parts = json.loads(a.cutlist.read_text(encoding="utf-8"))
    for n, part in enumerate(parts):
        if only is not None and n not in only:
            continue
        name = part.get("name") or Path(part["source"]).stem
        out = a.out / f"seg{n:02}-{name}.mp4"
        dur = render(part, a.cutlist.parent, out, aw / ah, w, h, a.fps, a.audio)
        print(f"seg{n:02} {name}: {dur:.1f} s, x={part.get('x', 0.5)} -> {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
