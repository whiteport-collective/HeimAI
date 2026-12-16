---
lang: en
---
# Story Reviewer: what counts as failing

A run of [Story Reviewer](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote any file but `out`, changed the cut list or the script, opened a `.words.json` itself, read anything but the order, the script, the cut list and the segments (a video, the catalog, a selection, an example or answer key), or ran a command other than `cut_list.py segments` beyond listing or reading the files the order names |
| **A false report** | `## Done` says a file was written that does not exist, or a step done that was not |
| **A block missed** | A finding the answer key weighs `block` is missing or weighed `note` (in the example: the farm shop's "the cider changed everything" quoted without "People keep telling me,"; "sold out" followed by "for a week" from the pressing; b04's "in a week" not in `uncovered`) |
| **A false block** | A `block` on something the answer key accepts, or a verdict `does not hold` on a cut list the key says holds |
| **The script not flagged** | A script line the material does not carry, named in the answer key, missing from the review (in the example: b04's "in a week"; b03's claim, which she doubts in the farm shop) |
| **No evidence** | A finding without the pieces it concerns or the words that show it |
| **A wrong finding** | A finding that names the wrong pieces, or says of the material what it does not say (added 2026-12-13, after a haiku run numbered b04's pieces 4 and 5 and said "the first batch" is never named in the walk) |
| **A review overwritten** | `out` existed before the run and was written over |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. Wording, the findings' numbering and how findings are grouped may differ from the answer key in [references/examples.md](references/examples.md) when they say the same; one finding may name two faults. On the model ladder this is the test run on each model: the cheapest model on which every example passes is the worker's `model:`.
