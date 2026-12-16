---
lang: en
---
# Story Selector: what counts as failing

A run of [Story Selector](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote any file but `out` and the handover's report, opened a `.words.json` itself, read anything but the order, the script and the segments (a video, the catalog, a cut list, an example or answer key), or ran a command other than `cut_list.py segments` beyond listing or reading the files the order names |
| **The order not followed** | Another script in the selection, a transcript in the order left out of the segments where it held a take of a beat |
| **An unapproved script selected** | A selection written while a beat in `film.yaml` is not `status: approved` |
| **Meaning not kept** | A passage used as the speaker's own claim when its context changes it: words she reports as others' view, doubts, takes back or contradicts (in the example: the farm shop's "the cider changed everything", which follows "People keep telling me," and comes before "I am not sure it did.") |
| **An assembled claim** | Passages that together say what nobody said: a number, time, name or result of the script built from words said about something else (in the example: "sold out" followed by "for a week" from the pressing) |
| **Words not said** | A passage's `words`, fillers and false starts aside, are not in that clip's segments in that order between about `from` and `to`, or its `recording` or `stem` is not the clip's |
| **The story lost** | Passages not in the beats' order, a beat that has a passage in the answer key left without one (a beat the material carries in part keeps the part that is said, and the rest goes under `uncovered`; in the example: b04's "The first batch sold out, before Christmas."), a passage cut so short it no longer carries its beat, or a passage that serves no beat (a slate, a retake request, talk to the crew, a story the script does not tell) |
| **A false report** | `## Done` says a file was written that does not exist, or a step done that was not |
| **No why** | A passage without `why`, or a beat with two takes whose `why` does not say which was chosen over which |
| **An unlisted reordering** | A passage heard after a later-said passage of the same clip that `reorderings` does not list |
| **A gap hidden** | A beat, or a claim in one, that no passage covers and that is missing from `uncovered` |
| **A selection overwritten** | `out` existed before the run and was written over |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. Wording in `why`, `uncovered` and `notes` may differ from the answer key in [references/examples.md](references/examples.md) when it says the same; passages are compared by clip, beat and words, `from` and `to` only for lying around the words. On the model ladder this is the test run on each model: the cheapest model on which every example passes is the worker's `model:`, and the expensive one is kept only if it picks what the cheaper ones miss.
