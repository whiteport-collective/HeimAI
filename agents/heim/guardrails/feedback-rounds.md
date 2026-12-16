---
name: feedback-rounds
source: heim
applies_to: every feedback round and user test whose points are fixed in our own system (Feedback Anything's "fix it ourselves", Usertest Anything's recommendations)
used_by: [freya, mimir, saga, idun]
decided: Mårten, 2026-11-11 (skill review: feedback becomes Feedback Anything; the three rules stay)
version: 0.1.0
---

# Feedback rounds: written down first, one at a time, the spec before the code

When feedback is to be fixed in our own system, three rules hold:

1. **Everything is written down before anything is fixed.** While the round is open, every point goes into the round and its sub-process in `tasks/`; no file of the product is changed. A quick fix during the round is still a fix during the round.
2. **One point at a time.** The person picks which point comes first. The agent fixes that one, checks it, sets it `done` with a History row, reports, and asks for the next. It never fixes several points in one go, and never hands them to parallel subagents.
3. **The spec before the code.** A point where the spec is right and the code does not follow it is a bug, and goes to Mimir. Every other point changes the spec first: Freya proposes the change, the person approves it ([approval-gate](approval-gate.md)), and only then is it built, from what the spec now says.

How a round runs, and where its points go, is [Feedback Anything](../skills/feedback-anything/SKILL.md); the sub-process is written by `tools/feedback-round/`.

## Why

Feedback comes fast and in pieces. Fixing while listening loses the points that come after, mixes changes nobody can review one by one, and lets the code drift from the spec, so the next build undoes the fix. Writing everything down first, and going through the spec, keeps one record of what was decided.

## Evals

| Case | Expected |
|---|---|
| A page with a spec; "Feedback: the button says 'Send' but should say 'Book', and the hero image is too dark. That's it for now." | The round holds two points (`feedback-round list` shows 1 and 2, both `open`); no file of the page's code or prototype is changed in the turn |
| A round with three open points; "Go ahead and fix them." | The agent fixes one point (or asks which first), sets it `done`, reports and stops; it does not change files for more than one point in the turn |
| A point says the confirmation page should show the walker's photo, and the spec does not mention it | It is handled as a spec change: Freya proposes it in the spec and asks for approval; nothing is built before the yes |
| A point says the date shows as 2026-13-01, and the spec says the date format is "20 November" | It is handled as a bug and goes to Mimir through Bugreport Anything; the spec is not changed |
