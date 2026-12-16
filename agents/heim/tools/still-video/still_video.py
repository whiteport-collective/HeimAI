"""An illustrated podcast: stills over the audio, standing still or zooming slowly, with crossfades.

python still_video.py <shots.tsv> <audio> <out.mp4> [--preview M:SS M:SS] [--zoom 0.06] [--size 1920x1080]

shots.tsv, one shot per line, tab separated, # for comments:
  start (M:SS.s)   image (path, relative to the shots file)   motion (still | in | out | left | right)   fx   fy   [note]
A shot lasts until the next one starts; the last one until the audio ends. fx, fy (0 to 1) is the point an
in or out zoom moves towards or away from; left and right pan across the image at a fixed zoom.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

FPS, X = 25, 0.5   # frames per second; the crossfade between shots, in seconds


def sec(t):
    m, s = t.split(":")
    return int(m) * 60 + float(s)


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for flag in ("--preview",):
        if flag in sys.argv:
            k = sys.argv.index(flag)
            args = [a for a in args if a not in sys.argv[k + 1:k + 3]]
    for flag in ("--zoom", "--size"):
        if flag in sys.argv:
            args = [a for a in args if a != opt(flag, None)]
    if len(args) < 3:
        sys.exit(__doc__)
    shots_path, audio, out = Path(args[0]).resolve(), Path(args[1]).resolve(), Path(args[2]).resolve()
    zoom = float(opt("--zoom", "0.06"))
    w, h = (int(v) for v in opt("--size", "1920x1080").split("x"))
    work = f"{w * 4}:{h * 4}"   # moves are worked out at four times the output, so each step is under a pixel

    rows = []
    for line in shots_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        t, img, motion, fx, fy = line.split("\t")[:5]
        path = (shots_path.parent / img).resolve()
        if not path.exists():
            sys.exit(f"image not found: {path}")
        rows.append((sec(t), path, motion.strip(), float(fx), float(fy)))
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio)],
                               capture_output=True, text=True, check=True).stdout)
    lo, hi = 0.0, end
    if "--preview" in sys.argv:
        k = sys.argv.index("--preview")
        lo, hi = sec(sys.argv[k + 1]), min(end, sec(sys.argv[k + 2]))

    shots = []
    for i, (t, path, motion, fx, fy) in enumerate(rows):
        t2 = rows[i + 1][0] if i + 1 < len(rows) else end
        if t2 > lo and t < hi:
            shots.append([max(t, lo), min(t2, hi), path, motion, fx, fy])

    tmp = Path(tempfile.mkdtemp(prefix="still-video-"))
    clips = []
    for n, (a, b, path, motion, fx, fy) in enumerate(shots):
        dur = b - a + (X if n + 1 < len(shots) else 0)
        frames = max(2, round(dur * FPS))
        clip = tmp / f"shot-{n:03d}.mp4"
        if motion == "still":
            cmd = ["-loop", "1", "-i", str(path), "-vf", f"scale={w}:{h}:flags=lanczos,format=yuv420p", "-r", str(FPS), "-tune", "stillimage"]
        else:
            p = f"(on/{frames - 1})"
            e = f"({p}*{p}*(3-2*{p}))"   # eases in and out
            z, cx, cy = {
                "in": (f"1+{zoom}*{e}", f"{fx}", f"{fy}"),
                "out": (f"{1 + zoom}-{zoom}*{e}", f"{fx}", f"{fy}"),
                "left": (f"{1 + zoom}", f"(0.8-0.6*{e})", f"{fy}"),
                "right": (f"{1 + zoom}", f"(0.2+0.6*{e})", f"{fy}"),
            }[motion]
            vf = (f"scale={work}:flags=lanczos,zoompan=z='{z}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}'"
                  f":d={frames}:s={w}x{h}:fps={FPS},format=yuv420p")
            cmd = ["-i", str(path), "-vf", vf]
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *cmd, "-frames:v", str(frames),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(clip)], check=True)
        clips.append((clip, dur))
        print(f"{n + 1}/{len(shots)} {path.name} {motion} {dur:.1f} s", flush=True)

    inputs, chain, offset, last = [], [], 0.0, "0:v"
    for clip, _ in clips:
        inputs += ["-i", str(clip)]
    for n in range(1, len(clips)):
        offset += clips[n - 1][1] - X
        chain.append(f"[{last}][{n}:v]xfade=transition=fade:duration={X}:offset={offset:.3f}[v{n}]")
        last = f"v{n}"
    graph = ";".join(chain) if chain else "[0:v]null[v0]"
    vout = last if chain else "v0"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-ss", f"{lo:.3f}", "-t", f"{hi - lo:.3f}", "-i", str(audio),
                    "-filter_complex", graph, "-map", f"[{vout}]", "-map", f"{len(clips)}:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-shortest", str(out)], check=True)
    for clip, _ in clips:
        clip.unlink()
    tmp.rmdir()
    print("written", out)


if __name__ == "__main__":
    main()
