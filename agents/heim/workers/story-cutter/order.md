---
lang: en
worker: story-cutter
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  selection:
    what: "The Story Selector's selection the person has seen, as the path of its <film>-rough-N.selection.json: the passages per beat with their rough times and words"
    required: true
    format: [json]
    source: "the Story Selector's prompt.md, the selection's shape"
    date: 2026-12-13
  transcripts:
    what: "The transcripts with word times of every clip the selection names, as a list of paths to <stem>.words.json in the folder beside each clip under the project's original/"
    required: true
    format: [json]
    source: "transcribe's tool.md (--words writes <stem>.words.json, [{start, end, word}] in seconds) and media-worker's tool.md (batch puts it in the folder beside the clip)"
    date: 2026-12-13
  timeline:
    what: "The name of the timeline the cut is for: <film>-rough-N for a film, <stem>-highlights-N for a talk; letters, digits, '.', '-' and '_'; a new version gets the next number"
    required: true
  out:
    what: "Where the cut list is written, as a path that does not exist yet, ending in .cut-list.json, in the film's folder"
    required: true
    format: [json]
    source: "the resolve tool's cut_list.py: the cut list is a JSON file"
    date: 2026-12-13
---
# Story Cutter: the order form

The fields [Story Cutter](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  selection: film/cidery-film/cidery-film-rough-1.selection.json
  transcripts:
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000101/P1000101.words.json
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000102/P1000102.words.json
  timeline: cidery-film-rough-1
  out: film/cidery-film/cidery-film-rough-1.cut-list.json
```

Before the worker starts, `worker.py check story-cutter <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **The selection first.** The [Story Selector](../story-selector/worker.md) chooses the passages; the Story Cutter only finds them in the word times and cuts them, and judges nothing. A passage it cannot find in the words is a stop, never a new choice: send it back to the selector.
- **Give the transcripts** of every clip the selection names; it reads nothing else, no video and no catalog.
- **One timeline per order.** A new version is a new order with the next number and a new `out`; the worker never overwrites a cut list.
- **Its cut list goes to the [Story Reviewer](../story-reviewer/worker.md)** and the person before the [Resolve Editor](../resolve-editor/worker.md) lays it (film-assembly: every reordering is listed for approval).
