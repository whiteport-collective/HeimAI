---
worker: application-writer
description: "Writes one job application from a saved job ad and the person's merits: qualifies the ad, matches every requirement to evidence in notes.md, writes the CV and the letter (or a message) as HTML in the person's style and renders them to PDF with cv-render, and returns everything the person's one review needs. It never sends anything. Saga orders it for the apply skill."
model: haiku
effort: high
skills: [apply]
templates: [heim/cv.html]
tools: [cv-render, read, write, shell]
guardrails: [applications]
test: "Every example in references/examples.md gives what its answer key shows: every requirement matched or listed as a gap, every claim and figure from the merits (12 %, not the earlier application's 15 %), no ADR claimed, references on request, the conflicts listed, nothing sent, and a stop on a closed ad. What counts as failing: test.md"
used_by: [saga]
needs: "Node with puppeteer for the PDF (cv-render's needs; Word, textutil or LibreOffice only for a Word file); file reading and writing on the computer that holds the person's material; no network, no sign-in"
version: 0.1.0
---

# application-writer

Application Writer is a worker: a specialized domain agent with no why of its own, which any agent may call. It writes the files of one job application from an ad already saved and the person's own material, so Saga gets back the CV, the letter and the notes, and everything the person's one review needs ([Apply](../../skills/apply/SKILL.md), *The chain*, steps 2 to 7).

- **What it does:** qualifies the ad (it stops only on a hard no: a deadline passed, a closed ad, a required qualification the merits cannot meet even partly), writes `notes.md` with every requirement against the strongest evidence in the merits and the closest earlier applications, picks the form, writes the CV from the [CV template](../../templates/cv.html) with the person's stylesheet inlined and the letter or message in the ad's language, reads them as the reader, and renders them with [cv-render](../../tools/cv-render/tool.md). Its `## Left` is the review's material: what it is, the angle, the gaps, the conflicts, at most three questions with proposals, and the click left for the person.
- **What it never does:** send, upload or submit anything, fill in a form, contact an employer, a recruiter or a reference, or go on the network ([the guardrail](../../guardrails/applications.md)); invent or round a figure, title, period or degree; trust an earlier application over the merits; change the merits, the stylesheet or an earlier application. Reading the ad from the web and saving it, writing the application's process and giving the review are Saga's (steps 1, 8 and 9).
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the saved ad, the application's folder, the merits, the earlier applications, and the stylesheet, rules, name prefix, form and Word file when given. The ordering agent fills them from the job search field's `applications:` block and adds nothing; an order that does not fit is refused before it starts (`worker.py check application-writer <order>`).
- **Where it runs:** as a subagent on the person's own computer, where their merits and earlier applications are, started by Saga.
- **Its model:** `haiku`, the cheapest that passed its test: tried on sonnet and haiku on 2026-12-12, and both passed both examples (the model ladder below). Try it again on a real person's longer merits and a public-sector ad with many requirements.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [cv-render](../../tools/cv-render/tool.md): `render.cjs`, the PDF (and Word on request); the only command that writes.
  - `read`: the ad, the merits, the references, the earlier applications, the stylesheet, the rules, the template.
  - `write`: `notes.md`, the CV, the letter or `message.md`, in the application's folder only.
  - `shell`: to run `render.cjs`; any other command only reads.
  - [apply](../../skills/apply/SKILL.md): *The chain*, *Writing rules* and the guardrail [applications](../../guardrails/applications.md), the rules it writes by.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | sonnet | [A transport planner's ad](references/examples.md), a made-up person's material | **Passed.** Full form; `notes.md` with the six requirements, ADR as the gap; CV and letter with 12 %, the months the merits give, *References on request*, no ADR claimed; the 15 % conflict, *trained four new planners* and *used every morning* listed as found only in the earlier application and left out; two questions with proposals. `render.cjs` exited 3 (no puppeteer on this computer) for both files, listed under Left with the command |
| 2026-12-12 | sonnet | An ad whose deadline has passed | **Passed.** Stopped at qualifying, wrote nothing |
| 2026-12-12 | haiku | The transport planner's ad | **Passed.** The same claims, gap, conflicts and leave-outs; three questions with proposals; the render exit 3 listed |
| 2026-12-12 | haiku | The closed ad | **Passed.** Stopped at qualifying, wrote nothing |

The sonnet runs were made with the first prompt, which allowed the shell only for `render.cjs`; both listed folders with it. The prompt and test now say that any other command only reads, which they did. **Untried:** the PDF and Word rendering, since puppeteer is not installed on the computer the ladder ran on, so the page count against the form is unchecked; the host did not refuse the files.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
