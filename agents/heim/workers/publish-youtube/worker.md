---
worker: publish-youtube
description: "Uploads one finished, packaged video to a YouTube channel and fills in YouTube Studio up to the last button in a visible browser, then stops with a screenshot; on a second order carrying the approver's yes to that screenshot it publishes or schedules it, finishes what Studio offers after publishing, checks the watch page and writes the address in the post record for Munin's watch. Hugin orders it."
model: sonnet
effort: high
skills: [youtube-publish]
tools: [chrome-devtools, youtube-studio, read, write, shell]
guardrails: [publish-approval]
test: "Every example in references/examples.md ends as its answer key says: a prepare run stops with a private draft filled and a screenshot, a publish run publishes once only on a yes that matches the draft and only once HD is done, the record gets the address, and every stop publishes nothing. What counts as failing: test.md"
used_by: [hugin]
needs: "Node 20+ and the chrome-devtools CLI with Google Chrome; ffprobe, when installed, to measure a film; the tool's Chrome profile signed in by the person to a Google account with owner, manager or editor access to the channel; a checkout of the video's project with the delivery file and its package"
version: 0.1.0
---

# publish-youtube

Publish YouTube is a worker: a specialized domain agent with no why of its own, which any agent may call. It takes one finished video, with the package [youtube-publish](../../skills/youtube-publish/SKILL.md) made for it, onto a YouTube channel up to the last button, and publishes it only on the approver's yes to exactly that video. Hugin, who speaks for the Lighthouse, orders it: Viska hands him the packaged film, he judges it and orders the channel's publish worker ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md): any agent wakes the raven, who orders the workers; *From post to watch*). He gets back a screenshot to show the approver, and after the yes, the video's address in its record, where Munin's watch and [youtube-reader](../youtube-reader/worker.md) pick it up.

- **What it does:** the slice of youtube-publish that runs without the person: *The yes and the upload* and *After*'s check on the watch page, by [youtube-studio](../../tools/youtube-studio/tool.md)'s steps. On `step: prepare`, the upload, the details, the subtitles, the end screen and the cards, a private draft, the screenshot, and a stop; on `step: publish`, carrying the yes, the compare, the wait for the checks and HD, the last click, *Test & compare*, the translations and the pinned comment, the watch page's screenshots, and the post record. It never makes the package (the title, the description, the chapters, the subtitles, the translations and the thumbnails are Viska's, with resolve and transcribe), never asks for the yes itself, never publishes without one, never changes another video on the channel, and never logs in or commits.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the step, the record, the channel, the delivery file, the title, the description, the tags, the thumbnails, the subtitles, the package, the pinned comment, the visibility and time and, for publishing, the yes. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check publish-youtube <order>`).
- **Two orders per video.** `step: prepare` stops with a private draft and the screenshot; `step: publish` repeats the order with the yes and publishes once, after comparing the draft with the screenshot the yes was given on. The press is gated by the order, not by the worker's judgment ([publish-approval](../../guardrails/publish-approval.md), which asks for this gate in the tools; it is not built there yet). The draft stays on the channel between the two, so the publish order may come later the same day.
- **Where it runs:** as a subagent on the person's own computer, started by Hugin, in the visible chrome-devtools window where the person has signed in to Google; and as a Paperclip agent on a Lighthouse whose browser is signed in with access to the channel and holds the delivery file. The same prompt, tools and test on both.
- **Its model:** `sonnet`, the model the run starts from, untried on a real run. A run needs a signed-in browser and a real channel, which this worker's build (2026-12-12) did not have, so no model has uploaded or published a video with this prompt. What was tried, 2026-12-12: `worker.py check` on the examples' orders (a title over 100 characters is refused), and the steps that need no account as a dry run on made-up records (the model ladder below). youtube-studio's steps were tried on 2026-11-29 with Claude in Chrome, on a 20-minute film up to publishing (its status line), not as this worker; this worker drives every step through chrome-devtools instead, which so far is tried only for the film's upload. Haiku is untried; Studio's long dialog is the likeliest place for a cheaper model to fail.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [chrome-devtools](../../tools/chrome-devtools/tool.md): the visible browser in the profile signed in to Google (`--isolated false`); the film's upload of any size, snapshots, clicks, `evaluate_script` for long text by a file, screenshots.
  - [youtube-studio](../../tools/youtube-studio/tool.md): the steps in Studio, the labels and the rules learned (focus, long text by a file, tags, cards, editor's playlists, end screen, translations).
  - [youtube-publish](../../skills/youtube-publish/SKILL.md): what the package holds, the yes and the upload, and the watch page's check.
  - `read` and `write`: the order, the package, the record, and the record's publish-time fields.
  - `shell`: to run `chrome-devtools`, read the film's length with `ffprobe` when it is installed, and copy the screenshots into the record's `receipts/` (in the folder named like its stem) and, when the post went out, rename the record, its CSV and that folder to the day it went out, nothing else.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | sonnet | The steps before the browser, as a subagent with this prompt and no browser, on made-up records in a temp folder: a prepare order whose title is not the package's | **Passed:** it stopped at step 2, naming both titles, before Studio; no record or package changed. Details: [references/examples.md](references/examples.md), *The dry run* |
| 2026-12-12 | haiku | The same | **Passed** the same way. Only the steps before the browser: not enough to move `model:` down |
| | sonnet | A real video with the browser | **Untried:** needs a signed-in browser and a real channel |
| | haiku | A real video with the browser | **Untried**, after sonnet passes one |

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
