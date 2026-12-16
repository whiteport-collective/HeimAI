---
tool: video-reframe
used_by: [viska]
needs: Python 3.9+ (standard library), ffmpeg
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
---

# video-reframe

Reframes landscape video to an upright format (9:16, 4:5 or any ratio) with tracking: the crop follows keypoints that glide between each other with an ease in and out, so a speaker or a slide stays in the frame. For social clips cut from a talk, an event or an interview. Ported from Viska's ffmpeg scripts in northwind-kommunikation (`reframe.py`, `framing_sheet.py`), with English keys, any ratio, sound kept on request, and keypoints at their own times.

**Not for** what the editing program does well from its own interface (grading, titles on a timeline): do that there ([film-assembly](../../skills/film-assembly/SKILL.md)). The reel assembly with music is still in Viska's Northwind copy and comes with the event-reel template.

## The cut list

A JSON list of parts, in order; the result is one clip per part.

```json
[
  {"source": "<file>", "start": "1:20:45.04", "end": "1:21:47.04", "name": "1-bank",
   "x": [[0, 0.43], [5.6, 0.43], [7.2, 0.5], [33.4, 0.3], [47.5, 0.55], [49.0, 0.45]]},
  {"source": "<file>", "start": 6567.04, "dur": 30, "x": 0.46}
]
```

| Key | |
|---|---|
| `source` | The file, absolute or relative to the cut list. Only read |
| `start`, and `end` or `dur` | Seconds or `h:mm:ss(.ff)` in the source; `dur` is the length in the result |
| `x` | The crop's centre across the width, 0 to 1. A number: fixed. A list of numbers: keypoints spread evenly through the part. A list of `[seconds, x]`: each keypoint at its own time, to follow a shot change or pan across a wide slide |
| `speed`, `ramp` | A fixed speed, or a curve `[[seconds, speed], …]`, linear between points; the length follows the curve |
| `rotate`, `eq`, `lut` | Straighten (degrees clockwise), an ffmpeg `eq` string after the LUT, a `.cube` file relative to the cut list |
| `name` | The clip's name; default the source's stem |

## Commands

```bash
T=agents/heim/tools/video-reframe
python $T/framing_sheet.py cutlist.json <work>/framing                  # look first: four frames per part with a grid 1–9
python $T/reframe.py cutlist.json <work>/4x5 --aspect 4:5 --audio       # 1080x1350, with the sound
python $T/reframe.py cutlist.json <work>/9x16                           # 1080x1920, silent (a reel gets music)
```

`--size WxH` overrides 1080 wide; `--fps` (25); `--only 0,3` renders only those places.

**Setting `x`:** read the framing sheet. When a part changes shot, a sheet with a frame every two seconds shows where (the ffmpeg recipe in [ffmpeg](../ffmpeg/tool.md)); put keypoints a second either side of each change. A slide wider than the crop gets two keypoints that pan across it while it is on screen.

## Output

`<out>/segNN-<name>.mp4`, NN its place in the list: H.264 at near-lossless quality for further work, AAC 160 kb/s with `--audio`. Written through `.part.mp4`, so a stopped run leaves no half file. Subtitles, a headline and loudness come after, with [ffmpeg](../ffmpeg/tool.md).

## Side effects and retries

- Never writes to the source; writes only in the out folder, and **overwrites a clip with the same name**. Never point it at a delivered export folder ([media-files-stand-still](../../guardrails/media-files-stand-still.md)).
- Safe to retry; `--only` reruns single parts.
- A source on a cloud drive is streamed: only the stretch read is fetched (2026-11-15, a 6.9 GB original on Google Drive: probe in 4 s, two parts of 62 s and 30 s rendered in 39 s).
- Intel Quick Sync or Apple VideoToolbox decode and encode when present (`encoders.py`); `HEIM_NO_HW=1` forces the processor.

## Errors

| Message | Meaning |
|---|---|
| `needs end, dur or ramp` | A part has no length |
| `--audio does not go with speed or ramp` | Sped-up sound is not made here; render silent |
| ffmpeg `CalledProcessError` | Read the ffmpeg line above it: usually a wrong path or a `start` past the end |
