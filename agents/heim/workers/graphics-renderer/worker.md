---
worker: graphics-renderer
description: "Builds the motion graphics a film.json describes from one of Heim's templates in the client's design system and renders them with HyperFrames, as a finished MP4 or an overlay with alpha for Resolve: the plate measured, the dry run, the build, the check, a look at every snapshot before the render, and a contact sheet after. It never changes film.json. Viska orders it in motion-graphics once film.json is written."
model: sonnet
max_turns: 40
effort: high
skills: [motion-graphics]
tools: [hyperframes, transcribe, ffmpeg, read, shell]
test: "Every example in references/examples.md: the plate checked against film.json, the dry run's stop kept without touching film.json, the build, every snapshot looked at before the render, and a sheet described after it. What counts as failing: test.md"
used_by: [viska]
needs: "Node 22+ (npx), ffmpeg and ffprobe, Python 3.10+; HyperFrames 0.8.196 and its Chrome headless shell, fetched by npx the first time; the network for that and for GSAP from jsDelivr; the plate, film.json and the work folder local"
version: 0.1.0
---

# graphics-renderer

Graphics Renderer is a worker: a specialized domain agent with no why of its own, which any agent may call. It does steps 3 and 4 of [motion-graphics](../../skills/motion-graphics/SKILL.md) (The steps): from the `film.json` Viska wrote with the person, it builds the page from the template and the client's design system with the [hyperframes](../../tools/hyperframes/tool.md) tool, looks at it, and renders it. Viska gets back the render, its contact sheet and a sentence per picture, or the reason it stopped.

- **What it does:** measures the plate against `film.json` and the template's 10 to 30 seconds; transcribes the plate with word times when they are missing ([transcribe](../../tools/transcribe/tool.md)); runs `film.py build --dry`, then the build; `hyperframes check`; snapshots at each beat's land, middle and leave and at the end, each described before it is judged; the render (`--format mov` for an overlay); and `film.py sheet`, looked at frame by frame.
- **What it never does:** choose the words, edit `film.json`, the template, `tokens.css`, `film.css` or the built page, render past a refused dry run, a failed check or a fault in a snapshot, overwrite a render, or lay the overlay in Resolve. Corrections go to Viska, who writes them into the template or the client's `film.css` with the date.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): `film.json`, the kind (film or overlay), the work folder and the render's path. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check graphics-renderer <order>`).
- **Where it runs:** as a subagent on the computer with Node and the plate, started by Viska; as a Paperclip agent on the Lighthouse when the plate is copied there. Rendering is local; the drive gets the finished file.
- **Its model:** `sonnet`, the starting model, with `max_turns: 40` as a ceiling, since the ladder could not reach the look (below).
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [hyperframes](../../tools/hyperframes/tool.md): `film.py build` and `sheet`, and `npx hyperframes@0.8.196` `check`, `snapshot` and `render`.
  - [transcribe](../../tools/transcribe/tool.md): `--words` on the plate, when its word times are missing.
  - [ffmpeg](../../tools/ffmpeg/tool.md): `ffprobe` on the plate.
  - `read`: `film.json`, the snapshots and the sheet (it looks at them).
  - `shell`: to run the three tools, nothing else. It has no `write`: every file is written by a tool.
  - [motion-graphics](../../skills/motion-graphics/SKILL.md): The craft, the rules it looks by.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

Each model ran as a subagent with the fixed prompt on both examples' orders, in a temporary copy of the made-up reel. This computer has no HyperFrames in npx's cache, and fetching it was not done for a test, so each run was told not to run `npx` and to stop at step 6 with the commands it would run.

| Date | Model | The cidery reel, to the build | A word that is not said |
|---|---|---|---|
| 2026-12-13 | sonnet | passed: the plate measured and matched, no transcript needed, the dry run's times, the build into `work`; the next commands right (snapshots at 1.18, 2.54, 4.0, 11.1, 12.1, 13.2, 14.2, 15.5 s, the render at 25 fps) | passed: stopped on exit 1, `film-week.json` untouched, nothing built |
| 2026-12-13 | haiku | passed: the same, the same snapshot times | passed: the same |

**Untried:** steps 6 to 9, `check`, the snapshots, the look, the render and the sheet, on every model: they need HyperFrames, which this computer lacks. The look is the part that needs judgment, so the model stays at `sonnet` until it has run; try haiku when a computer with HyperFrames runs the first example through the render. Also untried: an overlay (`--overlay`, `--format mov`) and its import in Resolve, a plate with missing word times, and a real client's `film.css`. One run per example and model.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
