---
worker: media-exporter
description: "Makes the files per channel from the masters the person approved, on a local copy of the project: sized for each channel by ffmpeg, named <recording>-<subject>-<channel>-<nn>, never over an earlier export, with credit and client written in and GPS taken out by exiftool's guard. Viska orders it in media-export once the masters are exported from Resolve."
model: haiku
effort: high
skills: [media-export]
tools: [ffmpeg, exiftool, read, shell]
test: "Every example in references/examples.md: each file at its channel's size and name with the next free number, credit and client in and no GPS, a badly named master and a video that would be cropped left under Left, and a stop on a project on a cloud drive. What counts as failing: test.md"
used_by: [viska]
needs: "ffmpeg and ffprobe, ExifTool and Python 3.10+ for exif_guard.py; the project as a local work copy with its masters in export/master/, never on a synced drive"
version: 0.1.0
---

# media-exporter

Media Exporter is a worker: a specialized domain agent with no why of its own, which any agent may call. It does the per-channel part of [media-export](../../skills/media-export/SKILL.md) (Per channel, Metadata): from the masters the person approved, one file per channel in the right size, name and metadata. Viska orders it after the masters are exported from Resolve, and gets back the list of files to copy to the client's drive and show whoever publishes. The thread's list called it *exporter*; the scaffold refuses a one-word name, so it is named for its skill.

- **What it does:** per master and channel, a render into a local work folder ([ffmpeg](../../tools/ffmpeg/tool.md): `web` at most 2400 wide for a photo and 1920 for a video, or the channel's `<W>x<H>` with `fit` or `cover`), then the export through [exiftool](../../tools/exiftool/tool.md)'s guard (`tag --out --strip-gps`: credit, client, the master as source, no GPS), named `<recording>-<subject>-<channel>-<nn>` with the next free number, and read back.
- **What it never does:** choose what goes out, judge consent, crop a video to another shape, export RAW, write the media bank (`media_bank.py` needs Resolve Studio: a widening of this order form, later) or images in documents (image-to-glass's `export.py`), overwrite or delete an export, or publish. Those are Viska's and the person's.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the project's local folder, the masters, the channels, the credit, the client and the work folder. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check media-exporter <order>`).
- **Where it runs:** as a subagent on the computer that holds the work copy, started by Viska; as a Paperclip agent on the Lighthouse when the masters are copied there. Never against the client's drive: video is rendered locally and the drive is the transport ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing)).
- **Its model:** `haiku`, the cheapest there is, where the ladder starts.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [ffmpeg](../../tools/ffmpeg/tool.md): `ffprobe` for sizes, and the web and channel renders into the work folder.
  - [exiftool](../../tools/exiftool/tool.md): `exif_guard.py tag --out` and `read`, the only way a file enters `export/`.
  - `read`: the order and the masters.
  - `shell`: to run the two tools, nothing else. It has no `write`: every file is written by a tool.
  - [media-export](../../skills/media-export/SKILL.md): Per channel and Metadata, the rules it exports by.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-13 | haiku | The first example, run for real on made-up masters in a temporary folder | **Passed:** the three files at 2400 x 1600, 1080 x 1350 and 1920 x 1080, the basket's web file as `-02` beside the untouched `-01`, credit and client in and no GPS (checked afterwards with `ffprobe` and `exiftool`), `P1000205.jpg` and the clip for Instagram left with their reasons |
| 2026-12-13 | haiku | The second example | **Passed:** stopped on `My Drive` before reading or running anything |

**Untried:** real masters from Resolve (TIFF, ProRes `.mov`, 4K), a client's channels file with many channels, and the copy to the client's drive afterwards, which is the ordering agent's. One run per example: a single pass, not a measured rate.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
