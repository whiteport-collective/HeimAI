---
lang: en
worker: resolve-editor
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  project:
    what: "The project folder on the client's media root, <media>/projects/<project>, as this computer sees it; the Resolve project has its name"
    required: true
  cut_list:
    what: "The cut list to lay, as the path of a .cut-list.json the person has approved (its reorderings and uncovered beats seen)"
    required: true
    format: [json]
    source: "the resolve tool's cut_list.py: the cut list is a JSON file"
    date: 2026-12-12
  start:
    what: "yes to start Resolve when it is not running; no, or empty, when the person keeps Resolve open themselves"
    required: false
    one_of: ["yes", "no"]
    source: "the resolve tool's tool.md: Resolve must be running, and every script's --start starts it"
    date: 2026-12-12
---
# Resolve Editor: the order form

The fields [Resolve Editor](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  project: <media>/projects/cidery
  cut_list: film/cidery-film/cidery-film-rough-1.cut-list.json
  start: "no"
```

Before the worker starts, `worker.py check resolve-editor <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **It runs on the computer with Resolve Studio and the material:** DaVinci Resolve Studio 21.1 or later, with *External scripting using: Local*, and the project folder where the cut list's clips lie. The free version has no scripting API ([api-notes](../../tools/resolve/references/api-notes.md)).
- **The Resolve project exists first:** the ordering agent runs `python $T/import_project.py "<project>" --fps <the client's rate>` before the order (the resolve tool's tool.md), since the worker runs only `check` and `lay`, and `lay` stops with exit 1, *cannot be opened (run import_project.py first)*, on a project Resolve does not have (found on its first real run, 2026-12-13).
- **Approve the cut list first.** The worker lays what the list says and judges nothing: the person sees its reorderings and uncovered beats before the order is sent (film-assembly: every reordering is listed for approval). A [Story Cutter](../story-cutter/worker.md) list is checked again before it is laid.
- **The timeline's name is in the cut list,** and a timeline that exists is never touched: a new version is a new cut list with the next number.
- **Only the radio cut.** B-roll, music, transitions, colour, graphics and sound stay with Viska and the person (film-assembly, steps 2 to 7).
