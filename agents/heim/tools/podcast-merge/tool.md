---
tool: podcast-merge
used_by: [notebooklm-podcast]
type: script
needs: Python 3.9+, ffmpeg; word times from heim/transcribe --words
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
---

# podcast-merge

Merges versions of a podcast into one, cutting in the pauses between words, so the best parts of several NotebookLM generations become one version. Built 2026-11-28 for one podcast episode: version 02 as the frame, the opening, a story and the last line from version 01; the owner could not hear the joins.

## Command

```bash
python agents/heim/tools/podcast-merge/podcast_merge.py <plan.json> --plan   # print the cuts and where the joins fall
python agents/heim/tools/podcast-merge/podcast_merge.py <plan.json>          # write the merged podcast
```

The plan is JSON beside the audio (the format is at the top of `podcast_merge.py`): the sources, each an audio file and its `.words.json`, and the segments in order, each `[source, first words, stop before these words]`, `null` for the start or the end. Phrases are matched without case and punctuation.

## What it does

- **The cut:** the middle of the pause between the two words, then moved to the quietest 20 ms within 0.25 s, since Whisper's word times are not exact.
- **The sound:** each source brought to the same loudness, a 30 ms fade at each join inside the pause, the whole normalised to −16 LUFS, AAC 128 kb/s.
- **Writes** `<out>` and `<out stem>.words.json`, the merged word times, for illustrating the podcast (still-video) without transcribing it again.

## Checking the joins

`--plan` prints where each join falls in the result. Cut a few seconds around each join and transcribe them in one run (`transcribe <folder of clips> <out> --lang en`): every join should read as whole words and lines that follow on. Then the person listens.

## Side effects and retries

Reads the sources, never writes next to them except `<out>` and its word file. Safe to rerun; it overwrites its own output. The work files are removed after a run.

## Errors

| Message | Meaning, and what to do |
|---|---|
| `<source>: not found after …` | The phrase is not in the word times there. Copy the words from the transcript; the first words must come after the segment's start |
| `ffmpeg` not found | Install ffmpeg (heim/ffmpeg) |
