"""Stabilizes a handheld stretch harder than Resolve's Stabilize() (which the scripting API cannot tune), into an
intermediate ProRes 422 HQ file for the timeline. Only the stretch used is stabilized (--start, --length): a pan over the
whole clip is not corrected, only the tremor in the seconds that show.

    python steady.py <clip> <out.mov> --start <s> --length <s> [--seconds 1.5] [--zoom-max 1.15] [--rotation]
                     [--width 1080 --height 1920]

The motion between frames (shift and rotation, OpenCV) is smoothed with a Gaussian curve (--seconds is how slowly the
camera may move: higher is more like a tripod), and each frame is moved back and zoomed in as much as needed for the
edges not to show (at most --zoom-max; the correction is limited so the edges never show). Rotations above 2 degrees
between two frames count as mismeasurements. Colour is decoded and encoded in BT.709 by ffmpeg, so the clip matches the
others on the timeline and its LUT fits. Never writes under original/, never over an existing file.

What was learned: a fast sweep cannot be rescued, pick other seconds; the path is smoothed with its ends extended as a
straight line (mirrored ends turn a pan into a V); motion is measured around the frame's centre, not its corner;
measure at half resolution, low-resolution phase correlation misses tremor under 7 px.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def fps_of(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "default=nw=1:nk=1", str(f)], capture_output=True, text=True, check=True).stdout.split()[0]
    n, d = out.split("/")
    return float(n) / float(d)


def frames(f, w, h, start, length):
    """The stretch's frames as RGB at w x h (ffmpeg turns them by the clip's rotation)."""
    import numpy as np
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start}", "-t", f"{length}", "-i", str(f), "-an", "-vf",
                          f"scale={w}:{h}:in_color_matrix=bt709:in_range=tv:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    n = w * h * 3
    while (b := p.stdout.read(n)) and len(b) == n:
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def motion(f, w, h, start, length, rotate):
    """The motion between each pair of frames: (dx, dy, angle) in w x h pixels."""
    import numpy as np
    import cv2
    prev, out = None, []
    for fr in frames(f, w // 2, h // 2, start, length):
        g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY)
        if prev is not None:
            pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 12)
            m = None
            if pts is not None and len(pts) >= 8:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None)
                ok = st.ravel() == 1
                if ok.sum() >= 8:
                    m, _ = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC)
            da = np.arctan2(m[1, 0], m[0, 0]) if m is not None else 0.0
            if m is not None and abs(da) < np.radians(2):   # the centre's shift, not the corner's
                cx, cy = w / 4, h / 4
                mx, my = m @ [cx, cy, 1]
                out.append(((mx - cx) * 2, (my - cy) * 2, da if rotate else 0.0))
            else:
                out.append((0.0, 0.0, 0.0))
        prev = g
    return np.array(out).reshape(-1, 3)


def smooth(x, sigma):
    """Gaussian smoothing along time, the ends extended as a straight line."""
    import numpy as np
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.pad(x, ((r, r), (0, 0)), mode="reflect", reflect_type="odd")   # odd: an even pan continues past the edge
    return np.stack([np.convolve(pad[:, i], k, mode="valid") for i in range(x.shape[1])], 1)


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--start", type=float, required=True); ap.add_argument("--length", type=float, required=True)
    ap.add_argument("--seconds", type=float, default=1.5, help="how slowly the camera may move (default 1.5)")
    ap.add_argument("--zoom-max", type=float, default=1.15)
    ap.add_argument("--rotation", action="store_true", help="correct rotation too (the measure is less certain)")
    ap.add_argument("--width", type=int, default=1080); ap.add_argument("--height", type=int, default=1920)
    o = ap.parse_args()
    import numpy as np
    import cv2
    dst = Path(o.dst)
    common.guard_write(dst)
    if dst.exists():
        raise common.Refused(f"{dst} exists; pick a new name")
    if not Path(o.src).exists():
        print(f"no such file: {o.src}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    w, h, fps = o.width, o.height, fps_of(o.src)
    d = motion(o.src, w, h, o.start, o.length, o.rotation)
    pos = np.vstack([[0, 0, 0], np.cumsum(d, 0)])
    corr = smooth(pos, o.seconds * fps) - pos
    need = 1 + 2 * np.max(np.abs(corr[:, :2]) / [w, h]) + np.max(np.abs(corr[:, 2])) * (w + h) / min(w, h)
    z = min(need, o.zoom_max)
    corr[:, 2] = np.clip(corr[:, 2], -np.radians(1), np.radians(1))
    edge = (1 - 1 / z) / 2 - np.max(np.abs(corr[:, 2])) * (w + h) / min(w, h) / 2
    corr[:, 0] = np.clip(corr[:, 0], -edge * w, edge * w)
    corr[:, 1] = np.clip(corr[:, 1], -edge * h, edge * h)
    part = dst.with_name(dst.stem + ".part" + dst.suffix)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", f"{fps}",
                            "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le",
                            "-c:v", "prores_ks", "-profile:v", "3", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-colorspace", "bt709", str(part)], stdin=subprocess.PIPE)
    c = (w / 2, h / 2)
    for i, fr in enumerate(frames(o.src, w, h, o.start, o.length)):
        dx, dy, da = corr[min(i, len(corr) - 1)]
        M = cv2.getRotationMatrix2D(c, float(np.degrees(-da)), float(z))   # turn and zoom around the centre ...
        M[:, 2] += [dx * z, dy * z]                                           # ... and move back
        enc.stdin.write(cv2.warpAffine(fr, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit("ffmpeg failed")
    part.replace(dst)
    print(f"{dst}: {len(pos)} frames, zoom {z:.2f} (needed {need:.2f}), largest correction "
          f"{np.max(np.abs(corr[:, :2])):.0f} px, {np.degrees(np.max(np.abs(corr[:, 2]))):.1f} deg")


if __name__ == "__main__":
    main()
