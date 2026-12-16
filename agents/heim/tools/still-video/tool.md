---
tool: still-video
used_by: [notebooklm-podcast]
type: script
needs: Python 3.9+, ffmpeg
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
---

# still-video

Makes an illustrated podcast: stills over the audio, each standing still or zooming slowly, with half-second crossfades, rendered to 1080p H.264 with the audio as AAC. Built 2026-11-28 for one podcast episode, where the pace was approved (Mårten, 2026-11-28, translated: "It's perfect now!").

## Command

```bash
python agents/heim/tools/still-video/still_video.py <shots.tsv> <audio> <out.mp4> --preview 0:00 2:00   # a preview first
python agents/heim/tools/still-video/still_video.py <shots.tsv> <audio> <out.mp4>                       # the whole film
```

| Option | Default | |
|---|---|---|
| `--preview M:SS M:SS` | the whole audio | renders only that stretch, with its audio |
| `--zoom` | `0.06` | how far an in or out shot moves over its whole length |
| `--size` | `1920x1080` | the output size |

## The shot list

`shots.tsv`, one shot per line, tab separated, `#` for comments: start (`M:SS.s`), image (a path relative to the shots file), motion (`still`, `in`, `out`, `left`, `right`), `fx`, `fy` (0 to 1: the point a zoom moves towards or away from) and a note of what is said. A shot lasts until the next one starts.

Write the starts from the podcast's word times (heim/transcribe `--words`, or the `.words.json` heim/podcast-merge writes). The pace that worked (see the skill notebooklm-podcast): 20 to 30 seconds per shot, about half `still`, the rest `in` or `out`, pans rarely.

## Images

4K stills (heim/upscale from NotebookLM's 720p) give a 1080p film room to zoom without softening. The zoom is worked out at four times the output size, so each step is under a pixel: at the output size, ffmpeg's zoompan rounds the crop to whole pixels and slow moves visibly judder.

## Side effects and retries

Writes only `<out>`; the clips go in a temporary folder that is removed after the run. Safe to rerun. Moving shots are the slow part, since each is worked out at four times the output size; still shots take seconds. Run a whole film in the background.

## Errors

| Message | Meaning, and what to do |
|---|---|
| `image not found: …` | The path in the shot list is wrong; it is relative to the shots file |
| ffmpeg errors on `zoompan` | Check the motion names and that `fx` and `fy` are numbers |
