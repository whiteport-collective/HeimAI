---
page: {{page}}                      # the file's name: 07-design/pages/<path>/<page>.md, lowercase with hyphens
title: "{{title}}"
route: "[needed: the URL or route, e.g. /book]"
serves: "{{persona}} / {{force}}"   # the usage goals on the impact map the page answers, `;` between several
lang: {{lang}}                      # the language the spec is written in (decision 53)
languages: [{{languages}}]          # every language the page is shown in; the sketch writes its words in each
visibility: public                  # public, signed-in or admin; a public page has the page checks
updated: {{date}}
---

<!-- One file per page: its spec and its sketches. How to write it: skills/ux-design/SKILL.md and
     references/spec-quality.md; how to draw the sketches: references/sketching.md. The page has no
     number: the scenarios call it, as many times as they need, by its states. Which scenarios use it
     is in each state's Steps line, and scenario-index checks it against the scenarios.
     Purpose, Design, Objects and States are separate blocks, so the glass can stack them on a phone.
     Design, Objects and States are content templates (templates/content/): written out in full here,
     drawn collapsed in the glass, one row per item. A proposal not yet agreed is pointed at in
     .heimai/decide.yaml, never marked here; a fact nobody has given is [needed: …].
     The status of the page is not kept here: it is the points in the project's development process. -->

# {{title}}

*The spec of the whole screen [needed: the route, as `route:` says], with its sketches in every state; not a client's data.*

:::: {.purpose}
## Purpose

**The job:** [needed: the one thing this page must do, in one sentence]

**Who arrives:** [needed: from the scenarios: who, from where, feeling what]

**Success:** [needed: what the person has done or knows when they leave, and how we will know]

**Comes from:** [needed: the pages or links that lead here] · **Goes to:** [needed: where they go next]

**Sections:** [needed: the page's sections in order, each with why it is there]
::::

:::: {.decisions}
## Design

<!-- Content template: templates/content/decisions.md. Why the page is the way it is, so the next
     person changes it knowingly. A deliberate deviation from the design system is named here. -->

#### [needed: the decision, in a few words] {#decision-[needed]}

| | |
|---|---|
| Decision | [needed] |
| Why | [needed] |
| Serves | {{persona}} / {{force}} |
::::

:::: {.objects}
## Objects

<!-- Content template: templates/content/objects.md. Per section, top left to bottom right. The id
     is named by function, not content or look: <page>-<section>-<object>, and the sketch marks the
     same element with data-object="<id>". Every object is fully described, so the coding agent
     builds it without a meeting. A row that does not apply says "none". -->

#### [needed: object name] {#{{page}}-[needed]}

| Property | Value |
|---|---|
| Section | [needed: the section it is in] |
| **Copy** | |
| Translation key | `[needed]` |
| EN | "[needed]" |
| Variables | [needed: each `{name}` in the text and where it comes from, or none] |
| Plurals | [needed: the forms per language, or none] |
| Longest text | [needed: the longest the text can get in any language, and how the object holds it] |
| **Look** | |
| Role | [needed: the visual role, e.g. Headline; the heading level, e.g. H1] |
| Type | [needed: e.g. button, link, input, text, image, list] |
| Component | [needed: the design system's or the stack's component] |
| **Behaviour** | |
| Does | [needed: what happens on use, or none] |
| Keyboard | [needed: Tab, Enter, Escape, arrows: what each does, or none] |
| **Data** | [needed: where each value shown comes from, or none] |
| **States** | [needed: how it looks and acts in each of the page's states that touch it] |
| **Accessibility** | [needed: the label or alt text per language, what is announced, its place in the focus order] |
| **Test** | [needed: given …, when …, then …] |
::::

:::: {.states}
## States

<!-- Content template: templates/content/states.md. Every state the page can be in: the ones the
     scenarios' steps call, and loading, empty and error where the page has them. They are the
     acceptance criteria Mimir builds and tests against: a state that is not here will not be built.
     The marker is the letter the glass draws on the object where the step's interaction is. Steps
     links each scenario step that calls the state. The show mark places the state's sketch, an HTML
     block at the end of this file; two states may show the same sketch. -->

#### Default {#default}

| | |
|---|---|
| When | [needed] |
| Sees | [needed] |
| Can do | [needed] |
| Marker | [needed: A on `{{page}}-[needed]`, or none] |
| Steps | [needed: [Scenario title, step n](../scenarios/NN-[needed].md#sn), or none] |

::: {show=#sketch-default}
:::

#### Error {#error}

| | |
|---|---|
| When | [needed] |
| Sees | [needed] |
| Can do | [needed: the way out] |
| Marker | none |
| Steps | none |

::: {show=#sketch-error}
:::
::::

## Open questions

<!-- Each with who decides. Interaction at the level of the device (send while streaming, auto-scroll,
     the soft keyboard, timings in ms, gestures, hover micro-interactions) goes here, tagged
     "to be designed against a real device". -->

| # | Question | Who decides | Status |
|---|---|---|---|
| 1 | [needed] | [needed] | open |

## Page checks

<!-- For a public page: what guardrails/page-checks.md lists. Mimir checks each in the build. -->

| Check | Value |
|---|---|
| Title and description, per language | [needed] |
| Headings | [needed: the one H1, and the H2–H3 outline] |
| Images | [needed: each with its size, format, dimensions, loading and alt text per language] |
| Languages | [needed: hreflang alternates, x-default and the canonical URL per language] |
| Structured data | [needed: the schema.org type and its key properties] |
| Speed | [needed: "the site's budget", or this page's own and why] |
| Site-wide | [needed: favicon set and security headers, or "as the site"] |

<!-- The sketches, one block per state, placed by the show marks above. Drawn only with the sketch
     kit's marks (templates/sketch/kit.css, references/sketching.md), never the design system's
     components. The kit lays out the window for every device the glass shows, and switches language
     and light/dark. -->

::: {#sketch-default .block .sketch}
```{=html}
<div class="sk-page">
  <header class="sk-row">
    <b class="sk-logo"></b>
    <span class="sk-line w30"></span>
  </header>
  <main class="sk-stack">
    <h1 class="sk-h1" data-object="{{page}}-[needed]"><span lang="sv">[needed]</span><span lang="en">[needed]</span></h1>
    <span class="sk-line"></span><span class="sk-line w80"></span>
    <a class="sk-btn pri" data-object="{{page}}-[needed]"><span lang="sv">[needed]</span><span lang="en">[needed]</span></a>
  </main>
</div>
```
:::

::: {#sketch-error .block .sketch}
```{=html}
<div class="sk-page">
  <main class="sk-stack">
    <div class="sk-box sk-note"><span lang="sv">[needed]</span><span lang="en">[needed]</span></div>
  </main>
</div>
```
:::
