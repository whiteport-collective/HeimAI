---
worker: action-writer
description: "Writes an action's document in a Heim's marketing folder from an order: its name, description, message, media, chosen channels with a prompt per account from each channel's requirements, and its chain, in a campaign or loose with the next 000 number, and points the campaign's line to it. Viska orders it in social-create, and for an action started in the glass."
model: sonnet
effort: high
skills: []
tools: [read, write]
guardrails: [no-invented-claims]
test: "Every example in references/examples.md gives the document and the report its answer key shows: the right number, every field from the order, a prompt per channel within its requirements, the media as given, the chain, the campaign's line pointing to it, no post written, and the stop when a channel has no document. What counts as failing: test.md"
used_by: [viska]
needs: "Nothing but reading and writing: a checkout of the Heim's repo with its marketing folder and channel documents"
version: 0.1.0
---

# action-writer

Action Writer is a worker: a specialized domain agent with no why of its own, which any agent may call. It writes one action's document in a Heim's `marketing/actions/`, from the order Viska fills in [social-create](../../skills/social-create/SKILL.md); Viska gets the document and a report, and then orders [post-writer](../post-writer/worker.md) for each account.

- **What it does:** writes `actions/<id>-<slug>.md` in the form [where-things-lie](../../../../../../ravens/where-things-lie.md) section 1 gives: front matter `kind: action`, `campaign` when it has one, `channels`, `made_from`, `type` for an event; the name, the description, `## Budskapet` (`## Message`), `## Media`, a section per channel with one `Prompt:` block written from the message and that channel's `requirements:` and standing `reactions:`, and `## Kedjan` (`## Chain`) from the rows the order gives, which the ordering agent writes from the platform skill. In a campaign it sets `action:` on the campaign's line in the same run, and with `file` it fills only what is empty. It never writes a post, a channel document or a `Post:` line, never publishes, and never invents a fact, a figure or a tag the order and the channel documents do not give.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md). The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check action-writer <order>`).
- **Where it runs:** as a subagent on the person's own computer, started by Viska, and as a Paperclip agent on the Lighthouse. The same prompt, tools and test on both.
- **Its model:** `sonnet`; the ladder below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the order, the campaign, the channel documents and the existing actions (for the next number).
  - `write`: the action's document, the campaign's line, and the order's handover, nothing else.
  - [no-invented-claims](../../guardrails/no-invented-claims.md): a prompt asks for nothing the message and the channel do not hold.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

The prompts are written from the message for each channel's readers: analysis whose quality the test can check only in part (the form, the requirements, the number), not the words. By the principle in [create-worker](../../skills/create-worker/SKILL.md) section 6, `sonnet` is the floor, and no cheaper model is tried.

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-16 | sonnet | Both examples, as a subagent with this prompt on made-up repos in a temp folder | **Passed:** `000-02-ny-butik-i-lund.md` with the message word for word, a prompt per channel within its requirements (no hashtags on Facebook, the link in the profile on Instagram), the chain, no post; the stop on a channel with no document wrote nothing. The ambiguities it named (the chain's default row, the requirements per format, the stop's Done) were fixed after the run |

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
