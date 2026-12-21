---
worker: post-writer
description: "Writes one planned post for one account and format in a Heim's marketing folder from an order: the text as it will be posted, within the channel's requirements, its tags and number, from its action's prompt or, for a loose post, from the order's message, and adds its Post line to the action's section. Viska orders it in social-create, once per account."
model: sonnet
effort: high
skills: []
tools: [read, write]
guardrails: [no-invented-claims]
test: "Every example in references/examples.md gives the post and the report its answer key shows: the right folder and number, the text from the prompt within the channel's requirements, nothing beyond the message's facts, the action's Post line, status planned, and the stop when the action has no section for the channel. What counts as failing: test.md"
used_by: [viska]
needs: "Nothing but reading and writing: a checkout of the Heim's repo with its marketing folder and channel documents"
version: 0.1.0
---

# post-writer

Post Writer is a worker: a specialized domain agent with no why of its own, which any agent may call. It writes one planned post in a Heim's `marketing/posts/`, from the order Viska fills in [social-create](../../skills/social-create/SKILL.md): one per account and format of an action, or one loose post when the person wants something on one account only. Viska gets the post and a report.

- **What it does:** writes `posts/<yyyy>/<mm>/<stem>.md` and a `<stem>.csv` with only its header, in the form [where-things-lie](../../../../../../ravens/where-things-lie.md) section 1 gives (the record, the post's body): front matter with `number` (an action's post), `channel`, `platform`, `account`, `format`, `action` (an action's post) and `status: planned`; the `# ` title, the text as it will be posted in a fenced block, `## Tags`, `## Upload`, and `## Steps` from the action's chain for that account. It writes the text from the action's prompt for that channel and the action's message, or for a loose post from the order's message, within the channel's `requirements`. For an action's post it adds the `Post:` line, linking the post's record, last in that channel's section of the action. It never publishes, never writes the prompt, the message, a channel document or another post, and never adds a fact the message does not hold.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md). The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check post-writer <order>`).
- **Where it runs:** as a subagent on the person's own computer, started by Viska, and as a Paperclip agent on the Lighthouse. The same prompt, tools and test on both.
- **Its model:** `sonnet`; the ladder below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the order, the action, the channel document and the action's posts (for the next number).
  - `write`: the post, the action's `Post:` line, and the order's handover, nothing else.
  - [no-invented-claims](../../guardrails/no-invented-claims.md): the post says nothing the message does not hold.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

The post is the text the readers see, written for one channel in the project's voice: its quality the test can check only in part (the form, the length, the facts), not the words. By the principle in [create-worker](../../skills/create-worker/SKILL.md) section 6, `sonnet` is the floor, and no cheaper model is tried.

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-16 | sonnet | Both examples, as a subagent with this prompt on made-up repos in a temp folder | **Passed:** `000-02-01-instagram-ny-butik-i-lund/post.md`, 98 characters against 2200, no fact beyond the message, the `Post:` line in the action; the stop on a missing section wrote nothing. The ambiguities it named (the link form of the `Post:` line, the slug, the stem of an undated planned post) were fixed after the run; the paths of that run were of the layout before 2026-12-21 |

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
