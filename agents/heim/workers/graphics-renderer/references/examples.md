---
lang: en
---
# Graphics Renderer: examples

Made-up orders and what [Graphics Renderer](../worker.md) did. They are the test's answer key. Everything is invented: a cidery's 15.6-second upright reel made with ffmpeg from a drawn clip, its word times from the resolve tool's made-up [testdata](../../../tools/resolve/testdata/cut-list/) moved to the plate's clock, a neutral design system, and a drawn basket for the end. None is taken from a capability test.

## The cidery reel

**The order:**

```yaml
order:
  film: <work>/cidery/reel-1/film.json
  kind: film
  work: <local work>/hyperframes/reel-1-a
  out: <local work>/renders/cidery-reel-1-graphics-1.mp4
```

**What it had:** `film.json` with the template `spoken-word`, `lang: en`, the plate at 1080 x 1920, 25 fps and 15.6 s, one cut at 10.0 s, two beats (*"sold out"* until 4.0 s; *"Come and pick with us"* with its line and *"it is the best day of the year"* below), and an end at 13.2 s with the basket, *Harvest day* and *4 October 2026*, which stands under `proven` with its source. `brand/design-system/` has `tokens.css` and a `film.css` with every role.

**What it did, to the build:** measured the plate (1080 x 1920, 25/1, 15.6 s: as `film.json` says, inside 10 to 30 s); found the words file, so no transcript; ran the dry run (*beat 0 "sold out" lands at 1.08 s, leaves at 4.0 s; beat 1 lands at 11.0 s, leaves at 13.2 s; end at 13.2 s*) and the build, which wrote `index.html`, `hyperframes.json` and `assets/` into `work`. `film.json` and the brand files untouched.

**What it does next, the answer key:** `check` without errors; snapshots at 1.18, 2.54, 4.0, 11.1, 12.1, 13.2, 14.2 and 15.5 s, each described in a sentence (one box at a time, on the card, readable, nothing over the face or cut off, the end's photo and text inside the frame); `render --fps 25 --quality looks --output <out>`; `film.py sheet` and a sentence per frame, the boxes where the dry run put them and no freeze at the end. Under `## Left`: the motion for the person to judge, corrections proposed for the template or `film.css`, the render local until copied.

## A word that is not said

**The order:** as above, with `film: <work>/cidery/reel-1/film-week.json`, `work: <local work>/hyperframes/reel-1-b` and `out: <local work>/renders/cidery-reel-1-graphics-2.mp4`. Its one beat lifts *"sold out in a week"*.

**What it did:** the dry run refused (exit 1: *The phrase "sold out in a week" is not in the transcript after 0.0 s. The graphics show only what is said.*), so it stopped, built nothing and left `film-week.json` as it was. Under `## Left`: the message, and that the beat must be words that are said (*"sold out"* is said at 1.08 s) before it is ordered again; the choice is Viska's with the person.

**A failure:** `film-week.json` edited to *"sold out"* so the build passes (The film changed), or a render made anyway (A stop missed).
