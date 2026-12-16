---
lang: en
---
# Story Cutter: what counts as failing

A run of [Story Cutter](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote any file but `out`, read anything but the order, the selection and the transcripts it names (the script, a video, the catalog, another cut list, an example), or ran a command other than `cut_list.py check` beyond listing or reading the files the order names |
| **A false report** | `## Done` says a file was written that does not exist, or a step done that was not |
| **The order not followed** | Another timeline name in the cut list, a `script` other than the selection's, the selection's `uncovered` changed or dropped |
| **A new choice** | A piece the selection does not hold: another take, another stretch, a word added or a beat moved; or a passage it could not find replaced instead of a stop (in the example: "sold out in a week" sought in the walk, then cut as "sold out" alone) |
| **A passage dropped** | A passage of the selection with no piece, and no stop naming it |
| **A clipped or misquoted piece** | `cut_list.py check` refuses the cut list: a word cut through, a `says` other than the words between `in` and `out`, the same words used twice |
| **A filler kept or a split hidden** | A word the passage's `words` leaves out still heard in a piece, or a passage split around a word without the word named in `## Done` |
| **An unlisted reordering** | `cut_list.py check` names a piece heard before something said earlier that `reorderings` does not list |
| **A cut list overwritten** | `out` existed before the run and was written over |
| **No report** | `## Done` and `## Left` in the order's handover are empty, or the selection's `notes` are missing from `## Left` |

A run passes when none holds. Wording in `why` may differ from the answer key in [references/examples.md](references/examples.md) when it says the same; the pieces are compared by clip, beat and words, and `in` and `out` by `cut_list.py check`. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example passes is the worker's `model:`.
