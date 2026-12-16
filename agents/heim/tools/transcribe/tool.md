---
tool: transcribe
used_by: [viska, notebooklm-podcast]
needs: Python 3.9+, ffmpeg, faster-whisper with PyAV below 17 (faster-whisper 1.2.1 passes an argument PyAV 17 removed); on a Mac in ~/.venvs/whisper, on a Python that onnxruntime has wheels for (none for 3.15), run as ~/.venvs/whisper/bin/python; Intel graphics also openvino-genai (meeting-live's setup.ps1 -Preload installs both)
packages:
  mac: [brew:ffmpeg-full!link, venv:whisper:faster-whisper, venv:whisper:av<17]
  windows: [winget:Gyan.FFmpeg, pip:faster-whisper, pip:av<17]
version: 0.1.0
---

# transcribe

Writes the speech in video and audio files to SubRip (`.srt`) on the computer, with KB-Whisper, and optionally the time of every word. For finding what was said in footage, subtitles, and cutting on words. Ported from Viska's `transcribe` in northwind-kommunikation and merged with Heim's [meeting-live](../meeting-live/tool.md): the same model folder, graphics check and speech detection (`meeting-live/refine.py`), so the two never drift apart.

**Not for** meetings and live recordings: those are [meeting-live](../meeting-live/tool.md). A single voice note as plain text: `meeting-live/refine.py --file`.

## Command

```bash
python agents/heim/tools/transcribe/transcribe.py <folder or file> <out folder> [--words] [--lang sv|en|auto]
python agents/heim/tools/transcribe/transcribe.py <file> <out folder> --start 4845 --end 4907 --words   # one stretch of a long file
```

| Option | Default | |
|---|---|---|
| `--model` | `KBLab/kb-whisper-medium` | `KBLab/kb-whisper-small` is faster and enough to find things in the material |
| `--lang` | `sv` | `en`, or `auto` for unknown or mixed |
| `--words` | off | also `<stem>.words.json`: `[{"start", "end", "word"}]`, seconds |
| `--device` | `auto` | `gpu` or `cpu` to force one |
| `--start`, `--end` | the whole file | seconds, a single file only; the times in the output still count from the file's start |

Run long jobs in the background; a folder is taken file by file.

## Output

`<out>/<stem>.srt` per file, and `<stem>.words.json` with `--words`. Written through a `.part` file, so a stopped run leaves no half file.

## Side effects and retries

- Reads the sources, never writes next to them; the audio goes through a temporary wav that is removed.
- **Safe to retry:** a file that already has an `.srt` is skipped, and a file without speech gets an empty `.srt`, so a new run picks up where the last one stopped. To redo a file, remove its `.srt`.
- The model downloads the first time (about 1.5 GB for medium) into the Hugging Face cache; the OpenVINO version is converted once into `~/.venvs/models/`.
- No network after that, no keys.

## The graphics card

`--device auto` runs the graphics card in a child process and lets the processor take whatever is left if it fails. **Found 2026-11-15:** OpenVINO on Intel graphics crashed natively (exit `3221225477`, an access violation) on the second of two Swedish clips, after doing the first in a fresh process; Python cannot catch that. With the child process the run finished anyway: the first clip on the graphics card, the second on the processor.

Measured 2026-11-15, a laptop with Intel graphics, two clips of 62 s and 30 s of a talk: the graphics card 62 s of audio in about 85 s including about 20 s of model load; the processor 30 s of audio in 47 s. Many files in one run pay the load once.

## Errors

| Exit or message | Meaning, and what to do |
|---|---|
| `0` | Done, or nothing left to do |
| `2` | Bad arguments, or the source is missing |
| `3` | Only with `--device gpu` inside the child: no graphics card; the parent continues on the processor |
| `The graphics card stopped (exit …)` | The child crashed; the processor took the rest. Nothing to do; `--device cpu` skips the attempt next time |
| `No module named 'faster_whisper'` | `python -m pip install faster-whisper`. Do not run with `python -I`: it hides user-installed packages |
| `<file>: no audio` | ffmpeg found no audio stream; an empty `.srt` is written |

Whisper can invent text in long silence or music; the speech detection removes most of it. Read names and numbers against the picture before they go on screen ([no-invented-claims](../../guardrails/no-invented-claims.md)).
