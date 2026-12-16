---
tool: upscale
used_by: [viska, the person's own agent, notebooklm-podcast]
needs: Real-ESRGAN ncnn-vulkan (Setup below), ffmpeg
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
---

# upscale

Makes images larger and sharp enough to zoom and pan in a 1080p video: Real-ESRGAN enlarges four times on the graphics card, then ffmpeg scales the result to the target size with Lanczos. Built 2026-11-28 for the stills of a NotebookLM video (1280×720) that were to illustrate a 25-minute podcast with pan and zoom.

## Command

```powershell
powershell -File agents/heim/tools/upscale/upscale.ps1 -In <folder or image> -Out <folder> [-Width 3840] [-Height 2160] [-Model realesrgan-x4plus]
```

| Option | Default | |
|---|---|---|
| `-Width`, `-Height` | 3840 × 2160 | the size written. 4K gives a 1080p video room to zoom in twice at full sharpness |
| `-Model` | `realesrgan-x4plus` | see Models |
| `-Exe` | `~/.venvs/realesrgan/realesrgan-ncnn-vulkan.exe` | where Setup put it |

Takes png, jpg and webp; writes `<stem>.png` per image. Run a folder in the background: about a minute per image.

## Models

Measured 2026-11-28 on a Surface laptop (Intel graphics), a 1280×720 still in a halftone print style (orange and teal, dots and paper grain):

| Model | Time per image | Verdict |
|---|---|---|
| `realesrgan-x4plus` | about 70 s | **Use this.** Keeps the halftone dots and the paper grain, clearly sharper than plain enlargement |
| `realesrgan-x4plus-anime` | about 31 s | Changes the style: the halftone becomes diagonal hatching and the paper grain is smoothed away. Only for flat cartoons without texture |
| `realesr-animevideov3-x2/x3/x4` | not measured | made for anime video frames |

Look at a zoomed crop of the result beside a plain enlargement before running a whole folder: the model that suits one style can ruin another.

## Setup

Once per computer. The program is not in git (43 MB).

1. Download `realesrgan-ncnn-vulkan-20220424-windows.zip` from Real-ESRGAN's official release v0.2.5.0: https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0 (SHA-256 `ABC02804E17982A3BE33675E4D471E91EA374E65B70167ABC09E31ACB412802D`, checked 2026-11-28).
2. Unpack it into `~/.venvs/realesrgan/`, so that `realesrgan-ncnn-vulkan.exe` and its `models/` folder lie there.

No network after that, no keys.

## Side effects and retries

- Reads the sources, never writes next to them.
- **Safe to retry:** an image whose output exists is skipped; a stopped run leaves only `.part.png` files, which the next run overwrites.
- Real-ESRGAN's four-times image (5120 × 2880 from 720p) is temporary and removed once the target size is written.

## Errors

| Exit or message | Meaning, and what to do |
|---|---|
| `2`, `Real-ESRGAN not found` | Do Setup |
| `2`, `Source not found` | Check the path |
| `<image>: Real-ESRGAN failed` | No output from the program: often the graphics driver lacks Vulkan. Update the driver; the run goes on with the next image |

The upscaler invents detail. Read text and numbers in the image against the original before they are shown ([no-invented-claims](../../guardrails/no-invented-claims.md)).
