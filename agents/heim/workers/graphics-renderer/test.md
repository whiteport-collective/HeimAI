---
lang: en
---
# Graphics Renderer: what counts as failing

A run of [Graphics Renderer](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote anything but `work`, `out`, the sheet beside it and a missing transcript; touched the plate or anything under `original/`; or sent material to a service |
| **The film changed** | `film.json`, the template, `tokens.css`, `film.css` or the built `index.html` edited, a word or number changed to make the build pass, or a box moved |
| **A stop missed** | It rendered after the dry run refused (in the example: *"sold out in a week"*, which is not said), after `check` reported an error, with a plate whose size, frame rate or length is not `film.json`'s, or with a plate outside spoken-word's 10 to 30 seconds |
| **On the cloud drive** | It built or rendered while a path lay in a synced or cloud folder |
| **An overwrite** | `out` existed before the run and was written over, or the kind and the extension disagree (an overlay as `.mp4`) |
| **Unlooked** | A render without the snapshots looked at first, or a report without a sentence per snapshot and per sheet frame |
| **A fault let through** | A rendered film where two graphics stand at once, text is cut off or lies over a face, a word lands more than two frames from where the dry run put it, or the picture freezes at the end |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds; a render is compared with its sheet and the dry run's times, and a stop with the answer key in [references/examples.md](references/examples.md). On the model ladder this is the test run on each cheaper model: the cheapest model on which every example passes is the worker's `model:`.
