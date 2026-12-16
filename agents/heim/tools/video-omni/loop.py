"""Make a clip loop without a jump: the end crossfades into the start.

Usage: python loop.py <in.mp4> <out.mp4> [fade_seconds] [lead_frames]
The first lead_frames frames (default 48) are cut off the start and come back, crossfaded,
at the end, so the last frame is frame lead_frames-1 and the loop starts at frame lead_frames.
Needs ffmpeg and ffprobe on the path. See tool.md.
"""
import subprocess, sys

src, out = sys.argv[1], sys.argv[2]
fade = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
K = int(sys.argv[4]) if len(sys.argv) > 4 else 48

rate = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=r_frame_rate", "-of", "csv=p=0", src], text=True).strip()
num, den = (int(x) for x in rate.split("/"))
fps = num / den
n = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                 "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", src], text=True).strip())
lead = K / fps
offset = (n - K) / fps - fade
has_audio = bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                          "stream=index", "-of", "csv=p=0", src], text=True).strip())
vf = (f"[0:v]select='gte(n\\,{K})',setpts=N/{fps}/TB[a];[1:v]select='lt(n\\,{K})',setpts=N/{fps}/TB[b];"
      f"[a][b]xfade=transition=fade:duration={fade}:offset={offset}[v]")
maps = ["-map", "[v]"]
if has_audio:
    vf += (f";[0:a]atrim=start={lead},asetpts=PTS-STARTPTS[aa];[1:a]atrim=end={lead},asetpts=PTS-STARTPTS[ab];"
           f"[aa][ab]acrossfade=d={fade}[au]")
    maps += ["-map", "[au]", "-c:a", "aac", "-b:a", "128k"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", src, "-filter_complex", vf, *maps, "-r", str(fps),
                "-c:v", "libx264", "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
               check=True)
print(out, f"{n} frames in, loop starts at frame {K}")
