# Sketching a page

Read it before the first sketch in a project, and when a sketch starts to look like a design. A sketch shows principles, not solutions (Mårten, 2026-12-05, translated: "A sketch must be able to scale and be demoed on a phone. We show principles, not solutions. So the fidelity we have now is pretty good. Maybe a little more sketched, if it can be done without it getting tacky").

## Where a sketch lives

In the page's file, one HTML block per state at the end, after Page checks (decision 53: the block's code at the end, like a footnote):

````md
::: {#sketch-impact-map-next .block .sketch}
```{=html}
<div class="sk-page"> … </div>
```
:::
````

The state places it with a show mark under its table, `::: {show=#sketch-impact-map-next}` and a closing `:::`. Two states that look the same and differ only in where the interaction is share one block: both show it, each with its own marker. The `.sketch` class tells the glass to give the block [the sketch kit](../../../templates/sketch/kit.css), the device's width, the language and the theme.

## What it is drawn with

Only the kit's marks, never the design system's components, colours or fonts, and no `style` of its own beyond a width or a grid:

| Mark | For |
|---|---|
| `sk-page`, `sk-app` with `sk-side` and `sk-main`, `sk-row`, `sk-stack`, `sk-cols`, `sk-swipe` (`--cols`, `sk-focus` on the column worked on: on a phone it is the only column shown, and the `on` dot marks its place), `sk-wide` | The layout: a menu beside a main area, rows, stacks, columns that fall under each other, columns swiped one at a time on a phone, a 16:9 area |
| `sk-line` (with `w20` to `w90`), `sk-lines` | Text nobody needs to read: a line each, a paragraph as a group |
| `sk-h1`, `sk-h2`, `sk-label`, `sk-tiny` | Real words where the words are the point |
| `sk-box` (`dashed`, `fill`), `sk-img`, `sk-avatar`, `sk-logo`, `sk-icon` | Surfaces, pictures, people, the mark, an icon |
| `sk-btn` (`pri`, `ghost`), `sk-input`, `sk-item` (`on`), `sk-tabs`, `sk-chip`, `sk-dots` | Actions, fields, menu items, tabs, tags, a swipe's dots |
| `sk-prompt` holding `sk-does`, then `sk-said` with the prompt in a `q` and an `sk-copy` | A prompt that starts an agent: what it does, the prompt, the copy symbol; never an `sk-btn` (open-glass 3.23 AC12) |
| `sk-new`, `sk-dim`, `needed` | What just appeared, what steps back, a fact nobody has given |
| `hide-tablet`, `hide-phone`, `only-phone` | What the page hides or shows by width |

If the kit lacks a mark the page needs, add it to the kit, not to the page, so every sketch stays in one hand.

## Words

- **Body text is grey lines** (Mårten, 2026-12-03: "Jag gillar textmarkeringar istället för riktig text"). Real words only where the words are the point: a heading, a button, a label, a message the step is about.
- **Every real word in every language the page has,** side by side: `<span lang="sv">Öppna</span><span lang="en">Open</span>`. The kit shows the one the viewer picked. The longest is the one that must fit, so look at each language in the phone view.
- The words in the sketch are the spec's words: the same text as the object's copy rows.

## Objects and markers

Every element that is an object in the page's Objects block carries its id, `data-object="start-steps-impact-map-open"`. At least every object a state's marker points at must have it; scenario-index checks the markers against the Objects block. The glass sets `data-marker="A"` on the marked element, and the kit draws the letter and a ring round it. Never draw a marker into the sketch yourself.

## Every width from one sketch

The sketch is drawn for the device's viewport, so one block answers all six views: desktop wide and turned, laptop, tablet wide and turned, phone (the table in [the skill](../SKILL.md#the-views-of-a-sketch)). Draw for the laptop first, then make the narrow views right:

- the menu beside the main area becomes a row at the top on a phone (`sk-app` does it);
- columns fall under each other (`sk-cols`);
- what the real page hides at a width is hidden in the sketch (`hide-phone`), and what only a phone has is `only-phone` (a swipe with dots instead of columns);
- the parts that scroll in the real page scroll in the sketch (the main area, a row of cards), and nothing is shrunk to fit.

## The level

The fidelity of scenario 01's sketches, a touch more drawn by hand: outlines rather than fills, lines of uneven length with round ends, no shadows. Never tacky: no handwriting fonts, no wobbling filters, no paper texture, no colour. The kit carries this; a sketch that stays inside the kit stays at the level.

## Before it is shown

Draw every state with `tools/sketch-preview` and look at each one in the six views, in every language and in both themes:

- nothing overflows or is cut off, and the longest language fits;
- each marker lands on its object;
- the phone view reads as a phone page, not a shrunk desktop;
- every state the steps call has its sketch, and every sketch block is shown by a state.

Then walk it as the scenario, before the person does.
