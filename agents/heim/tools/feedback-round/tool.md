---
tool: feedback-round
used_by: [freya, saga, mimir, idun]
skills: [feedback-anything, usertest-anything]
needs: Python 3.10+
version: 0.1.0
---

# feedback-round

Writes a feedback round as a sub-process of the process it concerns, with one point per finding, so the state of every point lives in one place and the glass shows it ([Feedback Anything](../../skills/feedback-anything/SKILL.md#where-the-points-go)). The detail behind the points stays in the round document, written by the agent from [the template](../../templates/feedback-round.md); the tool turns its numbered sections into points, keeps the numbering and the History, and closes the round when every point is dealt with. The Heim and its tasks folders are found through the floor plan ([heim-floor](../heim-floor/tool.md)). This is story 5.2 in the [PRD](../../../../../prd/prd.md).

## Commands

```bash
python agents/heim/tools/feedback-round/round.py processes --project walkies
python agents/heim/tools/feedback-round/round.py new --parent projects/walkies/tasks/development.md --round projects/walkies/feedback/2026-11-19-start-page.md
python agents/heim/tools/feedback-round/round.py new --parent … --round … --yes
python agents/heim/tools/feedback-round/round.py list projects/walkies/tasks/development/feedback-2026-11-19-the-start-page.md
python agents/heim/tools/feedback-round/round.py set <sub-process> 2 --status done --note "checked in the browser"
python agents/heim/tools/feedback-round/round.py add <sub-process> --text "The footer link to the terms is missing" --weight low
```

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/feedback-round/round.py`. `--heim <folder>` names the Heim when the command runs outside it.

**`processes`** lists the process files the round could go under, for the frame line: the Heim's tasks folder (`tasks:` in the floor plan, a folder or globs; default `tasks/`, or `.heimai/tasks/` in `heimai.yaml`) and every project's own `tasks/`, with each process's title, field and owner. `inbox.md` and `field.md` are not processes. `--project` lists one project's; `--json` gives data.

**`new --parent <process.md> --round <round.md>`** reads the round document's front matter (`title`, `date`) and its numbered sections (`## 1. Title`, with `**Weight:**`), and shows the sub-process it would write. With `--yes` it writes:

- the sub-process `<parent's folder>/<parent's name>/feedback-<date>-<slug>.md`, so its path in `tasks/` shows the tree: a title, `Field:` (the parent's) and `Owner:` (`--owner`, default Freya), a line linking the round, `## Points` with one row per section (the title linked to its section in the round, the weight, `next`, `open`), `## History` with the opening, and a `## Script` the runner reads (`prepare: '7d'`, and `due:` when `--due` is given);
- one row in the parent's `## History` linking the round's sub-process, fitted to the parent's columns (a History is added before `## Script` if the parent has none).

It refuses a parent that is not a `.md` process in a `tasks/` folder of the Heim, a round document without numbered sections, a `--due` that is not a date, and a sub-process that exists: a round is never overwritten.

**`add <sub-process> --text …`** appends a point with the next number (`--link` to its detail, `--weight High|Medium|Low`) and a History row. **`set <sub-process> <n> --status open|done|skipped`** changes point `n` (counted from 1 in the table), optionally its `--when`, and writes a History row with `--note`. When every point is done or skipped, the round is closed: it says so and adds a row to the parent's History. **`list <sub-process>`** prints the points with their number, status and weight, and the counts; `--json` gives data.

`add` and `set` work inside a round the person has already said yes to, so they need no `--yes`. The format is HeimAI's `docs/reference/process-files.md`, and the runner reads the sub-process like any other process (tried with `heim-run.mjs --dry` on a scratch Heim).

## Exit codes

0 done (also `new` without `--yes`, which only shows), 1 refused, 2 no Heim, or a file that cannot be read or written.
