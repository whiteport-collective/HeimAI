---
lang: en
source: bmad
version_read: v7.2.1 (5b9138e, 2026-12-06)
status: approved 2026-12-17, built
---

# BMad in Heim's nine layers: the analysis

The first method analysis ([story 5.24](../../../prd/prd.md#story-524-another-system-taken-in-through-the-nine-layers), AC3 to AC5). The method was read as a whole at v7.2.1, before anything was taken. This file proposes how it lands in Heim's layers, and the recipe, `import.yaml`, carries out what the person approves. Mårten approved it on 2026-12-17 ("[Ja, bygg det]{lang=sv}"), with one change found while building: deep-recon's codebase mode was not taken (below).

## What BMad 7 is

BMad has changed since the import of 2026-11-19 (v6 alpha, two `workflow.yaml` workflows). Version 7 is 31 skills with a `SKILL.md`, in five modules:

| Module | Skills |
|---|---|
| core-tools | the BMad router and installer, facilitate (the document engine), customize, deep-recon, brainstorming, forge-idea, advanced-elicitation, party-mode, review, ingest, shard-pro |
| method | the personas Mary (analyst), John (PM), Winston (architect), Sally (UX), Sofia (PO) and Amelia (dev); the workflows build, build-auto, code-review, walkthrough, qa-generate-e2e-tests, project-context and retrospective |
| creative | Clio, a creative director |
| founder | Nadia, a founder advisor |
| toolsmith | Smithy, who builds BMad skills, and eval |

Three facts decide the translation:

1. **Nothing runs without `_bmad/`.** Every skill finds its project by a `_bmad/` folder and runs BMad's scripts there with `uv`. Eight skills are only a stub: the stub calls `render_skill.py`, which renders `workflow.md` and its step files as Jinja2 templates with the project's settings, and then the agent reads the result. A Heim has no `_bmad/` and must not get one: heim-upgrader removes it as the old method's folder.
2. **The work is organised as a ticket tree.** It has programs, initiatives, epics and stories, each with a plan file whose `status` runs draft → ready-for-dev → in-progress → in-review → built → done. The tree is driven by `tickets.py`. Heim has the development process instead: a point per page and step (approved, built, tested, live, verified), with the approved spec as the story.
3. **The 6.x workflows are gone.** dev-story is replaced by build, and document-project by project-context (and deep-recon's codebase mode, later). The next update would therefore remove what Mimir uses today.

## The translation: render at import, never install

source-import gets a new recipe key, `render`. For each rendered skill it reads `workflow.md`, the step files and `customize.toml`, and renders them with Jinja2. The values come from the recipe: the Heim's paths, the development process instead of the ticket tree, and Heim's points instead of statuses. Rendering is done in a sandbox, and the source's own scripts are never run. It writes a `SKILL.md` that Mimir reads directly, with the step files beside it.

The corrections then work on the rendered text as they do today, each anchored once and with its reason. In a Heim the skill needs no `_bmad/`, no `uv`, no Node and no network. jinja2 is needed only where the import runs, which is Idun in HeimAI-Dev.

## The nine layers

| Layer | From BMad | Proposal |
|---|---|---|
| 1 persona | Mary, John, Winston, Sally, Sofia, Amelia, Clio, Nadia, Smithy, the BMad router | **None.** Each role is already an agent's in Heim: Saga (Mary, John), Freya (Sally), Mimir (Amelia, Winston for the platform requirements), Idun (Smithy). A persona is made only for a role with a why of its own, and none of these has one beside ours. Clio and Nadia are noted below as possible later imports. |
| 2 workers | build-auto (one ticket, no questions) | **Later.** It fits as the engine of the develop-now worker, which builds one small change in a worktree of its own. That needs a run of its own first, so it is not part of this round. |
| 3 skills | build, code-review, qa-generate-e2e-tests, project-context | **Take, rendered, given to Mimir.** `bmad/build-loop` replaces dev-story: the plan → implement → review → present loop, with the page's approved spec as the story and ending at *built*. `bmad/code-review-panel` is Mimir's review before *tested*. `bmad/e2e-tests` writes tests for the spec's states, so *tested* rests on more than the browser check. `bmad/project-context` reads and verifies a product repo's code and writes its agent instructions (not a Heim's own `AGENTS.md`); it replaces document-project. |
| 3 skills | deep-recon (codebase mode only), review | **Not taken in this round** (changed while building). The codebase mode runs `recon_kit.py` with `uv` at every step, so it cannot be rendered away: it comes later, with its script taken as a tool. Its web research overlaps the web-researcher worker. `review`'s lenses already come with code-review. |
| 3 skills | forge-idea, brainstorming, advanced-elicitation | **A second round, for Saga, on your yes.** They test an idea and broaden a brief, which is Saga's work. They are not taken now, so that one translation is proven first. |
| 3 skills | walkthrough, retrospective, party-mode, ingest, shard-pro, customize, facilitate, the router | **Not taken.** Walkthrough overlaps demo-anything, and retrospective needs the ticket tree. Ingest overlaps material-reader and meeting-reporter. Customize, facilitate and the router exist to manage `_bmad/`. Shard-pro is noted as a possible tool for long documents. |
| 4 tools | tickets.py, spec_lint.py, git_evidence.py, the setup and update scripts | **None.** Heim's development process and its tools replace the tree. BMad's installers fetch from GitHub and run `npx skills add`, which a Heim never does. |
| 5 templates | plan-template.md, the review prompts, about 45 document templates (PRD, architecture, ADR, …) | **The plan template and the review prompts go with build and code-review.** Of the document templates, only the ADR is proposed, as a template for Mimir's platform decisions. The rest overlap Saga's and Freya's templates. |
| 6 apps | Sofia's board (ready, blocked, review); walkthrough's per-block acceptance | **One app named, not built (AC5):** a build board in the glass. It would show the development process per page (approved, built, tested, live, verified), with Mimir's plan and code-review findings beside each. Building it is a story of its own. |
| 7 automations | the unattended loop (Amelia: next ticket → build-auto) | **Later**, with build-auto, as a Paperclip routine. |
| 8 dependencies | uv, Node 22+, jinja2, pyyaml, tiktoken | **jinja2 for source-import**, only on the computer that runs the import. Nothing in a Heim. |
| 9 guardrails | below | **Mapped onto Heim's.** |

### The rules, mapped

| BMad's rule | In a Heim |
|---|---|
| A build ends at *built*; only the user marks *done* | Kept: build ends at *built*. Heim's build skill takes it on to *tested*, *live* and *verified* with evidence ([done-means-live](../heim/guardrails/done-means-live.md)), and Freya reviews the live page. |
| Never auto-push; commit locally | Corrected: in a Heim the build skill pushes and deploys, because a page is done only when it is live. |
| Halt on a dirty tree or the wrong branch | Kept. |
| Plan approval before implementing | Becomes the approved spec ([approved-spec-before-build](../heim/guardrails/approved-spec-before-build.md)). For a page with an approved spec, the plan is Mimir's own and needs no second yes. |
| Never weaken an assertion; never change product code to pass a test | Kept, word for word. |
| Halt for an extra dependency or a new test harness | Corrected as today: write it in the platform requirements and go on ([document-before-development](../heim/guardrails/document-before-development.md)). |
| Blocked after five review loops | Corrected to Heim's two: blocked after the same check fails twice. |

### What governance should see

- **bmad-eval is not taken.** It runs the coding agents with their permission checks turned off (`--dangerously-skip-permissions`, `--dangerously-bypass-approvals-and-sandbox`). A Heim never does that.
- **The router's setup** fetches from GitHub, runs `npx skills add`, checks for updates every 24 hours and asks for a star on GitHub. None of it is taken.

## The name

"BMad" and every spelling of it are trademarks, and the MIT licence does not cover them. Copying and renaming is allowed, and so is a truthful line saying where something comes from. The skills are therefore renamed without the prefix (`bmad/build-loop`, `bmad/code-review-panel`, `bmad/e2e-tests`, `bmad/project-context`). The source folder keeps the name `bmad` as attribution, LICENSE is kept beside each skill, and nothing calls itself BMad.

## Order of work, as built

1. `render` in source-import, with tests. The renderer comes first, because without it nothing in BMad 7 can be taken.
2. The recipe rewritten for v7.2.1: the four skills and codebase recon, rendered and corrected. LICENSE goes beside each. The 6.x workflows go out with the update.
3. The build skill switches from dev-story and document-project to the new skills, and Mimir gets them through `give`.
4. capability-lint, rule-check, and a heim-sync dry run into a Heim that wakes Mimir. After that, an export to HeimAI and a sync, on the person's yes.

## Questions for the person

1. Answered: Mimir's four skills now ("[Ja, bygg det]{lang=sv}"); the codebase recon and Saga's three later.
2. Should Clio (a creative director: talks, essays, scripts in the person's voice) and Nadia (a founder advisor: pitch, numbers, investor pipeline) be analysed as their own imports later? They are the two BMad roles with no counterpart in Heim.
