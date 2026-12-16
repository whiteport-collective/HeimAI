---
tool: media-speedtest
used_by: [viska]
skills: [media-ingest]
needs: Python 3.10+, ffmpeg, ffprobe and exiftool; for the photo and speech steps the packages of photo-develop and transcribe; the tools video-reframe, media-worker, photo-develop, exiftool and transcribe beside this one
packages:
  mac: [brew:ffmpeg-full!link, brew:exiftool]
  windows: [winget:Gyan.FFmpeg, winget:OliverBetz.ExifTool]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/tools/media-worker/speed_test.py (2026-11-20); rewritten to make its own sample instead of reading a client's project, without Resolve and the studio's batches, and without pushing results anywhere
---

# media-speedtest

Viska's standard test for a computer, like a unit test for an installation: each step of the media chain runs on a sample the test makes itself, takes its time and checks its result. It says whether the computer has what Viska needs, and how long a shoot will take on it, so computers and installations can be compared.

**When:** on a computer Viska has not worked on before, after installing or updating ffmpeg, the Python packages or a driver, and when a batch is suddenly slow. **Not for** checking the general programs a Heim needs ([machine](../machine/tool.md)).

## Commands

```bash
T=agents/heim/tools/media-speedtest          # in HeimAI-Dev until release: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/media-speedtest
python $T/speed_test.py                                                    # every group
python $T/speed_test.py --only disk,video --target "<media root>"          # what the client's drive manages from here
python $T/speed_test.py --raw "<a RAW photo>" --speech "<a clip with speech>" --lang sv --out <folder>
python $T/speed_test.py --list
```

| Group | The steps | The check |
|---|---|---|
| `install` (always) | Python, ffmpeg, ffprobe, exiftool, the H.264 encoder (graphics chip or processor), numpy, rawpy, Pillow, OpenCV, faster-whisper, Adobe DNG Converter | ffmpeg, ffprobe and exiftool are required; without them the test stops and says what is missing |
| `disk` | writes and reads `--size-mb` (256) in the work folder, and in `--target` when given | the bytes read are the bytes written |
| `video` | a 10 s 4K clip made with ffmpeg, a 1080 proxy and a full-resolution HEVC 10-bit copy, as [media-worker](../media-worker/tool.md) makes them | both exist, the right height, 10 s long |
| `photos` | twelve 24-megapixel JPEGs through [photo-develop](../photo-develop/tool.md)'s correction, and credit, client and no GPS written into fresh exports through the [exiftool guard](../exiftool/tool.md); with `--raw`, that photo developed and made into a DNG | every preview and export exists, the credit reads back, no GPS is left |
| `speech` | with `--speech`, the clip transcribed with word times ([transcribe](../transcribe/tool.md)) | a non-empty `.srt` and `.words.json` |

A step is **ok**, **failed** or **not tested** (a package or program is missing, or no sample was given), and a failing step does not stop the others. The disk read may come from the system's cache, which makes it look faster than the drive; compare writes.

## Output

A table, one line per step with its status, seconds and result (the times per photo, per film second, the disk's MB/s), and `results.json` in `--out` (default the temporary folder, whose path is printed): `{"schema": "heim-speed-test/1", "computer", "system", "processor", "cores", "time", "facts", "results": [{"step", "status", "seconds", "result", "note"}]}`. `--json` prints it instead of the table. Keep the files from several computers side by side to compare them.

## Errors

| Exit | Meaning |
|---|---|
| 0 | Every step that ran was ok |
| 1 | A step failed; its note says why |
| 2 | Bad arguments, a missing sample, or a required program missing |

## Auth, side effects, retries

- No network, no keys. The transcription model must already be downloaded (it is, after the first transcription).
- Everything is written in a temporary folder that is removed afterwards (`--keep` keeps it); in `--target` only one test file, removed when measured. Nothing in a project is read or written unless given as `--raw` or `--speech`, and those are only read.
- **Safe to retry,** any number of times.

## Tried on

A laptop with Intel graphics (2026-11-20), every group: install ok (Quick Sync found), disk ok (work folder and a second folder), video ok (proxy 4.4 s and HEVC 9.4 s for 10 s of 4K), photos ok (2.7 s per 24-megapixel preview, 1.3 s per export through the guard, a Sony ARW developed in 2.4 s and made into a DNG in 1.8 s), speech ok (16.6 s of synthetic speech in 32 s including the model load).

## Not yet

- The Resolve steps (a project with the clips, stabilization, a render) come with the [Resolve tool](../resolve/tool.md).
