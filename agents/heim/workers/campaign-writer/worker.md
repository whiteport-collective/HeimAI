---
worker: campaign-writer
description: "Writes a campaign's document in a Heim's marketing folder from an order: its goal, audience, period and cadence, and its actions as planned lines with a description and a message each, as an idea or a started campaign with the next number. Viska orders it in social-create when a request is several actions toward one goal."
model: haiku
effort: high
skills: []
tools: [read, write]
guardrails: [no-invented-claims]
test: "Every example in references/examples.md gives the document and the report its answer key shows: the campaign in the right folder with the right number or none, every field from the order and nothing beside it, no channels, the actions as unticked lines in order, and the stop when the marketing folder is missing. What counts as failing: test.md"
used_by: [viska]
needs: "Nothing but reading and writing: a checkout of the Heim's repo with its marketing folder"
version: 0.1.0
---

# campaign-writer

Campaign Writer is a worker: a specialized domain agent with no why of its own, which any agent may call. It writes one campaign's document in a Heim's `marketing/campaigns/`, from the order Viska fills in [social-create](../../skills/social-create/SKILL.md) when the person wants several actions toward one goal; Viska gets the document and a report of what it wrote and what the order left empty.

- **What it does:** writes `campaigns/ideas/<slug>.md` for a proposed campaign, or `campaigns/<id>-<slug>.md` with the next free number for a started one, in the form [where-things-lie](../../../../../../ravens/where-things-lie.md) section 1 gives (*The campaign's document*): front matter `kind: campaign` and the campaign's fields, its goal and audience in prose, and `## Actions` with one unticked line per action, each with `description` and `message`. It never writes an action's document, a post, a channel, or a channel on the campaign; it never invents a figure, a date or a name the order does not give.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md). The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check campaign-writer <order>`).
- **Where it runs:** as a subagent on the person's own computer, started by Viska, and as a Paperclip agent on the Lighthouse. The same prompt, tools and test on both.
- **Its model:** `haiku`; the ladder below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the order and the marketing folder's campaigns (for the next number and a taken name).
  - `write`: the campaign's document and the order's handover, nothing else.
  - [no-invented-claims](../../guardrails/no-invented-claims.md): a line says nothing the order does not hold; what is missing is named under Left.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

The work is writing the fields the ordering agent proposed into the campaign's form, as given: tool handling by rules, which the test checks whole (the place, the number, every field, nothing beside the order). By the principle in [create-worker](../../skills/create-worker/SKILL.md) section 6 the ladder goes down to `haiku` (Idun's review, 2026-12-16). The cost per run was not read from a price list: each test run, with the reading of the worker's five files, was about 80 000 tokens on either model.

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-16 | sonnet | Both examples, as a subagent with this prompt on made-up repos in a temp folder | **Passed:** `003-sulorna.md` with the next number, every field from the order, no channels or dates, the actions as unticked lines; the stop on a missing folder wrote nothing. The ambiguities it named (which empty fields Left names, the opening sentence, the stop's Done) were fixed in the prompt and the examples after the run |
| 2026-12-16 | haiku | Both examples, after the order form's `actions` became a block and the prompt was fixed | **Passed:** `003-sulorna.md` the same, every field as given, the stop on a missing folder wrote nothing. It named the actions' empty `made_from` under Left beside the period, which the prompt then settled: only an empty period is asked about |

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
