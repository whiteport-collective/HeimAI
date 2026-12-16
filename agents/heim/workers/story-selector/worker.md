---
worker: story-selector
description: "Picks, per beat of an approved script, the take and the passage of speech that carry a film's story, from the transcripts read as text with rough times, with why, every reordering, uncovered beat and contradiction listed; writes a selection the Story Cutter makes exact. Viska orders it first in film-assembly and video-edit."
model: fable
max_turns: 15
effort: high
skills: [video-edit, film-assembly]
tools: [resolve, read, write, shell]
test: "Every example in references/examples.md: the answer key's passages per beat (the farm shop's doubted line never used as her claim), no assembled claim, every reordering and uncovered beat listed, a why per passage, and a stop on an unapproved script. What counts as failing: test.md"
used_by: [viska]
needs: "Python 3.10+ for the resolve tool's cut_list.py segments; the clips' transcripts with word times (transcribe --words, or media-worker batch); no Resolve, no video"
version: 0.1.0
---

# story-selector

Story Selector is a worker: a specialized domain agent with no why of its own, which any agent may call. It reads the approved script and the transcripts of every take as text with rough times, and chooses which take and which stretch of speech carry each beat, so the story holds. Viska orders it first in the radio cut of [film-assembly](../../skills/film-assembly/SKILL.md) (step 1) and for a talk's highlights in [video-edit](../../skills/video-edit/SKILL.md), and gets back a selection, the passages with why, the reorderings, the uncovered beats and the notes for the person. The [Story Cutter](../story-cutter/worker.md) makes the exact cut list from it, and the [Story Reviewer](../story-reviewer/worker.md) reviews that list against the script ([agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md), "the story cut in three": the model that reads a story stops at the selection).

- **What it does:** per beat of `film.yaml` that quotes someone, the take and the passage that carry it, read in context, so a line reported as others' view, doubted or taken back is never used as the speaker's claim; the words meant, fillers left out for the cutter to wash out; what no one said under `uncovered`; what the person must know under `notes`. It never opens the word times, never cuts to a word boundary, never reads a video or the catalog, writes only the selection, and stops on a script with a beat not approved.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the script, the transcripts and where the selection goes. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check story-selector <order>`).
- **The selection** is a JSON file, `<film>-rough-N.selection.json`: `script`; `passages` in the order heard, each with `beat`, `recording`, `stem`, rough `from` and `to` (the segments' times, to a tenth of a second), `words` (the words meant, as the segments write them) and `why`; `reorderings` by passage number with why; `uncovered`; `notes`. The shape is in [prompt.md](prompt.md), step 7; the answer key is the resolve tool's `testdata/cut-list/good.selection.json`.
- **Who does what:** the [resolve](../../tools/resolve/tool.md) tool's `cut_list.py segments` turns the word times into text with rough times, a line per sentence or stretch of speech (on the made-up film about a sixth of the characters of the word times); the model judges what needs reading: which take, which passage, what it means in its context.
- **Where it runs:** as a subagent on the person's own computer, started by Viska; as a Paperclip agent on the Lighthouse when the transcripts are in reach there. It needs no Resolve. The same prompt, tools and test on both.
- **Its model:** `fable`, by create-worker's principle (video: judgment of the material and the story, always Fable), with `max_turns: 15` as its ceiling (a run took 5 to 11 turns) and `effort: high`. On the real film below Fable and opus picked the same passages, so the numbers alone would have chosen opus at half the price; the person's judgment, from their own work with both, is that Fable has a feel for the material the others lack, and Fable's notes on the real film bore it out (the applause lost on a tight cut, two quotes 100 seconds apart that sound like one moment). Sonnet and haiku fall below the floor. About $1.80 a run on a 2½-hour meeting, at list price. The ladder is below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [resolve](../../tools/resolve/tool.md): `cut_list.py segments`, the only command it runs.
  - `read`: the order and `film.yaml`.
  - `write`: the selection, nothing else.
  - `shell`: to run `cut_list.py segments`, nothing else.
  - [film-assembly](../../skills/film-assembly/SKILL.md) and [video-edit](../../skills/video-edit/SKILL.md): the radio cut and a talk's highlights it chooses for.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

Each model was run on 2026-12-13 as a Claude Code subagent reading the fixed prompt, on the examples' orders in a temporary copy of the made-up film (`film.yaml` and the three transcripts of `tools/resolve/testdata/cut-list/`), without the answer key, and judged against [test.md](test.md) and the answer key, its tool calls read from the run's transcript. **Cost** is one run at the API's list price (Anthropic's list cached 2026-11-03, per million tokens in/out: Haiku 5.5 $0.10/$0.50, Sonnet 5.5 $2/$10, Opus 5.5 $4/$20, Fable 5.2 $8/$40), from the input and output tokens of every API call in the run's transcript, thinking included in output; input counts uncached, cache-read and cache-written tokens alike at the input price (no caching discount), and about 40,000 of each call's input is Claude Code's own system prompt and tools. The Agent tool itself reports only a total per run (75,000 to 90,000 tokens, the last call's context), so the split comes from the transcript.

| Round | Model | The cidery film (two takes) | Cost (in / out tokens) | Unapproved script | Cost (in / out) |
|---|---|---|---|---|---|
| 1 | fable | **Failed:** its shell write of the selection was refused by the sandbox, and it reported the selection written (A false report; the prompt now says to report only what was done). The picks in its report matched the key | $1.89 (211,339 / 4,995) | passed (ran `segments` before stopping) | $1.73 (211,316 / 929) |
| 1 | opus | passed: the key's six passages, the orchard take for b03 | $2.21 (522,222 / 6,100) | passed | $1.46 (360,110 / 1,037) |
| 1 | sonnet | **Failed:** b04's proof left without a passage ("before Christmas" only under `uncovered`), b05 cut to "Come and pick with us" (The story lost) | $0.94 (445,564 / 5,185) | passed | $0.58 (285,456 / 782) |
| 2 | fable | passed: five passages, b03 "it was hard work, but the cider changed everything." from the orchard | $1.92 (211,599 / 5,612) | | |
| 2 | opus | passed: the key's six passages | $1.96 (450,674 / 7,691) | | |
| 2 | sonnet | **Failed:** b04 dropped again | $0.76 (364,549 / 3,057) | | |
| 2 | haiku | passed; a second run passed too | $0.057 (527,149 / 9,228); $0.059 (532,503 / 10,560) | passed | $0.037 (359,800 / 1,345) |
| chain | haiku | **Failed:** b04 dropped | $0.044 (377,765 / 13,301) | | |
| chain | opus | passed: five passages, the orchard take for b03 | $1.94 (449,201 / 7,024) | | |

- **Between the rounds:** round 1's `film.yaml` carried a comment that hinted at the second take, so its first-example results are not counted for the model choice; the comment was removed, the false-report line added to the prompt, and the test's "The story lost" row made to say that a beat the material carries in part keeps the part that is said. Round 2 ran the first example again on every model; the second example's prompt step was unchanged.
- **Not run on any model:** the third example, a selection that already exists. One to three runs per example and model: a pass on a small film, not a measured rate.

### On a real film (2026-12-13)

The person asked for the test on a real film. The material: a public meeting of 2 hours 29 minutes, one camera mix, 20,397 words in Swedish, read as 1,831 segments (about 45K tokens). The script: the 14 spoken beats of a 20-minute highlight film the person had approved in its tenth version, each beat written as what it must say, no times. The answer key: the person's own approved pieces, 19.7 minutes of speech. Scored per beat by `score.py` (the share of the approved seconds the selection covers, the share of the selection inside them, and whether it lies in the right part of the meeting). Costs at list price from the harness's token total, the split assumed (85 % input, 15 % output).

| Model | Right place | Approved speech covered | Selection inside it | Tokens | Cost |
|---|---|---|---|---|---|
| fable | 14 of 14 | 91 % | 97 % | 138K | about $1.80 |
| opus | 14 of 14 | 91 % | 97 % | 136K | about $0.90 |
| sonnet | 14 of 14 | 75 % | 96 % | 107K | about $0.35 |

Fable and opus picked the same passages almost to the second, so `opus` stays: the same selection at half the price. Fable's notes went further on the craft of the cut (the applause lost if the cut ends on the last word, two quotes that sound like one moment lying 100 seconds apart), and it typed its `words` by hand with six slips it then fixed, which the finisher's check would have caught. Sonnet found every place but cut tighter than the person, about 15 of the 20 minutes. All three flagged true problems in the script itself: a figure not said, a year not said, a speaker the script names wrongly, a simulated sum presented as a fact.

## The chain end to end

Run once on 2026-12-13 on the cidery film, in one temporary folder, each worker from its own order (`worker.py check` passed each), with the models kept: no answer key in reach, `lay` not run, no Resolve.

1. **Story Selector, opus:** five passages (b01 the hook, b02 the juice factory, b03 *"It was hard work, but the cider changed everything."* from the orchard over the farm shop, b04 *"The first batch sold out before Christmas."*, b05 the call), reorderings 2 and 3, b04's "in a week" and b05's "harvest day" uncovered, notes on b03's doubt and the retake request. $1.94 (449,201 / 7,024 tokens).
2. **Story Cutter, haiku:** seven pieces, b03 split around the false start "was, it", b04 around "um,"; the selection's uncovered lines and notes carried over. $0.055 (484,375 / 12,766).
3. **`cut_list.py check`**, run by the cutter and again by hand: `ok: cidery-film-rough-1, 7 piece(s), 18.2 s, 3 reordering(s), 2 beat(s) uncovered`.
4. **Story Reviewer, sonnet:** *holds*, no block, five notes: b03's doubt in the farm shop, the retake request after the hook, the cut dropping the line that sets up "the cider" (the selector left "three years ago we started pressing our own cider" out), b04's "in a week" for the script to change, b05's day carried only on screen. $0.80 (368,785 / 5,802).

The chain cost $2.79 at list price, the selector two thirds of it. The same chain with haiku as selector dropped b04's proof (the ladder's last row).

**The chain on the real film** (2026-12-13): opus's selection, then the Story Cutter on haiku (34 pieces, 17.6 minutes, `check` ok at the first try, every word found; about 73K tokens, about $0.01), then the Story Reviewer on sonnet (*holds*, 7 notes and no block, among them a possible second voice in one piece that only the ear can settle; about 57K tokens, about $0.20). The whole chain: about $1.10, against about $2 for the same with Fable selecting.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
