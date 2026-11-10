---
title: Process files
description: The format of a process file, which the runner reads to build a Heim's timeline
---

A process is something with a direction that goes on: an inspection, an invoice, a job application. Each process is one markdown file in the Heim's `tasks/` folder, in the folder of the field it belongs to (`tasks/car/inspection.md`). The runner reads these files and builds the timeline the glass shows.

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
| `## Steps` | What is done, in order. For the person; the runner does not read it |
| `## Points` | A table with a `When` and a `Status` column. Status is `open`, `done`, `skipped` or `missed` |
| `## History` | A table the runner adds rows to. Write in it by hand too |
| `## Script` | A `js` block that exports the settings below. A file without a script is not run |

`inbox.md` and `field.md` are not processes, and the runner skips them.

## Script settings

| Setting | What it does |
|---|---|
| `due` | The date the process must be done by, `YYYY-MM-DD` |
| `after` | Another process that must be done first, as its path under `tasks/` without `.md` |
| `prepare` | How long before `due` it shows as upcoming, such as `30d` |
| `onMissed(p)` | Runs when a point is missed. `p.warn(text)` sets the consequence; `p.skip()` marks it skipped |

The script runs in a sandbox with a 200 ms limit. Only scripts from your own repos are run.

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
| `--by` | Who runs it. `lighthouse` also records the time of the round in `.heim/lighthouse.json` |
| `--today` | Runs as if it were that date, to test what will happen |
| `--dry` | Prints the result without writing anything |

It writes `.heim/timeline.json` only when something besides the time has changed, so git stays quiet.
