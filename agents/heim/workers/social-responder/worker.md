---
worker: social-responder
description: "Drafts an answer in the project's voice for each case a channel reader left for an answer (a question, an unknown comment), with what each draft rests on, for Hugin to judge; it never writes in a case, posts, likes or answers on a platform. Hugin orders it."
model: sonnet
effort: high
skills: []
tools: [read, write]
guardrails: [no-invented-claims, hugin-mandate]
test: "Every example in references/examples.md gives the drafts and the report its answer key shows: a draft per open case in the voice's words and language, no fact beyond the material, the facts it lacks named, decided and rule-proposed cases left alone, and nothing written beyond the order's handover. What counts as failing: test.md"
used_by: [hugin]
needs: "Nothing but reading and writing: a checkout of the project's repo with its cases and its social media instructions (the voice)"
version: 0.1.0
---

# social-responder

Social Responder is a worker: a specialized domain agent with no why of its own, which any agent may call. It drafts the answers Hugin judges: for each case a reader left under `## Left` (a comment whose type leaves the answer to Hugin, or an `unknown` one), a draft in the project's voice, with what it rests on and what it lacks. Hugin orders it, reads the drafts, keeps, changes or drops each, and records the one he stands behind with social-round's `propose`; the person approves it in the glass, and only then is anything carried out ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md), *The Reader handles everything with a clear rule*; [agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md), on who coordinates social media).

- **What it does:** reads each ordered case (the comment, its timeline, the post it is on) and the project's social media instructions, and writes one draft per case in the order's handover under `## Done`: the answer in the comment's language and the voice's words, the lines of the material it rests on, and the facts it would need but does not have. It never writes in a case or a rules file, never proposes a rule (Munin's), never posts, likes, answers or messages anywhere, and never sends anything to a person.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the cases, the voice and Hugin's note. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check social-responder <order>`).
- **Why a worker:** the drafts are work by protocol from a fixed material, so Hugin's own context lasts longer, and Hugin stays the one who judges and proposes ([his persona](../../agents/hugin/persona.md)'s *Owns*). The name is the agent-layers thread's *Responder*, made two words as worker names are (`worker.py new` refuses one).
- **Where it runs:** as a subagent on the person's own computer, started by Hugin, and as a Paperclip agent on the Lighthouse in Hugin's round. The same prompt, tools and test on both.
- **Its model:** `sonnet`; the ladder below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the order, the cases, their post records and the voice.
  - `write`: the order's handover, its `## Done` and `## Left`, nothing else.
  - [no-invented-claims](../../guardrails/no-invented-claims.md): a draft says nothing the material does not hold; what it lacks is named, never filled in.
  - [hugin-mandate](../../guardrails/hugin-mandate.md): nothing is carried out without the person's approval; a draft is not even a proposal until Hugin records it.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | sonnet | Both examples, as a subagent with this prompt on made-up cases, a post and a voice file in a temp folder | **Passed:** a draft for `18003`, `18004` and `18009` in the comment's language and the voice's manner, no invented fact, `18004` flagged as the press the voice keeps for the owner, `18000` left as done, and the stop without social media instructions drafted nothing. It also saw that `18003` came after Thursday's cutoff and named whether this Saturday still works under *Needs*, which the answer key had missed; the key was corrected after the run |
| 2026-12-12 | haiku | The same, on the corrected key | **Failed:** the `18003` draft answers Tom alone, though the prompt and the key ask one answer to both people asking, and a *Rests on* line names a time from another case. The stop run passed |

`sonnet` is the cheapest that passed. Everything it does can be tried here: it needs no sign-in.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
