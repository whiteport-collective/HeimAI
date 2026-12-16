"""Make a video from one picture with Gemini Omni, using the picture as first and last frame.

Usage: python omni.py <frame.png> <prompt.txt> <out.mp4> [resolution]
Reads the Gemini API key from the environment variable GEMINI_KEY. Uses the Interactions
API (POST /v1beta/interactions, model gemini-omni-1.1-flash). The video comes back inline
as base64, or as a file uri that is polled and downloaded. See tool.md.
"""
import base64, json, os, sys, time, urllib.request, urllib.error

frame, prompt_file, out = sys.argv[1:4]
resolution = sys.argv[4] if len(sys.argv) > 4 else "1080p"
key = os.environ["GEMINI_KEY"]
BASE = "https://generativelanguage.googleapis.com/v1beta"
mime = "image/jpeg" if frame.lower().endswith((".jpg", ".jpeg")) else "image/png"
b64 = base64.b64encode(open(frame, "rb").read()).decode()
prompt = open(prompt_file, encoding="utf-8").read()
H = {"x-goog-api-key": key, "Content-Type": "application/json"}

body = {
    "model": "gemini-omni-1.1-flash",
    "input": [
        {"type": "image", "data": b64, "mime_type": mime},
        {"type": "image", "data": b64, "mime_type": mime},
        {"type": "text", "text": prompt},
    ],
    "response_format": {"type": "video", "aspect_ratio": "16:9", "resolution": resolution, "delivery": "uri"},
}
t0 = time.time()
req = urllib.request.Request(f"{BASE}/interactions", data=json.dumps(body).encode(), headers=H)
try:
    resp = json.load(urllib.request.urlopen(req, timeout=900))
except urllib.error.HTTPError as e:
    sys.exit(f"ERROR {e.code}: {e.read().decode()[:800]}")
print(f"answer after {int(time.time() - t0)} s, status {resp.get('status')}", flush=True)

video = None
for step in resp.get("steps", []):
    for c in step.get("content", []) or []:
        if c.get("type") == "video":
            video = c
if not video and resp.get("output_video"):
    video = resp["output_video"]
if not video:
    sys.exit("no video in response: " + json.dumps(resp)[:800])

if video.get("data"):
    open(out, "wb").write(base64.b64decode(video["data"]))
else:
    fid = video["uri"].split("/files/")[-1].split(":")[0].split("?")[0]
    while True:
        st = json.load(urllib.request.urlopen(urllib.request.Request(f"{BASE}/files/{fid}", headers=H), timeout=60))
        if st.get("state") == "ACTIVE":
            break
        if st.get("state") == "FAILED":
            sys.exit("ERROR: generation failed")
        print("  state", st.get("state"), flush=True)
        time.sleep(5)
    with urllib.request.urlopen(urllib.request.Request(f"{BASE}/files/{fid}:download?alt=media", headers=H), timeout=300) as r:
        open(out, "wb").write(r.read())
print(out, f"{os.path.getsize(out) // 1024} kB")
