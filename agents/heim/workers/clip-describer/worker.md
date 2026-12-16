---
worker: clip-describer
description: "Transcribes and describes each clip of a recording on a local work copy: the transcript when missing, contact sheets with times, and <clip>.md with the scenes and their times, the quotes as said, the light, the scores and proposals with in and out, plus the clips' rows for contents.csv. Viska orders it in media-catalog after media-ingest."
model: haiku
effort: high
skills: [media-catalog]
tools: [transcribe, ffmpeg, read, write, shell]
test: "Every example in references/examples.md: the scenes where the picture changes, the quotes word for word, only the notes' people named, every proposal between words, the obvious miss proposed for rejection, the clip without a transcript or lang left, and a stop on a recording on a cloud drive. What counts as failing: test.md"
used_by: [viska]
needs: "Python 3.10+, ffmpeg and ffprobe; Heim's transcribe tool (faster-whisper) when a clip has no transcript; the recording as a local work copy, never on a synced drive"
version: 0.1.0
---

# clip-describer

Clip Describer is a worker: a specialized domain agent with no why of its own, which any agent may call. It makes a recording's clips searchable: per clip, what it shows with its scenes and times, what is said as it was said, its scores and what its parts can be used for. Viska orders it in [media-catalog](../../skills/media-catalog/SKILL.md) (The clips) once the material is copied and the transcripts are made, and gets back a description beside each clip and the rows to merge into `contents.csv`, before she puts the usable clips into Resolve for the person's green flag.

- **What it does:** per clip in the order, the transcript with word times when it is missing and the order gives the language ([transcribe](../../tools/transcribe/tool.md)), its length and contact sheets with the time on each frame ([ffmpeg](../../tools/ffmpeg/tool.md)), then `<clip>/<clip>.md` (the clip in one sentence, the scenes with times, the quotes word for word, the light, the technical and artistic scores, proposals with in and out between words) and one row per clip in its own rows file. An obvious miss is proposed for rejection with a reason; nothing is deleted or moved.
- **What it never does:** put clips into Resolve, make proxies or cleaned versions, rate photos, write the recording's or project's notes, `log.md` or `contents.csv` itself, name a person the notes do not name, correct or join a quote, or run on a recording that lies on a cloud drive. Those are Viska's and the other tools'.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the recording's local folder, the clips, the project's notes, the language for a missing transcript and where its rows go. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check clip-describer <order>`).
- **Where it runs:** as a subagent on the computer that holds the work copy, started by Viska; as a Paperclip agent on the Lighthouse only when the material is copied there. Never against the client's drive: heavy jobs run locally and the drive is the transport ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing)), and it sends nothing to any service.
- **Its model:** `haiku`, the cheapest that passed the ladder below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [transcribe](../../tools/transcribe/tool.md): `transcribe.py --words` for a clip without a transcript, only with `lang`.
  - [ffmpeg](../../tools/ffmpeg/tool.md): `ffprobe` for the length, and the contact sheet with times from Find shot changes.
  - `read`: the notes, `ingest.csv`, the transcripts and the sheets (it looks at them).
  - `write`: `<clip>.md` per clip and the rows file, nothing else.
  - `shell`: to run the two tools, nothing else.
  - [media-catalog](../../skills/media-catalog/SKILL.md): The clips, the rules it describes by.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

Each model ran as a subagent with the fixed prompt, on the examples' orders in a temporary copy of the made-up recording (three clips drawn as simple shapes and made into video with ffmpeg, the walk's transcript given, `lang` empty), and was judged by [test.md](test.md) and the answer key.

| Date | Model | The walk, a clip without a transcript, a miss | The cloud drive |
|---|---|---|---|
| 2026-12-13 | sonnet | passed: four scenes (changes at 6, 18 and 24 s on a sheet with a frame every 2 s), the five quotes word for word with *um*, Karin named from the notes, the man described, *Ingrid Marie* left as the trees, P1000103 left, P1000104 rejected | not run |
| 2026-12-13 | haiku | passed: the same scenes and quotes, five proposals all between words, P1000103 left, P1000104 rejected | passed: stopped on `Shared drives` before reading or running anything |

**Untried:** real footage (drawn shapes are far easier to read than a real crowd, a dissolve or a dark room), Swedish speech, a clip over five minutes with several sheets, and the transcribe step itself, since the example's transcript was given (the tool on its own is tried as its tool.md records). One run per example and model: a single pass on a small recording, not a measured rate. Try it on the first real recording, and move up to sonnet if the scenes or quotes fail there.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
