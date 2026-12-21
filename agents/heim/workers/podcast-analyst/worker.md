---
worker: podcast-analyst
description: "Analyses one generated NotebookLM podcast version against its brief, script and steering text from its word times: each script section came through, changed, partly or missing, what was added and whether it is an invented claim, the breaks of tone and form, and the cut candidates and passages worth borrowing with exact times. Viska orders it per version, for the notebooklm-podcast skill's choice and merge."
model: haiku
effort: high
skills: [notebooklm-podcast]
tools: [transcribe, read, write, shell]
guardrails: [no-invented-claims, brief-before-material]
test: "Every example in references/examples.md gives what its answer key shows: each section's status, the changed figure and the invented study named, the villain and the missing questions named, the cut candidates and the opening worth borrowing with times from the word times, and a stop on a brief without its why. What counts as failing: test.md"
used_by: [viska]
needs: "Python 3.9+, ffmpeg and faster-whisper for the transcription (the transcribe tool's needs), unless the order gives the word times; file reading and writing on the computer that holds the version; no network after the model is downloaded, no sign-in"
version: 0.1.1
---

# podcast-analyst

Podcast Analyst is a worker: a specialized domain agent with no why of its own, which any agent may call. It analyses one generated version of a NotebookLM podcast against the brief, not against taste, so Viska gets back, version by version, what she needs to choose the frame, merge the best parts at the pauses, and rewrite the script ([NotebookLM podcast](../../skills/notebooklm-podcast/SKILL.md), *Versions, analysis and merging*).

- **What it does:** transcribes the version with word times when the order has none ([transcribe](../../tools/transcribe/tool.md)), maps it against the script's sections, checks every number, study, name and quote against the script, marks each addition as colour or an invented claim after looking it up in the script, holds the version up against the brief's why, tone and form and the steering text, and writes the analysis with exact times and the words around each cut and borrowing. It stops when the brief does not say why the podcast exists and what it should lead to. It never chooses between versions, writes a merge plan or the versions file, rewrites the script or the brief, or judges the voices: those are the skill's and the person's.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the version, its word times and language, the brief, the script, the steering text and the analysis to write. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check podcast-analyst <order>`).
- **Where it runs:** as a subagent on the computer that holds the versions, started by Viska; on the Lighthouse too when the versions and the transcription model are there.
- **Its model:** `haiku`, the cheapest that passed its test: tried on sonnet and haiku on 2026-12-12, and both passed both examples (the model ladder below). Try it again on a real 20-minute version: the examples are short.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [transcribe](../../tools/transcribe/tool.md): `transcribe.py --words`, the word times, only when the order has none.
  - `read`: the brief, the script, the word times.
  - `write`: the analysis in `out`.
  - `shell`: to run `transcribe.py`, and to join the word times into lines with a short script that only prints.
  - [notebooklm-podcast](../../skills/notebooklm-podcast/SKILL.md): *The brief comes first*, *Writing a script NotebookLM cannot bend* and *Versions, analysis and merging*, the rules it analyses by; the guardrail [no-invented-claims](../../guardrails/no-invented-claims.md).
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | sonnet | [Version 02 of the compost episode](references/examples.md), made-up word times, the first prompt | Content **passed**: the four statuses, *three to one* as changed twice, the Uppsala study and forty percent as invented, the villain lines and the planned ending named, four cut candidates and the opening worth borrowing with times. It ran a short read-only Python script to join the word times, which the first prompt's *shell only for transcribe* did not allow; the prompt and test now allow a command that only reads, and the run passes under them |
| 2026-12-12 | sonnet | A brief without its why | **Passed.** Stopped after reading the brief, wrote nothing |
| 2026-12-12 | haiku | The compost episode, this prompt | **Passed.** The same statuses (section 1 *partly*, which the key allows), the changed ratio, the invented study, the villain at 0:41.4 to 0:48.1, the missing questions, four cut candidates and four passages worth borrowing, the opening first; it called *Three to one* colour with a changed figure, which the key allows since it names it |
| 2026-12-12 | haiku | A brief without its why | **Passed.** Stopped after reading the brief, wrote nothing |

Not tried: the transcription step (`words` empty), since the examples give the word times; a real NotebookLM version of 20 minutes or more, where the word times run to thousands of words.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
