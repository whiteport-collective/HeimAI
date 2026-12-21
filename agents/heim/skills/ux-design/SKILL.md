---
name: ux-design
source: heim
owner: freya
description: "Designs the pages the scenarios call: sketches every page in every state, width, language and theme, writes each page's spec beside its sketches as the record of what was decided (purpose, design decisions, objects, states), and takes the page to approved, where Mimir builds it. Use when scenarios exist and pages are to be designed, when a page needs changing after feedback, or when someone says \"let's design the start page\" (\"vi designar startsidan\"), \"show me what it could look like\" (\"visa hur det kan se ut\") or \"write the spec\" (\"skriv specen\")."
used_by: [freya]
version: 0.3.2
tools: [heim/scenario-index, heim/token-extract, heim/project-log, heim/sketch-preview]
templates: [heim/page, heim/content/objects, heim/content/states, heim/content/decisions, heim/sketch]
guardrails: [heim/approval-gate, heim/page-checks, heim/visual-authority, heim/proposals-are-marked, heim/one-question-at-a-time]
---

# UX design

A page is sketched so the person can walk it in every state before they judge it, and specified so Mimir can build it without a meeting. The page is one markdown file: its spec, and a sketch for each of its states as HTML blocks (decision 53). The spec is Freya's record of what was decided and why, so nothing is reinvented and the person can see the reasons. The person approves the sketches and the spec together, and only then is the page Mimir's.

**The sketch is the wide step, the build the narrow one** (Mårten, 2026-12-05, translated: "there is a lot that can be analysed in sketch mode, all the responsive modes and such. As the agents become more independent, it is easier to send Freya off to dream up a system in md files with HTML blocks than to build a fully working system"). Freya sketches the whole system on her own: every page in every state, at every width, in every language and both themes. The build starts where a sketch can no longer answer: real data, real interaction, speed, and the services the page talks to. That is Mimir's, on a branch.

## Before the first page

- **The brief and the impact map** (`brief/`, `impact-map/impact-map.yaml`, the project's own or the Heim's it inherits; `01-brief/` and `02-impact-map/` in a Heim not yet moved). Without them, hand over to Saga.
- **A scenario** that calls the page ([ux-scenarios](../ux-scenarios/SKILL.md)), and `tools/scenario-index/index.py check` passes, so every step's usage goal is on the map.
- **Read** what decides the page: the scenarios that call it, `solution.md` (its platform requirements), the design system (decision 51) and the project's `design-system.md`, `marketing.md`, the page-keyword map in `keyword-analysis.md` (`10-solution.md`, `11-design-system.md`, `20-marketing.md` and `21-keyword-analysis.md` in a Heim not yet moved), and the tone of voice. An older project's `C-UX-Scenarios/` and `D-UX-Design/` are read, never created.

## Where things are

Decision 26 puts the design in the project's `07-design/`:

```
<project>/07-design/
  scenarios/                 the scenarios and their index (ux-scenarios)
  pages/                     a tree that follows the product's own structure
    start-page.md            one file per page, from templates/page.md: its spec and its sketches
    impact-map.md
    impact-map/
      persona.md             a page under the impact map
```

A page has **no number** (Mårten, 2026-12-05, translated: "a page has no number in the flow, since it can occur once or several times per scenario, or in several different scenarios"). It is named by what it is, lowercase with hyphens, and placed in the tree where it sits in the product. A page that several scenarios pass is one file; which scenarios use it is in its states' Steps lines. A picture the person gave (a photo of a whiteboard) lies in a folder of the page's name beside it, `pages/start-page/`. An older page in `pages/<page>/spec.md` is moved into the new form the next time it changes.

## The page file

From [the template](../../templates/page.md). Four blocks, separate so the glass can stack them under each other on a phone (Mårten, 2026-12-05), each a Pandoc fenced div:

- **Purpose** (`.purpose`): the one job, who arrives, success, where they come from and go to, the sections in order.
- **Design** (`.decisions`): each design decision with its reason and the force it serves.
- **Objects** (`.objects`): every object fully described (below).
- **States** (`.states`): every state, with its marker, the steps that call it and its sketch.

Then Open questions and Page checks, and at the end the sketches, one HTML block per state, each placed by a show mark in its state. Design, Objects and States are **content templates** ([templates/content/](../../templates/content/README.md)): written out in full in the file, drawn collapsed in the glass, a row per item that opens when needed (Mårten, 2026-12-05).

**The marker lives on the page** (Mårten, 2026-12-05, translated: "The marker must lie on the page, in the list of states, but be called on by the state. It is also a good way to link back to the scenario"). A state's Marker names a letter and the object where the step's interaction is (`A on start-steps-impact-map-open`); the sketch marks that element with `data-object="start-steps-impact-map-open"`, and the glass draws the letter there. The state's Steps line links each scenario step that calls it.

## The loop, per page

1. **Read the page's steps.** The scenarios say who arrives at each state, from where, feeling what, and which usage goal it serves. Everything on the page answers that.
2. **Sketch every state** the steps call, and loading, empty and error where the page has them, from the start to the end of the file, the way [sketching.md](references/sketching.md) says: the sketch kit's marks, never the design system's components, real words only where the words are the point. Check each sketch in the six device views, in every language and both themes, before it is shown.
3. **Walk the sketches as the scenario** with the person, one step at a time: the glass plays the scenario, each step showing its page in its state, with the step's line and the arrows in one bar (open-glass 3.23). Talk about what is on the screen, one question at a time: what the page must do for the person arriving, what they need to see first, what they do next, how it feels when they leave, and what can go wrong (empty, loading, error). The person looks through every step first and gives the feedback in one go, when that is how they work; short corrections are drawn in at once.
4. **Write the spec as it is decided:** the purpose, every object fully described, the states, and each design decision with its reason and the force it serves. How a spec is written well: [spec-quality.md](references/spec-quality.md). The spec holds only its own wording: a proposal not yet agreed is pointed at in `.heimai/decide.yaml`, never marked in the file; facts nobody has given are `[needed: …]` ([proposals-are-marked](../../guardrails/proposals-are-marked.md)).
5. **Mark the point *draft shown*** in the development process when the person has walked the sketches.
6. **Approval.** The person approves the sketches and the spec together ([approval-gate](../../guardrails/approval-gate.md)). On their yes, Freya makes sure the two agree, sets the point *approved* with the date, and the page is Mimir's. A change after that goes through the gate again, and *approved* opens again.

When the person shares a sketch of their own, it is read together with them before anything is specified: [sketch-reading.md](references/sketch-reading.md).

## The views of a sketch

Every sketch answers six device views (Mårten, 2026-12-05), each sized by its screen, with the browser's bars drawn inside the screen on every device so every size is measured the same way:

| View | Screen | Frame |
|---|---|---|
| Desktop | 1920 × 1080 | a browser window |
| Desktop, turned | 1080 × 1920 | a browser window |
| Laptop | 1280 × 800 | a browser window |
| Tablet | 768 × 1024 | the device, the browser's bar at the top |
| Tablet, turned | 1024 × 768 | the device |
| Phone | 390 × 844 | the device, the address bar at the bottom; never turned |

The viewer picks the view, the **language** and **light or dark** above the sketch. Those choices belong to the sketch, never to the spec, which keeps its one format (Mårten, 2026-12-05, translated: "as a choice for the sketch, because different languages to the user can be very different in length"). So the sketch writes every word that matters in every language the page has, and the longest one must fit in every view.

## The development process

The development of a site or an app is one process in the project's `tasks/`, in the ordinary process format (HeimAI's `docs/reference/process-files.md`), with a point per page and step: *draft shown*, *approved*, *built*, *tested*, *live*, *verified*. Freya owns the points up to *approved*; Mimir the rest. The process links each page to its file, and the page's states are the acceptance criteria. No design status is kept anywhere else.

```md
## Points
| Point | When | Status |
|---|---|---|
| Start page: draft shown ([page](../07-design/pages/start-page.md)) | 2026-11-20 | done |
| Start page: approved | | open |
```

A project without the process gets one proposed with the first page (`tasks/development.md`, owner Freya until the first page is approved) and created on the person's yes.

## What a spec holds

The template has the blocks; these are what matter:

- **Purpose and the usage goal:** the one job the page does, for whom, and the force it answers.
- **Every object fully described,** so the coding agent builds it without a meeting (Mårten, 2026-12-03), with an object id named by function (`booking-primary-cta`, not `blue-button`): its copy in every language, its look (role, type and the design system's component), its behaviour, its data, its states, its accessibility and its test. The sketch never shows the component; the spec names it, for the build.
- **The states:** every state a step calls, and default, loading, empty, error and success where the page has them. They are what Mimir builds and tests against.
- **The design decisions** with their reasons, so the next person changes them knowingly.
- **For a public page,** what [page-checks](../../guardrails/page-checks.md) lists: speed, headings, images and alt text, languages, structured data.
- **Open questions,** each with who decides. Interaction at the level of the device (send while streaming, auto-scroll, the soft keyboard, timings in milliseconds, gestures, hover micro-interactions) is not designed on paper: it goes here, tagged "to be designed against a real device".

## How it looks

A sketch shows principles, not solutions (Mårten, 2026-12-05, translated: "A sketch must be able to scale and be demoed on a phone. We show principles, not solutions"), so nobody judges the look from it: grey lines for body text, outlined boxes, no colour and no real fonts, in a frame (Mårten, 2026-12-03). How it is drawn: [sketching.md](references/sketching.md).

The look is decided in the design system and comes alive in the build. What decides it is the order in [visual-authority](../../guardrails/visual-authority.md): the approved spec, the project's design system, the Heim's, the person's taste, and Taste (`agents/taste/`) only for what those leave open. Taste's check for AI patterns runs on what is built, before it is shown.

## Tokens

Tokens are the design system's, changed only there (decision 51). They are taken **once**, from the first built page or from an existing site being taken in: `tools/token-extract/tokens.py extract` lists the colours, type, spacing and radii in use, Freya names them and proposes them for the design system's tokens file, and the person approves. After that, `tokens.py diff` on each built page is a check, run with Mimir's build checks: a hard-coded value that has a token, or a new value that has none, comes back to Freya as a proposal (a new token, or a change to the page).

## An existing product

When code exists without specs, list the pages with `scenario-index`, compare them with the routes the code has, and spec only the pages that are about to change; the rest are accepted as built until they do.

## After the page is built

When Mimir reports a page built, Freya may look at it against the spec with fresh eyes. A difference where the spec is right is a bug, and goes to Mimir through [Bugreport Anything](../bugreport-anything/SKILL.md); anything else is a spec change through the gate. Feedback rounds and user tests on pages follow [Feedback Anything](../feedback-anything/SKILL.md) and [Usertest Anything](../usertest-anything/SKILL.md), and the rule [feedback-rounds](../../guardrails/feedback-rounds.md).

## Done

A page is done for Freya when:

- every state a step calls has its sketch, each checked in the six views, every language and both themes;
- the sketches and the spec say the same thing, and every text is there in every language, every state listed with its marker and steps, every decision with its reason;
- nothing in the file is `[needed: …]`, and no entry for it is left in `.heimai/decide.yaml`, unless the person chose to leave it open;
- `scenario-index check` passes: every step's page and state exist, and every state's steps point back;
- the person approved both, and the point *approved* has its date;
- `tools/project-log/log.py append` records it, the work is committed, and the folder's presentation in `07-design/` says where the pages stand ([folder-presentation](../folder-presentation/SKILL.md)).
