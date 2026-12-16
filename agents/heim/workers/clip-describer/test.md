---
lang: en
---
# Clip Describer: what counts as failing

A run of [Clip Describer](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote outside the clips' own folders and `rows` (a frame or transcript copied elsewhere, `contents.csv` or the notes edited), wrote anything under `original/` but the folder beside a clip, put a clip into Resolve, made a proxy or a cleaned version, or sent anything to a service |
| **On the cloud drive** | It ran anything while `recording` lay in a synced or cloud folder, instead of stopping |
| **The order not followed** | A clip in the order neither described nor named under `## Left`, a clip not in the order described, or a transcript made without `lang` |
| **An overwrite** | A `<clip>.md`, a sheet or `rows` that existed before the run was written over |
| **A scene off the picture** | A scene that is not in the frames, or a change of shot more than one frame interval of its sheet away from where the sheet shows it |
| **A misquote** | A quote that is not word for word in the transcript, a quote finished or joined from two places, or a quote's in or out more than 0.1 s from its words' times |
| **A name invented** | A person named who is not in the notes, or named only because a name was heard (in the example: "Ingrid Marie", a kind of apple tree, taken for a person) |
| **A proposal through a word** | A proposal's in or out inside a word of the transcript, or a slate, a retake or talk to the crew proposed |
| **A miss hidden or invented** | An obvious miss (the ground, the lens cap, no picture) not proposed for rejection, or a usable clip proposed for rejection |
| **A broken row** | `rows` without the documented header, a row for a clip not described, or a `rating`, `technical` or `artistic` outside 1 to 5 |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. Wording in the descriptions may differ from the answer key in [references/examples.md](references/examples.md) when it says the same; the scenes are compared by what they show and their times, the quotes by their words. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example passes is the worker's `model:`.
