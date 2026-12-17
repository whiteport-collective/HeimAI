# Import report: BMad, the development workflow Mimir builds with

2026-12-17, https://github.com/bmad-code-org/BMAD-METHOD at `5b9138e`

## Taken

| From | To | Files | KB |
|---|---|---|---|
| `skills/method/bmad-build` | `skills/build-loop` | 15 | 83 |
| `skills/method/bmad-code-review` | `skills/code-review-panel` | 13 | 56 |
| `skills/method/bmad-qa-generate-e2e-tests` | `skills/e2e-tests` | 4 | 9 |
| `skills/method/bmad-project-context` | `skills/project-context` | 4 | 26 |
| `LICENSE` | `skills/build-loop` | 1 | 1 |
| `LICENSE` | `skills/code-review-panel` | 1 | 1 |
| `LICENSE` | `skills/e2e-tests` | 1 | 1 |
| `LICENSE` | `skills/project-context` | 1 | 1 |

## Not taken

- `skills/method/bmad-agent-*, skills/creative, skills/founder, skills/toolsmith/bmad-toolsmith`: the personas (Amelia, Mary, John, Winston, Sally, Sofia, Clio, Nadia, Smithy); each role is already a Heim agent's (analysis.md, layer 1). Clio and Nadia may be analysed as imports of their own later
- `skills/core-tools/bmad, bmad-customize, bmad-facilitate, skills/*/bmod-*`: the router, installer, settings and module records exist to manage _bmad/, which a Heim never has; render replaces them
- `skills/method/bmad-build-auto`: the unattended build; later, as the engine of the develop-now worker with a Paperclip routine (analysis.md, layers 2 and 7)
- `skills/core-tools/bmad-deep-recon`: its codebase mode runs recon_kit.py with uv at every step, so it cannot be rendered away; a later import with its tool. project-context reads and verifies the code meanwhile
- `skills/core-tools/bmad-forge-idea, bmad-brainstorming, bmad-advanced-elicitation`: Saga's work; a second round on Mårten's yes (analysis.md)
- `skills/method/bmad-walkthrough, bmad-retrospective, skills/core-tools/bmad-party-mode, bmad-ingest, bmad-shard-pro, bmad-review`: walkthrough overlaps demo-anything, retrospective needs the ticket tree, ingest overlaps material-reader and meeting-reporter; review's lenses already come with code-review
- `skills/toolsmith/bmad-eval`: runs coding agents with their permission checks turned off; never in a Heim
- `tools, docs, docs-site, evals, tests`: BMad's own tooling, documentation and tests

## Applied

- rendered `skills/build-loop`: 12 templates with the recipe's values, the workflow as SKILL.md
- rendered `skills/code-review-panel`: 10 templates with the recipe's values, the workflow as SKILL.md
- rendered `skills/e2e-tests`: 1 templates with the recipe's values, the workflow as SKILL.md
- front matter `name` set in `skills/build-loop/SKILL.md`
- front matter `description` set in `skills/build-loop/SKILL.md`
- front matter `used_by` set in `skills/build-loop/SKILL.md`
- front matter `version` set in `skills/build-loop/SKILL.md`
- front matter `name` set in `skills/code-review-panel/SKILL.md`
- front matter `description` set in `skills/code-review-panel/SKILL.md`
- front matter `used_by` set in `skills/code-review-panel/SKILL.md`
- front matter `version` set in `skills/code-review-panel/SKILL.md`
- front matter `name` set in `skills/e2e-tests/SKILL.md`
- front matter `description` set in `skills/e2e-tests/SKILL.md`
- front matter `used_by` set in `skills/e2e-tests/SKILL.md`
- front matter `version` set in `skills/e2e-tests/SKILL.md`
- front matter `name` set in `skills/project-context/SKILL.md`
- front matter `description` set in `skills/project-context/SKILL.md`
- front matter `used_by` set in `skills/project-context/SKILL.md`
- front matter `version` set in `skills/project-context/SKILL.md`
- corrected `skills/build-loop/SKILL.md`: the page, its spec and the development process replace BMad's ticket tree, and the build skill owns the points after built
- corrected `skills/build-loop/step-05-present.md`: a page is done only when it is live (agents/heim/guardrails/done-means-live.md); the push belongs to the build skill's points
- corrected `skills/build-loop/step-05-present.md`: in a Heim the build skill decides the next step, not an offer to the person
- corrected `skills/build-loop/step-oneshot.md`: in a Heim the build skill decides the next step, not an offer to the person
- corrected `skills/code-review-panel/SKILL.md`: the page and its spec replace the ticket; the review is one more check before the build skill's point tested
- corrected `skills/e2e-tests/SKILL.md`: the spec's states are what the tests must cover; a new harness is documented before it is used, as every new choice in a Heim
- corrected `skills/project-context/SKILL.md`: no _bmad/ in a Heim; the defaults beside the skill are the values
- corrected `skills/project-context/SKILL.md`: no _bmad/ in a Heim
- corrected `skills/project-context/SKILL.md`: a Heim's own AGENTS.md is Heim's; this skill is for the product repos it builds

## For the person

Nothing.

## Flags for governance

- Rendered at import with jinja2 in its sandbox (agents/heim/tools/source-import/render.py); BMad's own scripts are never run, and no script is taken.
- The skills tell the agent to use subagents for review and implementation, which Claude Code does by itself; nothing calls the network.
