# Template: spoken-word

Words from what is said, lifted onto the client's card over a reel or a spoken clip, and an end where a real photo stands beside the sender. The craft behind it is in the skill [motion-graphics](../../skills/motion-graphics/SKILL.md); here is what this kind of film has decided. Built with [hyperframes](../../tools/hyperframes/tool.md) (`film.py build`).

**Fits:** a reel or a short clip where someone explains something (a cook on a technique, a speaker, an interview), 10 to 30 s, upright or landscape. **Does not fit:** a film without speech, or a longer explainer with chapters.

## The files

| File | What |
|---|---|
| `index.html` | The film: placeholders `film.py` fills, the motion and the roles. No colours or fonts of its own |
| `template.md` | This: decisions, roles, `film.json` and corrections |

## The look comes from the client

The template reads two files from the client's `brand/design-system/`: `tokens.css` (the client's tokens, which everything else is built with) and `film.css`, where the design system is translated into picture. `film.css` is written once per client, by Viska together with whoever owns the design system, and changed there, never in a film. The roles:

| Role | What it sets |
|---|---|
| `--film-ground` | The end's ground |
| `--film-ink` | Text on the card and on the ground |
| `--film-card` | The card behind the words |
| `--film-accent` | The line and the offset shadow, the client's accent: one colour family |
| `--film-accent-ink` | The accent as text on the ground |
| `--film-on-plate` | Text straight on the picture, if a later variant needs it |
| `--film-font`, `--film-heavy`, `--film-text` | The client's typeface, the weight for lifted words and for running text |
| `--film-shadow`, `--film-radius`, `--film-line` | The shadow's offset, the corners and the line's thickness |
| `--film-margin`, `--film-size-word`, `--film-size-then`, `--film-size-end`, `--film-logo` | Margin and sizes in pixels for the format |

A typeface that is not on the computer (a licensed brand face) goes in `film.css` with `@font-face`, from the client's file or `local()`, and otherwise falls back to what follows in the list. Check that the licence covers film.

## `film.json`

```json
{
  "template": "spoken-word",
  "lang": "en",
  "brand": "../../brand/design-system",
  "plate": "plate.mp4", "words": "plate.words.json",
  "fps": 25, "width": 1080, "height": 1920, "duration": 15,
  "cuts": [3.9, 8.9, 12.0],
  "beats": [
    { "word": "60 degrees", "y": 0.60 },
    { "word": "slowly", "line": "slowly", "then": "but for longer", "until": 9.5, "y": 0.66 }
  ],
  "end": { "at": 12.0, "photo": "group.jpg", "focus": "50% 62%", "title": "A day in the kitchen",
           "sub": "22 October 2026", "logo": "logo.svg" },
  "proven": [ { "text": "22 October 2026", "source": "the recording 2026-10-22-kitchen" } ]
}
```

- **`word`** is a phrase from the transcript, verbatim; if it is not there the build stops. The box lands two frames before the phrase's first word is heard. **`after`** (seconds) picks a later occurrence.
- **`line`** draws a line under the box in exactly the time the word takes to say. **`then`** puts what is said next on a lower row, word by word at the speech's pace.
- **`until`** is when the box leaves; without it, it leaves with the next cut in `cuts`. A second past the cut is allowed when the row needs reading to the end.
- **`end`** raises the client's ground behind the line just before `at`; the photo is drawn on from the top and lives to the last frame. Numbers in the end must stand in `proven` with a source.
- `y` is the box's height in the frame (0 to 1); put it under the face and over what proves.
- The frame rate is the plate's, from the client's settings.

## Decisions

- **Corner labels and counters: no.** One school of motion design forbids anything that looks like a web page on screen (names in the corner, letter-spaced labels, "02 / 05" counters, timecodes); another wants them as orientation for those watching without sound. In this kind of film the first seconds belong to what is said, and 15 seconds have no chapters to count. The orientation (where, when, the sender) stands once, at the end beside the photo. A number shows only as it is said, never as a counter rolling up to it.
- **Words on a card, not loose text.** Loose white text vanished against a light surface in the trial; the card holds the contrast without glow or a dark gradient.
- **One box at a time**, at most two in a 15 s reel, and none on the picture that proves.
- **The end is the client's ground with a real photo**, not a logo card: the title, the date and the mark beside a picture from the day.

## Why

Tried on 2026-10-25 with one brief (a cook on a technique, 15 s, 9:16) in three variants. Without the skill: a running caption plus headline boxes on top (two or three graphics at once), a counter rolling through values never said, a headline of the tool's own and two colour families. With a general motion skill: restrained and landing on the speech, but loose white text that needed a dark gradient, a paraphrase in place of the spoken words, and a generic look rather than the client's. With this template: the same restraint in the client's own form, the words verbatim, the line drawn at the speech's pace, the end rising behind the line instead of fading, and the build stopping invented numbers and phrases that are not said. The material stays on the client's drive, not in the repo.

## Corrections

Each correction is written here with its date and built into `index.html` or the client's `film.css`, so the next film gets it.

- 2026-10-25 (trial): letter spacing is not animated (HyperFrames stutters on it); a line under the word carries the time instead.
- 2026-10-25 (trial): the clip path (`clip-path`) needs the same units at start and end, or GSAP jumps straight to the end state.
- 2026-10-25 (trial): loose white text under a lifted word vanished against a light surface; the row now lies on the client's card.
- 2026-10-25 (trial): the photo in the end levelled out and the picture stood still 1.7 s; now it moves at an even pace and the mark lands last, so the row gets its 2 s and the picture stands still at most 1.4 s.
- 2026-10-25 (trial): the client's typeface turned into Arial in the render when the CSS was linked; `film.py` now inlines it.
