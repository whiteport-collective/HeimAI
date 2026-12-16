# Import report: BMad, the development workflow Mimir builds with

2026-11-19, https://github.com/bmad-code-org/BMAD-METHOD at `c748f0f`

## Taken

| From | To | Files | KB |
|---|---|---|---|
| `src/modules/bmm/workflows/4-implementation/dev-story` | `skills/dev-story` | 3 | 27 |
| `LICENSE` | `skills/dev-story` | 1 | 1 |
| `src/modules/bmm/workflows/document-project` | `skills/document-project` | 13 | 104 |
| `LICENSE` | `skills/document-project` | 1 | 1 |

## Not taken

- `src/modules/bmm/agents/dev.agent.yaml`: BMad's developer persona (Amelia); Mimir's persona replaces it, and its working rules are in dev-story itself
- `4-implementation/create-story, sprint-planning, sprint-status, retrospective, correct-course`: the story and the sprint are replaced by the page's approved spec and the development process in tasks/
- `1-analysis, 2-plan-workflows, 3-solutioning (brief, PRD, architecture, UX, epics)`: Saga writes the brief and the platform requirements and Freya the scenarios and specs; there is no PRD (question 1)
- `generate-project-context`: the platform requirements and the codebase analysis in 08-development/ hold what project-context.md would
- `src/core/tasks/workflow.xml`: BMad's workflow engine; in a Heim the steps are read in order, as the first correction says
- `testarch, bmad-quick-flow, workflow-status, excalidraw-diagrams, the other modules (bmb, bmgd, cis, wds)`: not part of building a page; workflow-status is replaced by the development process
- `installers, docs, website, samples, test, tools`: BMad's own installers, documentation and tests; heim-sync puts the pointers in place instead

## Applied

- corrected `skills/dev-story/workflow.yaml`: there is no _bmad/bmm/config.yaml in a Heim; the values come from the Heim and the project
- corrected `skills/dev-story/workflow.yaml`: the workflow lies in the Heim's agents/bmad/, not in an installed _bmad folder
- corrected `skills/dev-story/workflow.yaml`: the story is the page's approved spec, the sprint is the development process, and the project context is the platform requirements and the codebase analysis
- corrected `skills/dev-story/instructions.xml`: no _bmad engine in a Heim; the page, its spec and the development process replace the story and the sprint
- corrected `skills/dev-story/instructions.xml`: the spec is the approved contract; Mimir records his work beside it, never in it
- corrected `skills/dev-story/instructions.xml`: Mimir works page by page from the development process, not from a sprint backlog
- corrected `skills/dev-story/instructions.xml`: a Heim spec has no BMad story sections; this maps the spec onto them
- corrected `skills/dev-story/instructions.xml`: the process points are built, tested, live and verified; there is no in-progress status
- corrected `skills/dev-story/instructions.xml`: in a Heim a new choice is documented and the work goes on; it does not wait for a yes
- corrected `skills/dev-story/instructions.xml`: Heim blocks after two failures and keeps the other pages moving
- corrected `skills/dev-story/instructions.xml`: the points in the development process replace the review status
- corrected `skills/dev-story/instructions.xml`: in a Heim a page is done when it is verified live (agents/heim/guardrails/done-means-live.md); code-review is not imported
- corrected `skills/dev-story/instructions.xml`: TEA is not imported; the spec's states are what the tests must cover
- corrected `skills/dev-story/checklist.md`: the development process replaces the story Status
- corrected `skills/dev-story/checklist.md`: the development process replaces sprint-status.yaml
- corrected `skills/document-project/workflow.yaml`: the analysis is part of what Mimir builds from, so it lands in the project's 08-development/ (decision 26)
- corrected `skills/document-project/workflow.yaml`: the workflow lies in the Heim's agents/bmad/
- corrected `skills/document-project/instructions.md`: no _bmad engine or installed folder in a Heim
- corrected `skills/document-project/instructions.md`: the workflow lies in the Heim's agents/bmad/
- corrected `skills/document-project/instructions.md`: BMad's workflow-status is not imported; the development process replaces it
- corrected `skills/document-project/instructions.md`: workflow-init is not imported
- corrected `skills/document-project/workflows/full-scan.yaml`: upstream points the sub-workflow at the bmb module's config by mistake; in a Heim it inherits from document-project
- corrected `skills/document-project/workflows/deep-dive.yaml`: upstream points the sub-workflow at the bmb module's config by mistake; in a Heim it inherits from document-project
- corrected `skills/document-project/workflows/full-scan-instructions.md`: the Heim path, and the rule from the tech audit's review that a codebase scan never reads secrets
- corrected `skills/document-project/workflows/deep-dive-instructions.md`: the Heim path, and secrets are never read
- corrected `skills/document-project/workflows/deep-dive-instructions.md`: upstream's installed_path for the deep dive is the workflows/ folder, so templates/ under it does not exist; deep-dive.yaml names the template
- corrected `skills/document-project/workflows/full-scan-instructions.md`: no PRD in a Heim (skill review, question 1)
- corrected `skills/document-project/workflows/full-scan-instructions.md`: no PRD in a Heim
- corrected `skills/document-project/workflows/full-scan-instructions.md`: no PRD in a Heim
- corrected `skills/document-project/checklist.md`: no PRD in a Heim; the analysis is read by the build
- corrected `skills/document-project/checklist.md`: no PRD in a Heim

## For the person

- **Question:** Should BMad's code-review workflow be taken too? BMad recommends a clean-context review by another model after each story. In a Heim the page is checked by test-run, browser-check and live-check; a code review would be one more check before "tested". (it is the one implementation workflow left out that adds a check rather than a status)
- **Question:** The recipe is pinned at v6.0.0-alpha.22 (2026-01-01), the version checked out on this computer. Should the first run take it as is, or update to the current upstream first? Upstream has released since, and an update may have moved the workflow folders (the anchors above then go to the report). (decides which BMad the first Heims build with)
- **Question:** dev-story writes tests first (red, green, refactor) for every task. For a WordPress or Joomla theme or a small static site, unit tests often make little sense. Should tests be required there, or does "tested" rest on browser-check and the page checks when the project has no test runner? (decides whether Mimir adds a test setup to client sites that have none)

## Flags for governance

- No scripts: every file taken is instructions, checklists, templates or YAML; nothing calls the network or starts a process by itself.
- document-project reads the whole codebase; its documentation-requirements.csv lists `.env*` among the config files, which the correction above forbids. Check the generated analysis for values before it is committed.
- source-import keeps .xml and .csv line endings as they come; on Windows checkouts instructions.xml has CRLF and the inserted Heim lines LF. Adding .xml and .csv to TEXT_EXT in source_import.py would normalise them.
