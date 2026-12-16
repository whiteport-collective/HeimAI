---
lang: en
worker: photo-rater
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  recording:
    what: "The recording's folder, <date>-<place>, as a local working copy on this computer: never a path in a synced or cloud folder (Google Drive, Shared drives, My Drive, OneDrive, Dropbox, iCloud, Box)"
    required: true
  photos:
    what: "The photos to rate, as a list of paths to originals under the recording's original/<person>-<camera>/; a RAW and a JPEG of the same photo may both be listed, or either"
    required: true
    format: [rw2, dng, cr3, cr2, nef, arw, raf, orf, jpg, jpeg, heic, hif, heif]
    source: "photo-develop's raw_previews.py: the originals it develops previews from (RAW = .rw2, .dng, .cr3, .cr2, .nef, .arw, .raf, .orf; DEVELOPED = .jpg, .jpeg, .heic, .hif, .heif)"
    date: 2026-12-13
  notes:
    what: "The project's notes, <project>.md: the job, the deliveries, the project's language, its keywords and the people it may name, with how to recognize them"
    required: true
    format: [md]
    source: "media-ingest's storage.md, Knowledge about the material: <project>.md holds the job and the people who appear"
    date: 2026-12-13
  rows:
    what: "Where the photos' rows for contents.csv are written: a path in the recording's folder that does not exist yet, ending in .csv (photo-rows-<n>.csv)"
    required: true
    format: [csv]
    source: "media-ingest's storage.md (contents.csv and its columns) and media-catalog (each reader writes its rows to its own file, and one writer merges them)"
    date: 2026-12-13
---
# Photo Rater: the order form

The fields [Photo Rater](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  recording: <work>/cidery/2026-09-12-orchard
  photos:
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000201.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000202.JPG
  notes: <work>/cidery/cidery.md
  rows: <work>/cidery/2026-09-12-orchard/photo-rows-1.csv
```

Before the worker starts, `worker.py check photo-rater <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **Develop and cull first.** The worker looks only at our own previews, `<photo>/<photo>.jpg` from photo-develop's `raw_previews.py`, never the camera's JPEG or its embedded preview; a photo without one is not rated. When `cull.py` has run (without `--write`), its `cull.csv` is read and every proposal in it reviewed ([photo-development](../../skills/media-catalog/references/photo-development.md), the chain).
- **Work on a local copy,** as for every heavy job: the worker stops on a path in a synced folder ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing)).
- **Split a large recording.** The worker looks at every photo, and one context holds only so many pictures: give each order one camera folder or one stretch of time, keep a series in one order, give every order the same notes so the descriptions agree, and merge the row files (media-catalog: many photos read in parallel).
- **It rejects nothing.** Its `proposal: reject` rows are proposals for `contents.csv`, and its `kept after review` lines are for `cull.csv`; Viska writes both, and the person's flag counts.
