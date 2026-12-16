"""Hold the still parts of the hero video still: the room is one frame, and only the
window panes and the steam come from the video.

Usage: python lockstill.py <in.mp4> <out.mp4> [mask-preview.png]
Coordinates are in the 1920x1080 video.
"""
import subprocess, sys
import numpy as np
import cv2

src, out = sys.argv[1], sys.argv[2]
preview = sys.argv[3] if len(sys.argv) > 3 else None
W, H = 1920, 1080

mask = np.zeros((H, W), np.uint8)
# the left pane, above the desk, without the laptop in front of it
# (down to the desk's back edge, which slopes from y 800 at the left to y 725 at the frame)
cv2.fillPoly(mask, [np.array([(0, 0), (900, 0), (900, 725), (180, 792), (0, 800)])], 255)
cv2.fillPoly(mask, [np.array([(700, 525), (1005, 522), (1100, 720), (770, 775)])], 0)
# the right pane, down to the desk and the chair
cv2.fillPoly(mask, [np.array([(1222, 0), (W, 0), (W, 700), (1640, 690), (1440, 702), (1222, 712)])], 255)
mask = cv2.GaussianBlur(mask, (0, 0), 2.5)
# the steam above the cup, clear of the lamp
steam = np.zeros((H, W), np.uint8)
cv2.ellipse(steam, (1180, 545), (88, 128), 0, 0, 360, 255, -1)
cv2.rectangle(steam, (930, 350), (1166, 452), 0, -1)   # the lamp shade
cv2.rectangle(steam, (980, 452), (1102, 692), 0, -1)   # the lamp's stem and foot
steam = cv2.GaussianBlur(steam, (0, 0), 14)
a = (np.maximum(mask, steam).astype(np.float32) / 255)[..., None]

cap = cv2.VideoCapture(src)
ok, still = cap.read()
fps = cap.get(cv2.CAP_PROP_FPS)
still = still.astype(np.float32)
if preview:
    p = still.copy(); p[..., 2] = np.maximum(p[..., 2], a[..., 0] * 255)
    cv2.imwrite(preview, cv2.resize(p.astype(np.uint8), (960, 540)))

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(fps), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                        "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "-c:a", "copy", out], stdin=subprocess.PIPE)
frame = still
n = 0
while ok:
    f = frame.astype(np.float32)
    o = still * (1 - a) + f * a
    enc.stdin.write(o.clip(0, 255).astype(np.uint8).tobytes())
    n += 1
    ok, frame = cap.read()
enc.stdin.close(); enc.wait()
print(out, n, "frames")
