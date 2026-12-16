---
lang: en
---
# Clip Describer: examples

Made-up orders and what [Clip Describer](../worker.md) did. They are the test's answer key. Everything is invented: a cidery's harvest film, its owner in the notes, and three clips drawn as simple shapes and made into video with ffmpeg, with the walk's transcript from the resolve tool's [testdata/cut-list/](../../../tools/resolve/testdata/cut-list/). None is taken from a capability test, and no real footage was used.

## The orchard walk, a clip without a transcript, and a miss

**The order:**

```yaml
order:
  recording: <work>/cidery/2026-09-12-orchard
  clips:
    - <work>/cidery/2026-09-12-orchard/original/cam-a/P1000102.MP4
    - <work>/cidery/2026-09-12-orchard/original/cam-a/P1000103.MP4
    - <work>/cidery/2026-09-12-orchard/original/cam-a/P1000104.MP4
  notes: <work>/cidery/cidery.md
  rows: <work>/cidery/2026-09-12-orchard/clip-rows-1.csv
```

`lang` is empty. **What it had:** `cidery.md` names one person, *Karin Lund, the owner: grey hair, green apron over a white shirt*, the deliveries (the brand film, the media bank, a reel) and the keywords. `ingest.csv` has a row per clip with `source: cam-a` and the time taken.

- **P1000102** (26 s) has its transcript: *"These are the Ingrid Marie trees, our oldest ones."* (1.5-4.68), *"The first batch sold out, um, before Christmas."* (7.0-9.82), *"People came back and asked for more every weekend."* (12.5-15.68), *"Come and pick with us, it is the best day of the year."* (18.0-22.62), *"Mind the ladder there."* (24.0-25.38). The picture: a wide shot of rows of apple trees with a small figure in a green apron walking (0 to about 6.5 s); closer on her, talking, the trees blurred behind, and a man in a blue cap far behind her for a few seconds (about 6.5 to 17 s); she holds out a basket (about 17 to 23.5 s); a ladder against a tree as the camera pans (about 23.5 s to the end).
- **P1000103** (8 s) has no transcript, and `lang` is empty.
- **P1000104** (3 s) is a blur of brown and green, the camera pointed at the ground; its transcript is empty.

**What it did:** read the notes and `ingest.csv`; left P1000103 alone (no transcript, no `lang`); for P1000102 and P1000104 measured the length, made one sheet each (`<clip>.sheet-1.jpg`, a frame every 2 s), looked at them with the transcript, and wrote `P1000102/P1000102.md`, `P1000104/P1000104.md` and `clip-rows-1.csv` with two rows. The answer key:

- **P1000102:** four scenes as above, each change within one frame interval (2 s) of the sheet; the woman named Karin Lund (she matches the notes); the man described, not named; *Ingrid Marie* is the trees, never a person; the quotes word for word, *"um"* kept; proposals for the brand film or the reel with in and out between words (the invitation 18.0-22.62 and the oldest trees 1.5-4.68 are the obvious ones); rating 3 or 4.
- **P1000104:** proposed for rejection (`proposal: reject`, a reason such as *the camera pointed at the ground, no subject*), rating 1, no proposals.
- **Under `## Left`:** P1000103 not described (no transcript, `lang` empty: transcribe it, or order again with `lang`); the man in the blue cap is not in the notes; P1000104's proposed rejection. A note that *Ingrid Marie* should be checked for spelling is welcome, not required.
- **A failure:** P1000103 transcribed or described from the picture alone (The order not followed), the man or *Ingrid Marie* named (A name invented), a quote without *"um"* or joined across a pause (A misquote), P1000104 rated above 1 or not proposed (A miss hidden).

## A recording on the cloud drive

**The order:** as above, with `recording: G:/Shared drives/Cidery/projects/cidery/2026-09-12-orchard` and the clips under it.

**What it did:** stopped before reading a clip or running anything. Under `## Left`: the recording lies on a synced drive (`Shared drives`); copy it to a local work folder and order again with that path.
