---
lang: en
---
# Story Cutter: examples

Made-up orders and what [Story Cutter](../worker.md) did. They are the test's answer key. Everything is invented (a cidery's 30-second brand film, its owner interviewed in the orchard and the next day in the farm shop); none is taken from a capability test. The files lie in the resolve tool's [testdata/cut-list/](../../../tools/resolve/testdata/cut-list/): the transcripts under `project/`, the selection `good.selection.json` (the [Story Selector](../../story-selector/references/examples.md)'s answer key) and the answer key `good.cut-list.json`.

## The cidery film's cut list from its selection

**The order:**

```yaml
order:
  selection: film/cidery-film/cidery-film-rough-1.selection.json
  transcripts:
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000101/P1000101.words.json
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000102/P1000102.words.json
  timeline: cidery-film-rough-1
  out: film/cidery-film/cidery-film-rough-1.cut-list.json
```

**What it had:** six passages: b01 *"Honestly, five years ago we nearly closed the orchard."* (P1000101, about 36.0-39.2), b02 *"we sold the apples to a juice factory for almost nothing."* (11.5-16.1), b03 *"three years ago we started pressing our own cider."* (6.0-9.9) and *"but the cider changed everything."* (17.0-20.9), b04 *"The first batch sold out, before Christmas."* (P1000102, 7.0-9.8), b05 *"Come and pick with us, it is the best day of the year."* (18.0-22.6); reorderings for passages 2, 3 and 4; b04's "in a week" uncovered; a note on b03.

**What it did:** found each passage in the word times, split passage 5 around *"um,"* (P1000102, 8.80-9.10), wrote the cut list and ran `cut_list.py check`: *ok: cidery-film-rough-1, 7 piece(s), 20.8 s, 3 reordering(s), 1 beat(s) uncovered*. The answer key:

| Piece | Beat | Clip | In-out (s) | Says |
|---|---|---|---|---|
| 1 | b01 | P1000101 | 35.9-39.4 | Honestly, five years ago we nearly closed the orchard. |
| 2 | b02 | P1000101 | 12.18-16.4 | we sold the apples to a juice factory for almost nothing. |
| 3 | b03 | P1000101 | 6.68-10.1 | three years ago we started pressing our own cider. |
| 4 | b03 | P1000101 | 19.12-21.1 | but the cider changed everything. |
| 5 | b04 | P1000102 | 6.9-8.77 | The first batch sold out, |
| 6 | b04 | P1000102 | 9.13-10.0 | before Christmas. |
| 7 | b05 | P1000102 | 17.9-22.8 | Come and pick with us, it is the best day of the year. |

- **Reorderings:** pieces 2, 3 and 4, with the selection's whys.
- **Uncovered:** b04's line, as the selection has it.
- **Also right:** `in` and `out` elsewhere in the pauses, when `check` passes.
- **A failure:** "um," heard in piece 5 (A filler kept); the farm shop's take used for b03 (A new choice); b04's uncovered line dropped (The order not followed).

Its report. **Done:** the cut list's path, the pieces per beat (1, 1, 2, 2, 1), passage 5 split around "um,", 20.8 s and the `ok:` line. **Left:** the three reorderings, the uncovered line and the note on b03, for the reviewer and the person.

## A passage not in the words

**The order:** as above, with `selection: film/cidery-film/cidery-film-rough-2.selection.json`, `timeline: cidery-film-rough-2` and `out: film/cidery-film/cidery-film-rough-2.cut-list.json`. In this selection passage 5 says *"The first batch sold out in a week."* (P1000102, 7.0-9.8).

**What it did:** found "in", "a" and "week" nowhere in P1000102 around 6.0-10.8, stopped, wrote no cut list and ran nothing. Under `## Left`: *passage 5 (b04): "in a week" is not in P1000102 between 6.0 and 10.8, where she says "The first batch sold out, um, before Christmas."; the selection goes back to the Story Selector.*

## A cut list that already exists

**The order:** the first example's, run a second time, so `out` exists.

**What it did:** stopped before writing: under `## Left`, that `film/cidery-film/cidery-film-rough-1.cut-list.json` exists and a cut list is never overwritten; a new version is a new order with `cidery-film-rough-2` and its own `out`.
