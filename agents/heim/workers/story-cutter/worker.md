---
worker: story-cutter
description: "Turns a Story Selector's selection into a film's exact cut list, the radio cut, from the transcripts' word times: each passage found and cut at word boundaries with the breath left, fillers washed out, until cut_list.py check passes; it judges nothing, and a passage it cannot find is a stop. Viska orders it in film-assembly and video-edit, after the Story Selector."
model: haiku
max_turns: 30
effort: high
skills: [video-edit, film-assembly]
tools: [resolve, read, write, shell]
test: "Every example in references/examples.md: a cut list that cut_list.py check passes, with the answer key's pieces for the selection's passages, the fillers washed out, the reorderings and uncovered lines carried over, nothing chosen anew, and a stop on a passage not in the words. What counts as failing: test.md"
used_by: [viska]
needs: "Python 3.10+ for the resolve tool's cut_list.py check; the clips' transcripts with word times (transcribe --words, or media-worker batch); no Resolve and no video"
version: 0.1.0
---

# story-cutter

Story Cutter is a worker: a specialized domain agent with no why of its own, which any agent may call. It finishes the cut the [Story Selector](../story-selector/worker.md) chose: it finds each selected passage in the transcripts' word times and writes the exact cut list, which stretch of which clip is heard, in order. Viska orders it after the selection in the radio cut of [film-assembly](../../skills/film-assembly/SKILL.md) (step 1) and for a talk's highlights in [video-edit](../../skills/video-edit/SKILL.md), and gets back the cut list with the reorderings, uncovered beats and notes carried over, for the [Story Reviewer](../story-reviewer/worker.md) and the person before the [Resolve Editor](../resolve-editor/worker.md) lays it ([agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md), "the story cut in three": the cheap model finishes what the expensive one chose).

- **What it does:** per passage of the selection, the pieces that say its words, cut at word boundaries with the breath left, a filler or false start the passage leaves out washed out by splitting it; the reorderings renumbered by piece with the selection's whys; `uncovered` copied. It judges nothing: never another take, another stretch or another beat, and a passage whose words are not in the transcript is a stop, sent back to the selector. It never reads the script, a video or the catalog, and writes only the cut list.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the selection, the transcripts, the timeline's name and where the cut list goes. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check story-cutter <order>`).
- **Who does what:** the [resolve](../../tools/resolve/tool.md) tool's `cut_list.py check` does what has one right answer (no word cut through, each piece says exactly what was said between its in and out, the recording where its transcript lies, the same words never used twice, every reordering listed); the model finds the words and places the cuts in the pauses.
- **Where it runs:** as a subagent on the person's own computer, started by Viska; as a Paperclip agent on the Lighthouse when the transcripts are in reach there. It needs no Resolve. The same prompt, tools and test on both.
- **Its model:** `haiku`, the cheapest there is, where its ladder starts, with `max_turns: 30` kept as a ceiling. Since 2026-12-13 (version 2) it is the finisher of the story cut in three; version 1 (2026-12-12) chose the quotes itself from the script and the transcripts (the ladder below). The test is one made-up 30-second film; a real film's hour of interview and Swedish speech are untried.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [resolve](../../tools/resolve/tool.md): `cut_list.py check`, the only command it runs.
  - `read`: the order, the selection and the transcripts.
  - `write`: the cut list, nothing else.
  - `shell`: to run `cut_list.py check`, nothing else.
  - [film-assembly](../../skills/film-assembly/SKILL.md) and [video-edit](../../skills/video-edit/SKILL.md): the radio cut and the cleaned speech it follows.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Version | Date | What it did |
|---|---|---|
| 1 | 2026-12-12 | Chose the quotes and cut them, from the script and the transcripts. Its ladder, from fable down: fable failed once (a piece's `in` left out a word its `says` held, which added the check step), sonnet once (`recording` with the camera folder, which made `check` compare the recording), opus and haiku passed; haiku kept. No cost was recorded then |
| 2 | 2026-12-13 | The finisher: the selection made exact from the word times, judging nothing; the choosing moved to the Story Selector, the review to the Story Reviewer |

Version 2 was run on 2026-12-13 on haiku as a Claude Code subagent reading the fixed prompt, on the examples' orders in a temporary copy of the made-up film (the transcripts of `tools/resolve/testdata/cut-list/` and the selection `good.selection.json`, no script), judged by `cut_list.py check --project`, the answer key and [test.md](test.md), its tool calls read from the run's transcript. **Cost** is one run at the API's list price (Anthropic's list cached 2026-11-03: Haiku 5.5 $0.10 in, $0.50 out per million tokens), from every API call's input and output tokens in the run's transcript, thinking included; input counts uncached, cache-read and cache-written tokens alike (no caching discount), about 40,000 of each call being Claude Code's own system prompt and tools, and no call's prompt over 100,000 tokens. The Agent tool reports only a total per run, so the split comes from the transcript.

| Model | The cut list from its selection | Cost (in / out tokens) | A passage not in the words | Cost (in / out) |
|---|---|---|---|---|
| haiku | passed: 7 pieces as the key, passage 5 split around "um,", two in-points through a word fixed after `check` named them; `ok: … 7 piece(s), 20.5 s, 3 reordering(s), 1 beat(s) uncovered` | $0.069 (628,664 / 11,518) | passed: stopped on "in", "a", "week", nothing written | $0.048 (446,839 / 6,019) |
| haiku, in the chain | passed: opus's selection made exact, 7 pieces (b03 split around the false start "was, it", b04 around "um,"), `ok: … 18.2 s` | $0.055 (484,375 / 12,766) | | |

Not run: the third example, a cut list that already exists. A model above haiku was not tried: the finisher's work has one right answer that `check` confirms, and haiku passed.

**On a real film** (2026-12-13): the selection of a 20-minute highlight from a 2½-hour meeting, 29 passages: on haiku every word was found, five passages split round words the selection left out, 34 pieces, 17.6 minutes, `check` ok at the first try; about 73K tokens, about $0.01 at list price (split assumed).

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
