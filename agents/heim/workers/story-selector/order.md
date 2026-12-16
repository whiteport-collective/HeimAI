---
lang: en
worker: story-selector
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  script:
    what: "The approved script, as the path of the film's film.yaml (film-production): one beat per entry, every beat status: approved; for a talk's highlights in video-edit, the plan's own film.yaml"
    required: true
    format: [yaml]
    source: "film-production's SKILL.md, The script: film.yaml is the source, one beat per entry with its status (proposal, approved, changed)"
    date: 2026-12-13
  transcripts:
    what: "The transcripts with word times of every clip and take it may choose from, as a list of paths to <stem>.words.json in the folder beside each clip under the project's original/; the worker reads them only as segments, through cut_list.py segments"
    required: true
    format: [json]
    source: "transcribe's tool.md (--words writes <stem>.words.json) and the resolve tool's cut_list.py segments (prints them as text with rough times)"
    date: 2026-12-13
  out:
    what: "Where the selection is written, as a path that does not exist yet, ending in .selection.json, in the film's folder beside where the cut list will lie"
    required: true
    format: [json]
    source: "the selection's shape in this worker's prompt.md: a JSON file the Story Cutter reads"
    date: 2026-12-13
---
# Story Selector: the order form

The fields [Story Selector](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  script: film/cidery-film/film.yaml
  transcripts:
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000101/P1000101.words.json
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000102/P1000102.words.json
    - <media>/projects/cidery/2026-09-13-farm-shop/original/cam-a/P1000103/P1000103.words.json
  out: film/cidery-film/cidery-film-rough-1.selection.json
```

Before the worker starts, `worker.py check story-selector <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **Approve the script first.** Every beat in `film.yaml` must say `status: approved`; the worker stops on any other (film-production, checkpoint 3).
- **Give every take.** The worker chooses between takes only among the transcripts it is given: a second sitting, a retake, the walk as well as the interview. Transcribe first, with word times (`transcribe --words`, or `media-worker batch` at ingest).
- **It runs on an expensive model** and reads only the script and the segments, never the word times, the video or the catalog. Its selection goes to the [Story Cutter](../story-cutter/worker.md), which makes the exact cut list from it; one selection per order, never overwritten.
