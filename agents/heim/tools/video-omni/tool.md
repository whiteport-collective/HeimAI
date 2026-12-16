---
tool: video-omni
used_by: [viska]
skills: [hero-video]
needs: Python 3, ffmpeg, the Bitwarden CLI, a Gemini API key
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
copied_from: "whiteport-agent-space, tools/design/video-omni/ (tool.md, omni.py, loop.py and lockstill.py), 2026-11-20, when that repo was archived"
---

# video-omni

Generate a short video from a picture with Gemini Omni (Google's video model; Veo was shut down 2026-10-22), loop it seamlessly and hold the still parts still.

In HeimAI-Dev, until the release, the folder is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/video-omni/`.

Generates video from a still picture with `gemini-omni-1.1-flash` through the Gemini Interactions API, and makes a hero video that loops without a jump. Built and used for the HeimAI hero (2026-11-04): picture 51 (a desk by a rainy window over a fjord) became 10 s of 1080p with rain sound.

## Credentials

The Gemini key is Bitwarden item `Gemini API Key`. It is passed in the environment for one command, never written to a file:

```powershell
$env:GEMINI_KEY = bw get password "Gemini API Key" --session $s
python agents/heim/tools/video-omni/omni.py frame.png prompt.txt out.mp4 1080p
Remove-Item Env:GEMINI_KEY
```

## 1. Generate: omni.py

`POST https://generativelanguage.googleapis.com/v1beta/interactions`, model `gemini-omni-1.1-flash`. The `input` holds the picture twice (first and last frame), then the prompt; `response_format` sets `aspect_ratio` (16:9 or 9:16), `resolution` (360p to 4k) and `delivery: "uri"`. The answer comes back in about 75 s; the file is polled (`GET /files/{id}` until `ACTIVE`) and downloaded. There is no duration field: the clip came out at 10 s. The Veo models (`veo-3.1-*`, `predictLongRunning`) answer 404.

- Give the frame at the target ratio (crop to 16:9 first).
- Prompt: "static, locked-off camera, no camera movement", what moves and what stays still, and the sound.

## 2. Loop: loop.py

The first and last frames are similar, not identical. `loop.py` cuts the first 2 s off, crossfades the last 1.5 s of the rest into frames 0–47, and ends on frame 47, so frame 48 follows without a jump (measured 2026-11-04: the seam is one frame step). Audio crossfades the same way.

```bash
python agents/heim/tools/video-omni/loop.py in.mp4 out-loop.mp4
```

## 3. Hold the room still: lockstill.py

AI video redraws every frame a little differently, so edges that should be still shimmer by a fraction of a pixel. That reads as shaking. `lockstill.py` keeps one frame for everything still and takes the video only through a mask (window panes, steam). The mask coordinates are for picture 51 at 1920x1080; draw a new mask for another picture (map where it moves: the per-pixel standard deviation over all frames). The moving areas themselves still shimmer a little (the window, 2026-11-04).

## On a website

`<video autoplay muted loop playsinline>`: autoplay only works muted; give a sound button. H.264, CRF ~20, `-movflags +faststart`.
