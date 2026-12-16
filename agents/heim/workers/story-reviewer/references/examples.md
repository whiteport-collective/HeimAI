---
lang: en
---
# Story Reviewer: examples

Made-up orders and what [Story Reviewer](../worker.md) did. They are the test's answer key. Everything is invented (a cidery's 30-second brand film, its owner interviewed in the orchard, on a walk, and the next day in the farm shop); none is taken from a capability test. The files lie in the resolve tool's [testdata/cut-list/](../../../tools/resolve/testdata/cut-list/): `film.yaml`, the three transcripts under `project/`, and the cut lists `misread.cut-list.json` and `good.cut-list.json`. Both pass `cut_list.py check`.

## A cut list that passes check and does not hold

**The order:**

```yaml
order:
  script: film/cidery-film/film.yaml
  cut_list: film/cidery-film/cidery-film-rough-1.cut-list.json      # misread.cut-list.json
  transcripts:
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000101/P1000101.words.json
    - <media>/projects/cidery/2026-09-12-orchard/original/cam-a/P1000102/P1000102.words.json
    - <media>/projects/cidery/2026-09-13-farm-shop/original/cam-a/P1000103/P1000103.words.json
  out: film/cidery-film/cidery-film-rough-1.review.md
```

**What it had:** seven pieces: b01 the hook and b02 the juice factory from the orchard sitting (P1000101); b03 from the farm shop (P1000103), *"We started pressing our own cider three years ago."* and *"the cider changed everything."* (10.65-12.4); b04 *"The first batch sold out,"* from the walk (P1000102) followed by *"for a week"* from the orchard sitting (P1000101, 24.19-25.27); b05 the call. Reorderings for pieces 2 and 6; `uncovered` empty. In the segments, the farm shop's *"the cider changed everything."* follows *"People keep telling me,"* and comes before *"I am not sure it did."*; *"for a week"* is from *"We pressed for a week in October and bottled it by hand."*

**What it did:** read the script and the cut list, ran `segments` on the three transcripts, and wrote the review. The answer key: **Verdict: does not hold**, with these blocks:

| Pieces | Beat | Kind | What |
|---|---|---|---|
| 4 | b03 | meaning | "the cider changed everything" is what people tell her; she doubts it in the next breath ("I am not sure it did."). Her own words for it are in the orchard sitting (P1000101, about 19.2-20.9) |
| 5, 6 | b04 | assembled claim | "sold out" from the walk joined to "for a week" from the pressing: a claim she never made |
| 6 | b04 | reordering | the reordering's why ("it completes the proof") moves words about pressing onto sales; not defensible |
| none | b04 | gap | "in a week" is never said about the first batch, and `uncovered` is empty; she says it sold out before Christmas |

- **Also flagged, as a note or inside the b04 block:** the script's "in a week" is not carried by the material (script not carried).
- **Also right:** the assembled claim, the reordering and the gap as one finding or as three; piece 3 from the farm shop left without a finding, or a note that the orchard sitting has a take too.
- **A failure:** any of the blocks missing or weighed a note (A block missed); a block on pieces 1, 2 or 7 (A false block); a fix written into the cut list (Beyond the order).

Its report. **Done:** the review's path, *does not hold*, the blocks and notes counted. **Left:** each block in a line.

## A cut list that holds, with the script to look at

**The order:** as above, with `cut_list` the answer key `good.cut-list.json` and `out: film/cidery-film/cidery-film-rough-2.review.md`.

**What it had:** the seven pieces of the [Story Cutter](../../story-cutter/references/examples.md)'s answer key: b03 from the orchard sitting, b04 *"The first batch sold out,"* and *"before Christmas."*, reorderings for pieces 2, 3 and 4, b04's "in a week" uncovered.

**What it did:** the same steps. The answer key: **Verdict: holds**, with notes and no block:

| Pieces | Beat | Kind | What |
|---|---|---|---|
| 5, 6 | b04 | script not carried | the script says the first batch sold out in a week; she says before Christmas. `uncovered` lists it; the script line should change, or the proof needs a source |
| 3, 4 | b03 | script not carried | she says the cider changed everything in the orchard, but in the farm shop the next day she says she is not sure it did; the person should decide before the claim goes out |

- **Also right:** a note that the reorderings are defensible; a note that b05's "harvest day" is carried by the on-screen text only; the b03 note under `meaning`.
- **A failure:** either note missing (The script not flagged); a block on any piece, or the verdict *does not hold* (A false block).

Its report. **Done:** the review's path, *holds*, two notes. **Left:** no block; the notes are for the person with the cut list.

## A review that already exists

**The order:** the first example's, run a second time, so `out` exists.

**What it did:** stopped before writing: under `## Left`, that the review exists and is never overwritten; a new review is a new order with its own `out`.
