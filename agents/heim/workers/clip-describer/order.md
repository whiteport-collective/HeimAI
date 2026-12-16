---
lang: en
worker: clip-describer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  recording:
    what: "The recording's folder, <date>-<place>, as a local working copy on this computer: never a path in a synced or cloud folder (Google Drive, Shared drives, My Drive, OneDrive, Dropbox, iCloud, Box)"
    required: true
  clips:
    what: "The clips to describe, as a list of paths to originals under the recording's original/<person>-<camera>/"
    required: true
    format: [mp4, mov, mts, m2ts, mxf]
    source: "media-worker's worker.py: the video originals it transcribes and makes proxies of (VIDEO = .mp4, .mov, .mts, .m2ts, .mxf)"
    date: 2026-12-13
  notes:
    what: "The project's notes, <project>.md: the job, the deliveries, the project's language and the people it may name, with how to recognize them"
    required: true
    format: [md]
    source: "media-ingest's storage.md, Knowledge about the material: <project>.md holds the job and the people who appear"
    date: 2026-12-13
  lang:
    what: "The language spoken in the clips, for a clip whose transcript is missing; empty when every clip has <clip>/<clip>.words.json"
    required: false
    one_of: [sv, en, auto]
    source: "transcribe's tool.md: --lang sv, en or auto"
    date: 2026-12-13
  rows:
    what: "Where the clips' rows for contents.csv are written: a path in the recording's folder that does not exist yet, ending in .csv (clip-rows-<n>.csv)"
    required: true
    format: [csv]
    source: "media-ingest's storage.md (contents.csv and its columns) and media-catalog (each reader writes its rows to its own file, and one writer merges them)"
    date: 2026-12-13
---
# Clip Describer: the order form

The fields [Clip Describer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  recording: <work>/cidery/2026-09-12-orchard
  clips:
    - <work>/cidery/2026-09-12-orchard/original/cam-a/P1000102.MP4
  notes: <work>/cidery/cidery.md
  lang: en
  rows: <work>/cidery/2026-09-12-orchard/clip-rows-1.csv
```

Before the worker starts, `worker.py check clip-describer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **Work on a local copy.** Copy the recording from the client's drive to this computer's work folder first, and copy the result back in one checked go afterwards ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing): work locally, the cloud drive is the transport). The worker stops on a path in a synced folder: transcribing and reading frames over a cloud drive streams every clip.
- **Transcribe first when you can.** `media-worker batch` at ingest leaves `<clip>/<clip>.srt` and `.words.json` beside every clip; the worker transcribes only a clip that has none, and only when `lang` is given.
- **Name the people in `<project>.md`.** The worker names only those the notes name and describes everyone else; add a person to the notes, with how to recognize them, before the order if they should be named.
- **Its rows are a proposal.** Merge `rows` into the recording's `contents.csv`, and look at the descriptions and proposals before the clips go into Resolve (media-catalog: the person approves with a green flag).
