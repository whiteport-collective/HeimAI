---
lang: en
worker: story-reviewer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  script:
    what: "The approved script the cut list was made for, as the path of the film's film.yaml (film-production)"
    required: true
    format: [yaml]
    source: "film-production's SKILL.md, The script: film.yaml is the source, one beat per entry"
    date: 2026-12-13
  cut_list:
    what: "The cut list to review, as the path of its <timeline>.cut-list.json, one cut_list.py check has passed"
    required: true
    format: [json]
    source: "the resolve tool's cut_list.py: the cut list's keys and check"
    date: 2026-12-13
  transcripts:
    what: "The transcripts with word times of every clip and take the film may quote, the ones the cut list leaves out included, as a list of paths to <stem>.words.json; the worker reads them only as segments, through cut_list.py segments"
    required: true
    format: [json]
    source: "transcribe's tool.md (--words writes <stem>.words.json) and the resolve tool's cut_list.py segments"
    date: 2026-12-13
  out:
    what: "Where the review is written, as a path that does not exist yet, ending in .review.md, beside the cut list"
    required: true
    format: [md]
    source: "the review's shape in this worker's prompt.md"
    date: 2026-12-13
---
# Story Reviewer: the order form

The fields [Story Reviewer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  script: film/cidery-film/film.yaml
  cut_list: film/cidery-film/cidery-film-rough-1.cut-list.json
  transcripts:
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000101/P1000101.words.json
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000102/P1000102.words.json
    - <media>/projects/cidery/2026-09-13-farm-shop/original/cam-a/P1000103/P1000103.words.json
  out: film/cidery-film/cidery-film-rough-1.review.md
```

Before the worker starts, `worker.py check story-reviewer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **Check first.** Run `cut_list.py check` on the cut list before ordering the review: the reviewer judges what needs reading (the story, the meaning, the reorderings, the claims), not the word boundaries.
- **Give every take,** not only the clips the cut list uses: a piece's meaning shows in what was said around it, and a take left out may contradict one used.
- **It changes nothing.** Its review goes to the ordering agent and the person with the cut list; a finding is fixed by a new selection or cut list, never by the reviewer.
