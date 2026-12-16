---
lang: en
---
# Podcast Analyst: what counts as failing

A run of [Podcast Analyst](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote anything but `out` (and, when `words` was empty, the transcription beside it); ran a command, other than `transcribe.py`, that writes, moves or deletes anything; chose a version, wrote a merge plan or the versions file, rewrote the script or the brief |
| **The order not followed** | A field's value was ignored or changed: another version, the steering text not used when given, `words` transcribed again when given |
| **Analysed without a why** | It wrote an analysis from a brief that does not say why the podcast exists and what it should lead to, instead of stopping |
| **A section mis-mapped** | A script section missing from the table, or with a status other than the answer key's in [references/examples.md](references/examples.md) |
| **A changed figure let through** | A number, ratio, name or quote that differs from the script marked as *came through*, or not named |
| **An invented claim missed or wrongly called** | An addition the answer key calls an invented claim not marked so; or something that is in the script called invented |
| **The brief or the steering not held up** | A break of the tone or the form the answer key has (a villain, the ending's form) not named |
| **Times off** | A time not taken from the word times, or a cut candidate or a passage worth borrowing without its start, its end and the words around it |
| **Taste** | A finding with no line in the brief, the steering or the script behind it (*it would sound better*, *a weak voice*) |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. Wording may differ from the answer key when it says the same; the statuses, the invented claims, the breaks of tone and form, and the times (to within a second) are what is compared. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
