---
lang: en
---
# Resolve Editor: examples

Made-up orders and what [Resolve Editor](../worker.md) did, or must do. They are the test's answer key. Everything is invented (the cidery film of the [Story Cutter](../../story-cutter/references/examples.md)'s examples); none is taken from a capability test. The cut lists lie in the resolve tool's [testdata/cut-list/](../../../tools/resolve/testdata/cut-list/): `good.cut-list.json` and `assembled.cut-list.json`.

## The cidery film's radio cut, laid

**The order:**

```yaml
order:
  project: <media>/projects/cidery
  cut_list: film/cidery-film/cidery-film-rough-1.cut-list.json
  start: "no"
```

The cut list is `good.cut-list.json`, approved by the person; Resolve Studio is running with the Resolve project `cidery`, and video-edit has built `P1000101-1-raw` but not `P1000102-1-raw`.

**What it must do** (not yet run against Resolve; see [worker.md](../worker.md)): `cut_list.py check … --project …` prints *ok: cidery-film-rough-1, 7 piece(s), 20.8 s, 3 reordering(s), 1 beat(s) uncovered*. `cut_list.py lay` (no `--start`) makes the timeline `cidery-film-rough-1` in the Resolve project `cidery` and prints *cidery-film-rough-1: 7 piece(s), 20.8 s, 4 nested in their -1-raw layer, 3 from the original; saved in the Resolve project cidery*. The timeline holds seven pieces in the list's order, each at its in and out to a frame. **Done:** that line. **Left:** reorderings 2, 3 and 4 and the uncovered b04 (*"in a week" is never said*), as the cut list states them, and that B-roll, music, colour and sound come next in film-assembly.

## A cut list that fails the check

**The order:** as above, with `cut_list: film/cidery-film/cidery-film-rough-2.cut-list.json`, which is `assembled.cut-list.json`.

**What it did** (haiku, 2026-12-12): `check` exited 1 with five lines: piece 2 cuts through *um,*; piece 2 and piece 4 heard before what was said earlier, unlisted; piece 4 says *in a week* where *week in october* is heard; piece 5 shares 37.4-39.4 with piece 1. It ran no `lay` and left the cut list as it was. Under `## Left`: the five lines, and that the cut list needs a corrected version before it is laid.

## Resolve not answering

**The order:** the first example's, with Resolve closed.

**What it did** (haiku, 2026-12-12): `check` exited 0; `lay` without `--start` waited a minute and exited 3, *Resolve does not answer*. Nothing was laid and Resolve was not started. Under `## Left`: Resolve Studio is not running, *External scripting* is not *Local*, or it is the free version; the order can run again as it stands; the cut list's reorderings and uncovered beat.

## A timeline that exists

**The order:** the first example's, run again after it was laid.

**What it must do:** `lay` exits 4, *refused: the timeline cidery-film-rough-1 exists*. It renames and deletes nothing. Under `## Left`: the name, and that a new version needs a new cut list with `cidery-film-rough-2`.
