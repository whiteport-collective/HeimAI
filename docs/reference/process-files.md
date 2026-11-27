---
title: Process files
description: The format of a process file, which the runner reads to build a Heim's timeline
---

A process is something with a direction that goes on: an inspection, an invoice, a job application. Each process is one markdown file in the Heim's processes folder, in the folder of the field it belongs to (`car/inspection.md`). The runner reads these files and builds the timeline the glass shows.

This page covers a process that happens once. A process that comes back, such as a bill every month or a routine every day, is described in [Recurring processes](recurring-processes.md).

## Where the files lie

The Heim's floor plan says where the processes are and where the runner writes. The runner reads the first of these files it finds:

| Floor plan | Processes folder | The runner's folder |
|---|---|---|
| `.heimai/heimai.yaml` | `.heimai/tasks/` | `.heimai/machine/` |
| `heim.yaml` at the root | `tasks/` | `.heim/` |

In `.heimai/heimai.yaml`, the keys `tasks:` and `machine:` move these folders. Their paths start at the Heim's root:

```yaml
heimai: 2
name: My Heim
tasks: [.heimai/tasks/inbox.md, .heimai/tasks/**/*.md]
machine: .heimai/machine/
```

The processes folder is the first `tasks:` entry that is a folder. Otherwise it is the folder all the entries share, here `.heimai/tasks/`.

## An example

````md
# Inspection
Due by 2027-01-31 · Field: car · Owner: Sam

The car's yearly inspection. It is booked once the steering play is fixed, so it passes the first time.

## Steps
1. Confirm the period
2. Book, after the steering play is fixed
3. Inspection, the protocol saved to the car field

## Points
| Point | When | Status |
|---|---|---|
| Booked | after the steering play is fixed | open |
| Inspected | by 2027-01-31 | open |

## If it is missed
- After 2027-01-31: driving ban until the car is inspected.

## History
| Date | What | Note |
|---|---|---|

## Script
```js
export default {
  due: '2027-01-31',
  after: 'car/steering-play',
  prepare: '30d',
  onMissed: (p) => p.warn('The car has a driving ban until it is inspected'),
};
```
````

## The parts

| Part | What it is |
|---|---|
| `# Title` | The process's name, as the glass shows it |
| The line under the title | `Field:` and `Owner:`, separated by `·` |
| `## Steps` | What is done, in order, as a numbered list. With a `## Log`, each run of the steps is drawn (see below) |
| `## Points` | A table with a `When` and a `Status` column. Status is `open`, `done`, `skipped` or `missed` |
| `## History` | A table the runner adds rows to. Write in it by hand too |
| `## Script` | A `js` block that exports the settings below. A file without a script is not run. A script that sets nothing, `export default {}`, still makes the file a process: one at its own pace, open while it has open points, with no last day |

`inbox.md` and `field.md` are not processes, and the runner skips them.

## Script settings

| Setting | What it does |
|---|---|
| `due` | The date the process must be done by, `YYYY-MM-DD` |
| `after` | Another process that must be done first, as its path in the processes folder without `.md` |
| `prepare` | How long before `due` it shows as upcoming, such as `30d` |
| `onMissed(p)` | Runs when a point is missed. `p.warn(text)` sets the consequence; `p.skip()` marks it skipped |

The script runs in a sandbox with a two-second limit. Only scripts from your own repos are run. A setting the runner cannot use, such as a date that is not `YYYY-MM-DD`, gives the status `script-error` with the reason, never a wrong timeline.

## Steps run one at a time

A plan that is followed step by step, such as a checklist done every morning, keeps a log of the steps done:

```md
## Steps
1. Water
2. Stretch
3. Write the day's three things

## Log
| Time | Run | Step | Note |
|---|---|---|---|
| 2026-11-20 07:02 | 2026-11-20 | 1 | |
| 2026-11-20 07:10 | 2026-11-20 | Stretch | |
```

| Column | What it holds |
|---|---|
| `Time` | When the step was done, `YYYY-MM-DD HH:MM` |
| `Run` | Which run the step belongs to. Empty means the date in `Time` |
| `Step` | The step's number or its exact name |
| `Note` | Anything worth keeping |

The runner draws each run with its steps, each `done` at its time or `open`. The first row for a step counts. A `## Texts` table, `| Run | Step | Text |`, holds what an agent prepared for a step, such as the text to read aloud.

## The status the runner gives

| Status | When |
|---|---|
| `done` | Every point is done or skipped |
| `consequence` | A point was missed and has not been dealt with |
| `overdue` | `due` has passed |
| `blocked` | The process named in `after` is not done |
| `upcoming` | `due` is within the `prepare` window |
| `open` | None of the above |
| `script-error` | The script failed; the error is in the timeline |

## The runner

```text
node heim-run.mjs [--root <heim folder>] [--by watchdog|lighthouse] [--today YYYY-MM-DD] [--dry]
```

| Option | What it does |
|---|---|
| `--root` | The Heim's folder. Default: the current folder |
| `--by` | Who runs it. `lighthouse` also records the time of the round in `lighthouse.json` in the runner's folder |
| `--today` | Runs as if it were that date, to test what will happen |
| `--dry` | Prints the result without writing anything |

It writes `timeline.json` in the runner's folder only when something besides the time has changed, so git stays quiet.

**Heims inside the Heim.** A folder with its own floor plan and processes folder, such as a project, is a Heim of its own. The runner runs it after the outer Heim, the same way, and writes its timeline in that Heim's own runner folder. A `heimai.yaml` in a folder named `.heimai` belongs to the folder above it. A nested Heim with no processes gets no timeline.
