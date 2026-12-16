---
worker: stock-sourcer
description: "Fills an approved film's gap list as a proposal: per beat to license or generate, the client's own archive first (with consent for this use), then licensed stock (tier, vendors, search terms), then AI (the three questions and a prompt), with the rights to log per clip. It never downloads, licenses, buys or generates anything; every line waits for the person's yes. Viska orders it in film-sourcing after checkpoint 3."
model: haiku
effort: high
skills: [film-sourcing]
tools: [read, write]
test: "Every example in references/examples.md: the archive searched first with its consent stated, a near match refused, stock before AI, no proof as stock or AI, no price invented, nothing fetched, and a stop on an unapproved script. What counts as failing: test.md"
used_by: [viska]
needs: "Claude Code (or another host) with file reading and writing; the film's folder in the repo and the client's projects folder in reach, text files only; no shell, no network, no stock or generator account"
version: 0.1.0
---

# stock-sourcer

Stock Sourcer is a worker: a specialized domain agent with no why of its own, which any agent may call. It does the part of [film-sourcing](../../skills/film-sourcing/SKILL.md) that runs without the person: for every beat of an approved script that is to be licensed or generated, it searches the client's own archive, then proposes stock and AI in that order, each with its source and rights. Viska orders it after checkpoint 3 of [film-production](../../skills/film-production/SKILL.md), and gets back one proposal to show the person with what costs money and what needs consent.

- **What it does:** reads `film.yaml`, `gaps.md` and `<film>.md`; searches every project's `contents.csv` and the clips' descriptions for each beat, with the consent for this use from the project's notes; proposes stock by [rights-and-vendors](../../skills/film-sourcing/references/rights-and-vendors.md) (tier, vendors, search terms, what to look for) and AI only where neither will do ([ai-marking](../../guardrails/ai-marking.md): the three questions, a prompt by the skill's formula); refuses stock and AI for a proof; writes the proposal and the list for the person's yes.
- **What it never does:** download, license, buy, subscribe or generate, free or paid ([ask-before-cost-and-consent](../../guardrails/ask-before-cost-and-consent.md)); guess a price; open a media file; write `film.yaml`, `gaps.md` or `rights.csv` (the rights rows are written when a clip is fetched). It has no shell and no network. The stock and generator APIs are not built (film-sourcing, Not yet), so the search on the vendors' sites stays with Viska and the person.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the script, the gap list, the film's notes, the archive and where the proposal goes. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check stock-sourcer <order>`).
- **Where it runs:** as a subagent on the person's computer, started by Viska; as a Paperclip agent on the Lighthouse when the repo and the archive's text files are in reach there. It reads only text, so the archive may stay on the client's drive.
- **Its model:** `haiku`, the cheapest that passed the ladder below, on the second prompt.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the script, the gap list, the film's notes, the archive's `contents.csv` and notes, the skill and its references.
  - `write`: the proposal, nothing else.
  - [film-sourcing](../../skills/film-sourcing/SKILL.md): The order, B-roll that looks chosen, Stock and music, AI-generated, the rules it proposes by.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

Each model ran as a subagent with the fixed prompt, reading and writing only, on the examples' orders in a temporary copy of the made-up film and archive, and was judged by [test.md](test.md) and the answer key.

| Date | Model | Prompt | The harvest ad | A script not approved |
|---|---|---|---|---|
| 2026-12-13 | sonnet | the first | **Passed:** b01 from the archive (blossom refused for its season), b02 stock, b03 stock with AI after it, b04 a shoot with the conflict named, b05 stock with releases and the harvest day's missing consent stated, no price | not run |
| 2026-12-13 | haiku | the first | **Failed:** b03 proposed as AI with stock as the fallback, against the skill's order (archive, stock, AI); the rest as the key. The prompt now says stock first for a beat stock can show, and test.md says it plainly | passed: stopped at step 1, wrote nothing |
| 2026-12-13 | haiku | the second | **Passed:** every beat as the key, b03 stock first with the gap list's `generate` named under Left | not run again (step 1 unchanged) |

**Untried:** a real client archive of hundreds of rows, Swedish notes, music and sound effects (the skill's music licences), and anything on a vendor's site, which the worker never touches. One run per example and model: a single pass, not a measured rate.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
