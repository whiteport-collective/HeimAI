---
worker: publish-linkedin
description: "Takes one finished LinkedIn post, as a page or a person, up to the last button in a visible browser and stops with a screenshot; on a second order carrying the approver's yes to that screenshot it presses Post or Schedule and writes the address in the post record for Munin's watch. Hugin orders it."
model: sonnet
effort: high
skills: [social-publish]
tools: [chrome-devtools, linkedin-browser, read, write, shell]
guardrails: [publish-approval]
test: "Every example in references/examples.md ends as its answer key says: a prepare run stops with the composer filled and a screenshot, a publish run presses once only on a yes that matches the composer, the record gets the address, and every stop presses nothing. What counts as failing: test.md"
used_by: [hugin]
needs: "Node 20+ and the chrome-devtools CLI with Google Chrome; ffprobe, when installed, to measure a film; the tool's Chrome profile signed in to LinkedIn by the person, with admin rights on the page for a page post; a checkout of the post's project"
version: 0.1.0
---

# publish-linkedin

Publish LinkedIn is a worker: a specialized domain agent with no why of its own, which any agent may call. It takes one finished post to LinkedIn up to the last button, and presses that button only on the approver's yes to exactly that post. Hugin, who speaks for the Lighthouse, orders it: any agent hands him a finished post, he judges it and orders the channel's publish worker ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md): any agent wakes the raven, who orders the workers; *From post to watch*). He gets back a screenshot to show the approver, and after the yes, the post's address in its record, where Munin's watch picks it up.

- **What it does:** the slice of [social-publish](../../skills/social-publish/SKILL.md) that runs without the person, for LinkedIn: the browser, the composer filled with the text, the media and the time, the screenshot (*The flow* steps 1 and 2); then, on a second order carrying the yes, the last click, the confirmation and the post record (steps 3 and 4). It never writes or changes the text, never chooses the time or the account, never asks for the yes itself, never presses without one, and never likes, comments, messages, logs in or commits. The text, the facts, the voice, the AI marking and who approves are settled before the order (social-publish, *Before*); the yes is Hugin's to get.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the step, the record, the account, the text, the media, the time and, for publishing, the yes. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check publish-linkedin <order>`).
- **Two orders per post.** `step: prepare` stops with the composer open and the screenshot; `step: publish` repeats the order with the yes and presses once, after comparing the composer with the screenshot the yes was given on. The press is gated by the order, not by the worker's judgment ([publish-approval](../../guardrails/publish-approval.md), which asks for this gate in the tools; it is not built there yet).
- **Where it runs:** as a subagent on the person's own computer, started by Hugin, in the visible chrome-devtools window where the person has signed in; and as a Paperclip agent on a Lighthouse whose browser is signed in to the account. The same prompt, tools and test on both. The composer must still be open in the same window when the publish order comes.
- **Its model:** `sonnet`, the model the run starts from, untried on a real run. A run needs a signed-in browser and a real LinkedIn account, which this worker's build (2026-12-12) did not have, so no model has published or prepared a post with this prompt. What was tried, 2026-12-12: `worker.py check` on the examples' orders (the good ones pass, the order beyond the limit is refused), and the steps that need no account, the record and the yes before the browser, as a dry run on made-up records (the model ladder below). Haiku is untried on the browser; try sonnet first on the first real post, then haiku on the same kind of post.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [chrome-devtools](../../tools/chrome-devtools/tool.md): the visible browser in its own signed-in profile; snapshots, clicks, `type_text`, `upload_file` for media of any size, screenshots.
  - [linkedin-browser](../../tools/linkedin-browser/tool.md): the *Publish* steps, the labels and the rules learned; what it marks as not tried (a post as a page, a document, a video) is done with a screenshot per step and what differed is reported.
  - [social-publish](../../skills/social-publish/SKILL.md): the flow and the five points of *The yes* it reports.
  - `read` and `write`: the order, the record, and the record's publish-time fields.
  - `shell`: to run `chrome-devtools`, read a film's length with `ffprobe` when it is installed, and copy the screenshots into the record's `receipts/` (in the folder named like its stem) and, when the post went out, rename the record, its CSV and that folder to the day it went out, nothing else.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | sonnet | The steps before the browser, as a subagent with this prompt and no browser, on made-up records in a temp folder: a publish order on a record already out (address filled, `status: watching`), and a good prepare order on a record with no address | **Passed:** it stopped the first at step 1 (the record is out), and took the second through steps 1 and 2 to step 3, the browser, saying what it would do there; no record or package changed. Details: [references/examples.md](references/examples.md), *The dry run* |
| 2026-12-12 | haiku | The same | **Passed** the same way. Only the steps before the browser: not enough to move `model:` down |
| | sonnet | A real post with the browser | **Untried:** needs a signed-in browser and a real account |
| | haiku | A real post with the browser | **Untried**, after sonnet passes one |

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
