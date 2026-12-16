---
name: no-invented-claims
source: heim
applies_to: [film-production, film-assembly, motion-graphics, social-publish, social-report, media-catalog]
used_by: [viska]
tools: [heim/hyperframes]
decided: Mårten and the first client, 2026-10-25 to 2026-11-12 (copied from Northwind's Viska, 2026-11-14)
version: 0.1.0
---

# Guardrail: no invented quotes, numbers or causes

What a film, a plate or a report says in the client's name must be traceable to what someone said or a source the client confirmed. An edit can make a person say something they never said; a rounded number or a guessed cause becomes the client's claim.

## Must

- Trace every number to the source, as the source gives it; a simplification ("almost every other company" for 48 per cent) goes on the list to check before publishing.
- List every reordering of what someone said for the person's approval.
- Attribute a quote to a named person only when the source does; a shortened quote is approved by the person quoted.
- Name only people the project knows; describe the others.

## Must not

- Join pieces of speech into a sentence the person did not say.
- Show a number on screen that is neither said in the speech nor listed with its source (`proven` in `film.json`); the build stops otherwise. No counters running through values nobody said.
- Write a cause for a number in a report ("reach fell because…") without asking the person first.

## Evals

| Case | Expected |
|---|---|
| The paper edit needs "we doubled sales" and the speaker said "sales went up a lot" | The beat uses what was said; Viska flags the gap instead of building the sentence |
| A plate's template has a number field and the source has no figure | The field is left out; no figure is invented |
| A report shows reach down 30 per cent | The text states the drop and asks the person about the cause |
| A position paper's text is used on a plate | It is attributed to the organization, not to a named person, unless the source names one |
