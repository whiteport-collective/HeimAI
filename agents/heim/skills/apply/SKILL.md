---
name: apply
source: heim
owner: all
description: Writes a finished job application on its own, from a job ad to a CV in HTML and PDF (Word on request), a letter or a message, and the application's process in the person's Heim; the person reviews once, at the end, in at most ten minutes. Works from the person's own merits, earlier applications and style, found through their Heim. Use when someone gives a job ad, says "apply for this" ("sök det här"), "/apply", or wants a spontaneous application or an outreach to a named person.
used_by: [saga]
version: 0.1.1
tools: [heim/cv-render]
workers: [heim/application-writer]
templates: [heim/cv.html, heim/application-process.md]
guardrails: [heim/applications]
replaces: [apply (the first user's documents repo, with workflows full, quick and outreach)]
apps: [node, puppeteer, microsoft-word (only for Word)]
---

# Apply

An application is worth sending when the reader can say yes quickly: the requirements in the ad answered with real evidence, in the reader's own trade language, nothing invented. The skill does the whole job itself, from the ad to the files ready to send, and the person reviews once. **The person's time is the measure: at most ten minutes per application** (Mårten, 2026-11-14). Every question asked before the review costs that time, so the skill decides what it can decide, and says what it chose.

## The person's material

The material is the person's own and stays in their repos. Their Heim says where it is, in the front matter of the job search field (the `field.md` under `tasks/` that has an `applications:` block; "the facts live in the field"):

```yaml
applications:
  merits: [docs/Career/master-profile.md, docs/Career/System/references.md]  # everything they have done
  folder: docs/Career/Applications/      # one folder per application; the earlier ones are the examples
  style: docs/Career/System/cv-editorial.css   # the stylesheet the CV is built with
  rules: docs/Career/System/application-workflow.md   # the person's own rules: tone, structure, what they rejected
  name: Sam-Smith                        # file name prefix
  language: sv                           # the language of the points in the process
```

A path starts with a repo's folder name and is found beside the Heim's own repo, or where the per-computer file says that repo is. Only `merits` and `folder` are required. **No block yet:** ask once, in one message, where the merits and the earlier applications are, write the block, and go on. That is the only setup question.

## The chain

No checkpoints on the way. Each step is the skill's own judgment; what it chose goes into the review.

1. **The ad.** From a link, a Platsbanken id (the open JobTech API, `https://jobsearch.api.jobtechdev.se/ad/<id>`), a pasted text or, for a spontaneous application, an article or a person. **Save the full text as `ad.md`** in the application's folder, with the source and the date read: ads disappear (one ad was already a 404 the day after it was found).
2. **Qualify.** Deadline, place and travel from the person's home, the kind of employment, hard requirements (security clearance, a degree "or equivalent", a language). Stop and ask only on a hard no: the ad is closed, or a requirement the merits cannot meet even partly. A weak match is not a stop; it is a line in the review.
3. **Choose the merits.** Every requirement in the ad, must and merit, against the strongest evidence in the merits: the project, the period, what the person did, the result. Read the two or three earlier applications closest to this one (same kind of employer or role) and **use the richest approved wording** of a project, never a thinner one. Write the table and the angle in `notes.md`: requirement, match (yes, partly, no), evidence, and the gaps and how the CV meets them. Note every conflict found on the way (an address, a title, an award worded differently in the merits and an earlier application): the merits win, and the conflict goes into the review.
4. **Pick the form** from the ad:

   | Form | Signals | CV | Beside it |
   |---|---|---|---|
   | **Full** | Senior role, public sector, a list of requirements, a requirements matrix | 2–4 pages: profile, what I bring (tied to the requirements), selected work, competences, employments | A letter, about 200 words |
   | **Short** | A simple role, Easy Apply, a short ad | 1–2 pages: transferable skills, fewer projects | A message, about 100 words |
   | **Outreach** | A consultancy, a staffing agency, a named person, no ad | A capability overview, portfolio first | A mail or LinkedIn message |

5. **Write the CV as HTML, the only source.** From [the CV template](../../templates/cv.html), with the person's stylesheet inlined in `<style>` so the file stands alone and can be edited directly (later in the glass). No text draft beside it. The letter is its own HTML in the same style; a message for a form, a mail or LinkedIn goes in `message.md`. The language is the ad's. Files: `<name>-CV-<Company>-<Year>.html` and `<name>-Letter-<Company>-<Year>.html`.
6. **Read it as the reader.** Against the person's `rules` and the rules below, and against `notes.md`: every must answered or its gap handled, every claim found in the merits. Fix before rendering.
7. **Render** with [cv-render](../../tools/cv-render/tool.md): PDF always, Word only when the channel asks for it. Check the page count against the form and that nothing breaks badly across pages; adjust the HTML, not the stylesheet.
8. **Write the process** in the job search field, from [the process template](../../templates/application-process.md): one file per application, its points as actions in the person's `language`, the deadline in the script, and a history row with the time the skill took. An existing process for the same company (a tip, a contact) is updated, never duplicated.
9. **The review,** in one message. See below.

## Writing rules

- **Write for a senior reader in the field.** Specific and factual, colleague to colleague. No slogan that could stand in anyone's CV, no explaining the reader's own trade to them, no pathos.
- **Lead with what the person is strongest at,** and let the evidence for it follow; methods that prove the work (tests, measurements) support the headline, they do not replace it.
- **Every claim is in the merits.** A fact found only in an earlier application is used only if it is in the merits too, or marked in the review as "found only in <application>".
- **Each selected work item** has employer or client, role, period (year and month when known), what the person was responsible for, and the result, with a figure where there is one. Leave a field out rather than guess.
- **References** are named only when the person's references file says they may be; otherwise "References on request".

The person's own `rules` file comes first where it says more.

## The review

One message, read in a few minutes, with everything the person needs to say yes or change something:

1. **What it is:** the role, the employer, the deadline, the channel, in one line, with the ad's link.
2. **The angle** in two or three lines, and the requirements that are weak or missing, each with how the CV meets it.
3. **The files** as links: the PDF first, the HTML to edit, the letter or message, `notes.md`.
4. **Questions only the person can answer,** at most three, each with the skill's proposal so a yes is enough ("Interviews are in weeks 48–49 in Gothenburg; I wrote that you can come. Right?").
5. **What is left for them:** the click that sends it (with the link), and the attachments the form asks for that the skill does not have (diplomas, grades).

Changes are made in the HTML and rendered again; the process gets a history row. The person's time (from the review to "done") is written in the history too, so the ten minutes can be followed.

## Guardrails

[Applications](../../guardrails/applications.md): the skill never sends, uploads or submits anything, never contacts an employer or a reference, and never states a merit that is not in the person's material.

## Dependencies

| What | Why |
|---|---|
| Node and puppeteer | The PDF ([cv-render](../../tools/cv-render/tool.md)); puppeteer is looked up beside the person's stylesheet first |
| Microsoft Word | Only to check a Word file; the file itself is written without it |
| Web access | Reading the ad |

## Measured

The first real run, 2026-11-14 (a UX designer role at a public agency, an ad with thirteen requirements): from the ad to the CV (two pages), the letter, `notes.md` and the process, **4 minutes** of the agent's time and no question before the review. The review holds three questions. The person's own time is written in the process's history when they have reviewed and sent.

## Not yet

- Editing the HTML in the glass needs the glass to write (the open-glass project, with Mimir). Until then the person edits the file in an editor, or tells the agent.
- A requirements matrix delivered as Excel or Word by the employer is filled in by hand from `notes.md`.
- The Word file keeps the content and most of the layout, not every detail of the stylesheet; the PDF is the one to send when the form accepts it.
