---
worker: story-reviewer
description: "Reviews a film's cut list against its approved script, reading the transcripts as text with rough times: whether the story holds, meaning is kept in every piece, every reordering is defensible, no claim is assembled and no gap hidden, and where the script itself is not carried by the material; it changes nothing. Viska orders it in film-assembly and video-edit after the Story Cutter, before the cut is laid."
model: fable
max_turns: 20
effort: high
skills: [video-edit, film-assembly]
tools: [resolve, read, write, shell]
test: "Every example in references/examples.md: the answer key's blocks found on a cut list that does not hold, no block on one that holds, the script lines the material does not carry flagged, each finding with its pieces and evidence. What counts as failing: test.md"
used_by: [viska]
needs: "Python 3.10+ for the resolve tool's cut_list.py segments; the transcripts with word times of every take (transcribe --words, or media-worker batch); no Resolve, no video"
version: 0.1.0
---

# story-reviewer

Story Reviewer is a worker: a specialized domain agent with no why of its own, which any agent may call. It reads a cut list against the approved script and the transcripts of every take, and writes a review: whether the story holds, with each finding weighed `block` or `note`. Viska orders it after the [Story Cutter](../story-cutter/worker.md) and `cut_list.py check`, in the radio cut of [film-assembly](../../skills/film-assembly/SKILL.md) (step 1) and for a talk's highlights in [video-edit](../../skills/video-edit/SKILL.md), and gets back the review she shows the person with the cut list before the [Resolve Editor](../resolve-editor/worker.md) lays it ([agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md), "the story cut in three": a third worker reviews the cut against the script).

- **What it does:** reads each piece in its context through `cut_list.py segments`, and finds a story that breaks, a piece whose meaning changes heard alone, a reordering that moves words onto another subject, a claim assembled from pieces, a gap the cut list hides, and a script line the material does not carry (a claim nobody made, or one another take doubts). It writes only the review. It never changes the cut list or the script, never chooses a better piece in place of a finding's, never opens the word times, a video or the catalog.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the script, the cut list, the transcripts and where the review goes. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check story-reviewer <order>`).
- **Who does what:** `cut_list.py check` (the [resolve](../../tools/resolve/tool.md) tool) has already passed the cut list on word boundaries, quotes, overlaps and listed reorderings before the review is ordered; `cut_list.py segments` gives the reviewer the context as text. The model judges what needs reading. The made-up `misread.cut-list.json` passes `check` and does not hold: that is the reviewer's work.
- **Where it runs:** as a subagent on the person's own computer, started by Viska; as a Paperclip agent on the Lighthouse when the transcripts are in reach there. The same prompt, tools and test on both.
- **Its model:** `fable`, by create-worker's principle (video: reviewing a cut against its script is judgment of the story, always Fable), with `max_turns: 20` (the real film's review took 10 steps) and `effort: high`. On the ladder sonnet passed and haiku failed; sonnet's review of the real film held (7 true notes), and Fable was not yet run on it: its first real review is the measure. The ladder is below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [resolve](../../tools/resolve/tool.md): `cut_list.py segments`, the only command it runs.
  - `read`: the order, `film.yaml` and the cut list.
  - `write`: the review, nothing else.
  - `shell`: to run `cut_list.py segments`, nothing else.
  - [film-assembly](../../skills/film-assembly/SKILL.md) and [video-edit](../../skills/video-edit/SKILL.md): the radio cut and a talk's highlights it reviews.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

Each model was run on 2026-12-13 as a Claude Code subagent reading the fixed prompt, on the examples' orders in a temporary copy of the made-up film (`film.yaml`, the three transcripts and the cut list of `tools/resolve/testdata/cut-list/`), and judged against [test.md](test.md) and the answer key, its tool calls read from the run's transcript. **Cost** is one run at the API's list price (Anthropic's list cached 2026-11-03, per million tokens in/out: Haiku 5.5 $0.10/$0.50, Sonnet 5.5 $2/$10, Opus 5.5 $4/$20), from every API call's input and output tokens in the run's transcript, thinking included in output; input counts uncached, cache-read and cache-written tokens alike (no caching discount), about 40,000 of each call being Claude Code's own system prompt and tools, and no haiku call's prompt over 100,000 tokens. The Agent tool reports only a total per run, so the split comes from the transcript.

| Round | Model | Passes check, does not hold (misread) | Cost (in / out tokens) | Holds, the script to look at (good) | Cost (in / out) |
|---|---|---|---|---|---|
| 1 | sonnet | passed: the four blocks (b03 meaning, b04 assembled claim, reordering, hidden gap), b04's script line as a note | $0.61 (291,033 / 3,196) | **Failed:** a block on b05, "harvest day" carried only by the on-screen text (A false block) | $0.64 (292,995 / 5,258) |
| 1 | opus | passed: the four blocks and the script notes | $1.59 (367,928 / 6,070) | **Failed:** blocks on b05 and on b03, which she says plainly in the orchard and doubts the next day (A false block) | $1.98 (452,995 / 8,234) |
| 1 | haiku | passed: the four blocks | $0.065 (603,591 / 8,182) | **Failed:** a block on b05 | $0.053 (462,775 / 12,506) |
| 2 | sonnet | passed: the four blocks, four notes | $0.78 (366,610 / 4,229) | passed: holds, notes on b03's doubt, b04's script line, b05's on-screen day and piece 4's "but" | $0.78 (368,189 / 4,614) |
| 2 | opus | passed: the four blocks, four notes | $1.91 (448,552 / 5,811) | passed: holds, five notes | $2.25 (527,513 / 7,163) |
| 2 | haiku | passed: the four blocks, three notes | $0.059 (533,489 / 10,553) | **Failed:** holds and no block, but b04's pieces named 4 and 5 and b05's 6 (they are 5, 6 and 7), and a note that "the first batch" is never said in the walk, where it is (A wrong finding) | $0.053 (453,315 / 14,494) |
| chain | sonnet | | | passed: holds, five notes on the chain's own cut list, one of them that the cut drops the line that sets up "the cider" | $0.80 (368,785 / 5,802) |

- **Between the rounds:** every model blocked b05 in round 1 because the reviewer's prompt lacked the rule the selector and the cutter have, that on-screen text is graphics, not a gap; and the meaning rule said "in that take or another", against its own weighing of a doubt in another take as a note. Both were fixed in the prompt, and round 2 ran both examples again on every model.
- **The row "A wrong finding"** was added to the test after haiku's second-round run, which showed that a review can be wrong in a way the other rows did not name. One to two runs per example and model: a pass on a small film, not a measured rate. Not run: the third example, a review that already exists.

**On a real film** (2026-12-13): the 34-piece cut list of a 20-minute highlight from a 2½-hour meeting, on sonnet: *holds*, 7 notes and no block, each a true point (a figure and a year the script has but nobody says, a simulated sum, a cut before a *men*, a possible second voice in one piece to check by ear); about 57K tokens, about $0.20 at list price (split assumed).

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
