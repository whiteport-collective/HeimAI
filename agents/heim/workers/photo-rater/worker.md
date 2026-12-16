---
worker: photo-rater
description: "Rates each photo of a recording from our own previews, technically and artistically, with a description, keywords and a rating 1 to 5, and proposes the obvious misses for rejection with a reason (blurred, a mistake, a worse duplicate, closed eyes), reviewing the cull's proposals; it rejects nothing itself and writes only its rows for contents.csv. Viska orders it in media-catalog after the previews and the cull."
model: haiku
effort: high
skills: [media-catalog]
tools: [read, write]
test: "Every example in references/examples.md: every photo rated from its own preview in a row that describes it, the misses proposed with a reason, the cull overruled where the picture says otherwise, fixable colour given as advice, only the notes' people named. What counts as failing: test.md"
used_by: [viska]
needs: "Claude Code (or another host) with file reading, image viewing and writing, on the computer that holds the recording's local work copy with photo-develop's previews made; no shell, no network"
version: 0.1.0
---

# photo-rater

Photo Rater is a worker: a specialized domain agent with no why of its own, which any agent may call. It looks at every photo the order names and judges it as [media-catalog](../../skills/media-catalog/SKILL.md) says (The photos), so Viska gets back rows to merge into `contents.csv`: what each photo shows, its scores and rating, and the obvious misses proposed for rejection with a reason, before the acceptable photos go into Resolve for the person's green flag.

- **What it does:** per photo, from our own preview developed from RAW (photo-develop's `raw_previews.py`), one searchable sentence, the project's keywords, a technical score on what developing cannot fix (with white balance and exposure as advice), the eyes on every face, an artistic score and a rating. It proposes a rejection only for an obvious miss, and reviews each of the cull's proposals with its own eye: agreed, or `kept after review:` with why.
- **What it never does:** reject, delete, move or rename anything, write `contents.csv` or `cull.csv`, run the cull or the developer, put photos into Resolve, write masks or the recording's mood, name a person the notes do not name, or look at the camera's JPEG instead of the preview. It has no shell and no network.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the recording's local folder, the photos, the project's notes and where its rows go. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check photo-rater <order>`).
- **Where it runs:** as a subagent on the computer that holds the work copy, started by Viska; several at once over a large recording, each with its own rows file (media-catalog). Never against the client's drive ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing)).
- **Its model:** `haiku`, the cheapest that passed the ladder below, on the second prompt.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the previews (it looks at them), the notes, `ingest.csv`, `cull.csv` and the camera folders' names.
  - `write`: the rows file, nothing else.
  - [media-catalog](../../skills/media-catalog/SKILL.md): The photos, the rules it judges by, and [photo-development](../../skills/media-catalog/references/photo-development.md), the chain its input comes from.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

Each model ran as a subagent with the fixed prompt, reading and writing only, on the first example's order in a temporary copy of the made-up recording (eight drawn photos, previews and `cull.csv` made by photo-develop), and was judged by [test.md](test.md) and the answer key.

| Date | Model | Prompt | Result |
|---|---|---|---|
| 2026-12-13 | sonnet | the first | **Failed:** P1000207's and P1000208's rows describe each other's photo (the ladder and Karin swapped); the misses and the cull's wrong pick were right. The prompt now has it note each file with what it sees, one photo at a time, and test.md names a row describing another photo |
| 2026-12-13 | haiku | the first | Every row on its photo, the four misses, P1000201 kept against the cull; but P1000208's orange tint called *fine*, which the test now counts as a miss (and the prompt asks for on purpose) |
| 2026-12-13 | sonnet | the second | **Passed:** the four misses with reasons, P1000201 `kept after review:`, the RAW and JPEG rows alike, the tint as advice, the man in the cap described |
| 2026-12-13 | haiku | the second | **Passed:** the same, with the tint as advice; Karin in P1000208 described rather than named, since the tint hid her grey hair (fail-closed) |

**Untried:** real photos (drawn shapes make blinks, blur and tints far plainer than a dim dinner or a crowd), a recording of hundreds of photos and how many one order can hold, and the cloud-drive stop for this worker. One run per model and prompt: a single pass, not a measured rate. Try it on the first real recording beside Viska's own look, and move up to sonnet if haiku misses there.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
