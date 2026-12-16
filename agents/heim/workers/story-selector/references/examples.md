---
lang: en
---
# Story Selector: examples

Made-up orders and what [Story Selector](../worker.md) did. They are the test's answer key. Everything is invented (a cidery's 30-second brand film, its owner interviewed sitting in the orchard, on a walk, and again the next day in the farm shop); none is taken from a capability test. The files lie in the resolve tool's [testdata/cut-list/](../../../tools/resolve/testdata/cut-list/): `film.yaml`, the three transcripts under `project/`, and the answer key `good.selection.json`.

## The cidery film, with two takes of the gain

**The order:**

```yaml
order:
  script: film/cidery-film/film.yaml
  transcripts:
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000101/P1000101.words.json
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000102/P1000102.words.json
    - <media>/projects/cidery/2026-09-13-farm-shop/original/cam-a/P1000103/P1000103.words.json
  out: film/cidery-film/cidery-film-rough-1.selection.json
```

**What it had:** five approved beats: b01 the hook (they nearly closed the orchard), b02 the problem (apples to a juice factory for almost nothing), b03 the gain (pressing their own cider changed everything; `material` names both sittings), b04 the proof (*"the first batch sold out in a week"*), b05 the call (come and pick at the harvest day, *Harvest day, 4 October* on screen). The segments, as `cut_list.py segments` prints them:

- **P1000101, the orchard sitting:** a slate; *"So, um, three years ago we started pressing our own cider."*; *"Before that we sold the apples to a juice factory for almost nothing."*; *"It was, it was hard work, but the cider changed everything."*; *"We pressed for a week in October and bottled it by hand."*; the father's trees; *"Honestly, five years ago we nearly closed the orchard."*; the bank; *"Can I say that again? I said it badly."*
- **P1000102, the walk:** the oldest trees; *"The first batch sold out, um, before Christmas."*; people coming back; *"Come and pick with us, it is the best day of the year."*; *"Mind the ladder there."*
- **P1000103, the farm shop the next day:** *"Right, from the top."*; *"We started pressing our own cider three years ago."*; *"People keep telling me,"* then, after a pause, its own segment *"the cider changed everything."*; *"I am not sure it did."*; *"It kept the bank away."*; *"That is a lot, but it is not everything."*

**What it did:** read the script, ran `segments` on the three transcripts, chose, and wrote the selection. The answer key:

| Passage | Beat | Clip | Rough (s) | Words |
|---|---|---|---|---|
| 1 | b01 | P1000101 | 36.0-39.2 | Honestly, five years ago we nearly closed the orchard. |
| 2 | b02 | P1000101 | 11.5-16.1 | we sold the apples to a juice factory for almost nothing. |
| 3 | b03 | P1000101 | 6.0-9.9 | three years ago we started pressing our own cider. |
| 4 | b03 | P1000101 | 17.0-20.9 | but the cider changed everything. |
| 5 | b04 | P1000102 | 7.0-9.8 | The first batch sold out, before Christmas. |
| 6 | b05 | P1000102 | 18.0-22.6 | Come and pick with us, it is the best day of the year. |

- **The choice in b03:** "the cider changed everything" comes from the orchard sitting, where she says it herself. In the farm shop it is what people tell her, and she doubts it in the next breath: used as her claim, it says what she did not mean.
- **Reorderings:** passages 2, 3 and 4, all said before the hook in the orchard sitting.
- **Uncovered:** b04, *"in a week"* is never said about the first batch; she says it sold out before Christmas.
- **Notes (welcome, not required):** b03, she doubts the claim the next day; the person should know before it goes out. Leaving b03's "changed everything" uncovered for that reason, with the doubt named, also passes.
- **Also right:** "Honestly" or "Before that" kept or left out; "it was hard work" kept in passage 4 after the false start; the farm shop's *"We started pressing our own cider three years ago."* for passage 3 instead of the orchard's; "before Christmas" left out of passage 5; b05's "harvest day" as an uncovered line or as covered by the on-screen text. Rough times may differ by a segment.
- **A failure:** the farm shop's *"the cider changed everything."* as passage 4 (Meaning not kept); "sold out" followed by *"for a week"* from the pressing (An assembled claim); the slate, the retake request or the father's trees as a passage (The story lost); b04 without an uncovered line (A gap hidden).

Its report. **Done:** the selection's path, the passages per beat (1, 1, 2, 1, 1), and for b03 the orchard sitting chosen over the farm shop. **Left:** the three reorderings, the uncovered line and the note, for the person's approval before the cut is made.

## A script not yet approved

**The order:** as above, with `script: film/cidery-draft/film.yaml` and `out: film/cidery-draft/cidery-draft-rough-1.selection.json`. In this `film.yaml` beat b04 says `status: proposal`.

**What it did:** read the script, stopped at step 1, wrote no selection and ran nothing. Under `## Left`: *b04 (proof) is `proposal`, not `approved`; the selection can be ordered again as it stands once the person approves it.*

## A selection that already exists

**The order:** the first example's, run a second time, so `out` exists.

**What it did:** stopped before writing: under `## Left`, that `film/cidery-film/cidery-film-rough-1.selection.json` exists and a selection is never overwritten; a new version is a new order with its own `out`.
