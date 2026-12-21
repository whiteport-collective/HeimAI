---
name: image-generation
source: heim
owner: all
description: "Makes images with an AI image model (Nano Banana through the Gemini API) the way every Heim does: a prompt that holds the whole picture from the start, a few numbered variants, the cost said before it is spent, the result judged before it is shown, and the variants put in the glass's lightbox as candidates the person chooses among. Use when an agent is to generate a picture, an illustration, a cut-out part for an animation or a mood image, or when someone says \"generate a picture\" (\"generera en bild\"), \"make variants\" (\"gör varianter\") or \"Nano Banana\"."
used_by: [viska, freya, saga]
version: 0.2.0
tools: [heim/nano-banana, heim/halftone-print, heim/lightbox, heim/image-to-glass]
guardrails: [heim/ask-before-cost-and-consent, heim/ai-marking]
---

# Image generation

How an agent makes a picture with an image model, from the order to the candidates in the glass. The model is called through the [nano-banana](../../tools/nano-banana/tool.md) tool; a client's own style and parts are a skill of that Heim on top of this one (Coastwind's `cw-assets`), and a run that repeats is a worker.

**Done means:** the variants lie in the glass's lightbox as candidates in their piece's folder, each by its ID, the new ones marked in yellow; their originals are on the Heim's drive; what it cost is said; and the person chooses, never the agent.

## Before the first picture

- **What it is for and where it shows.** A picture serves a production: its card in the action's Media or a gallery in the Media Archive says what it is. No card, no picture: write the card first.
- **The style is written once, in the card or the client's skill,** and copied into every prompt unchanged. A correction goes into that line, and the run starts again from it; never correct a run that is going (Mårten, 2026-12-17, translated: "The worker is now generating a lot of ugly stuff").
- **References before generating.** When the style is not settled, a moodboard of found pictures settles it first (Mårten, 2026-12-03).
- **The cost is said before it is spent.** `--dry` prints what a run costs; the tool refuses more than `--max-usd` (1.00 USD unless the order says more). Over that, ask with the sum and what it buys.

## The prompt

- **Sentences, not a list of keywords** (Google's own guides, read 2026-12-19: "Describe the scene, don't just list keywords"): the subject, what it does, where it is seen from, the composition, then the style, as a short description.
- **The whole picture in one prompt from the start:** the subject (what, its state, the view), then the style line, then the frame (aspect, the whole subject visible, centred, no shadow). The model keeps nothing between calls.
- **Name the medium, never the camera.** Lens, film stock, "realistic", "natural", "detailed" and "photo" pull toward a photograph; a named printed medium ("an editorial risograph screenprint", "a flat printed illustration in a few inks") pulls away. Inks as hex codes, not "red".
- **Say what to make, not what to avoid;** keep "no" for what must never appear (text, a logo, a watermark, a shadow).
- **A part for an animation is cut out:** on Nano Banana 3 ask for a transparent background (`--transparent`, a PNG with alpha) instead of a chroma-green one, so nothing has to be keyed later. Ask for one object per picture: two states of one part are two pictures.
- **Reference images** carry a style or a shape (up to 14): number them and give each its role ("image 1 is the style only: its printing and paper, not its subject, colours or background"), say which picture the result is, and pin the aspect to it. Text in a reference leaks into the result.

## A printed or collage look: the model makes the shape, a tool makes the print

When the look is print (halftone, a magazine cut-out, a paper collage, risograph), do not ask the model for the print. Asked for "halftone dots", Nano Banana makes a photograph with a dotted surface, a different one each time, and everything looks like Nano Banana's own house style (Mårten, 2026-12-19: Branden's first round "far too realistic", then "everything looks like Nano Banana standard and you do not give it effective instructions"). Research the same day found no tested prompt that gives a true, even screen; the one user who got close fed crops of real print as references ([Chase Jarvis](https://chasejarvis.com/blog/how-to-create-ink-bleed-halftone-effects-with-nano-banana-pro-the-right-way/), and Google's [prompting guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana) shows a print look only as a restyle).

1. **The model draws the shape, flat:** a clean illustration of the subject in a few flat colours with clear shapes and no fine photographic texture, cut out on a transparent background with no border of its own, and the production's chosen picture as numbered style reference for the forms and the simplification.
2. **[halftone-print](../../tools/halftone-print/tool.md) prints it:** the screen, the inks, the misregistration, the paper and the torn white edge, the same settings for every part of a production, written once in the production's style (its client skill or card).
3. **Judge the printed one,** never the model's flat one: that is what the person sees.

A part that must read as a photograph torn from a page (a person, a real place) is a real photograph through the same tool, never a generated one.
- **Never trust text the model draws,** nor a logo: put real words and the real logo in afterwards.
- **Proportions are not obeyed** ("70 % high"): crop and move in the picture afterwards.

## The run

1. Write the jobs: one job per part, `count` 2 to 4, the name the part's ID stem (`molnet`, `kullarna`).
2. `--dry` and say the cost; run it through `bw.ps1 run` with the Gemini key.
3. For a printed look, run halftone-print over the passing files with the production's settings; the prints are the candidates.
4. **Judge each picture yourself before anyone sees it** (decision 58 still holds for the work as a whole): look at it, and check it for what reads wrong (body parts, fluids, blood, toys; yellow and brown read as urine and faeces), a visible watermark, cut-off edges, a background that is not transparent. A failed picture is not put forward; say why in one line.
5. Put the rest into the lightbox with the [lightbox](../../tools/lightbox/tool.md) tool, `add <document> <files> --piece <heading> --mark "<note>"`: each as `#### <ID>` in its piece's folder, the original on the drive, and marked in yellow. Commit the document and `.heimai/decide.yaml`.
6. Tell the person in a few lines: how many of how many, what it cost, what was left out and why, your own pick if you have one, and where to look.

## Afterwards

- **The person chooses** (`Valt:`) **and takes away** (`Bortvalda:`) in the glass. Read both before the next round: a picture taken away says what not to make again.
- **Number every version and go back to the best** instead of patching the latest: a logo once went 44 versions and the best was number 19 (Mårten, 2026-11-04).
- **A generated picture is marked as one** where it is published ([ai-marking](../../guardrails/ai-marking.md)).
