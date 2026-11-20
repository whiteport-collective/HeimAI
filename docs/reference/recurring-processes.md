---
title: Recurring processes
description: Bills, loans, credits, income and daily routines, laid out on the timeline by the runner
---

Some processes come back: a bill every month, a loan drawn on the same day, a lodger's rent, a morning routine. Such a process is a [process file](process-files.md) whose script says `every`. The runner lays out its points ahead of time, so the glass shows what is coming without anyone writing each date.

| `every` | What it is |
|---|---|
| `'month'`, `'quarter'`, `'year'`, `'2 months'` | Money that comes back: a bill, a draw, a card charge, a credit or an income |
| `'day'`, `'day 07:00'` | A daily routine |

Any other value gives the status `script-error` with the reason.

## Money that comes back

````md
# Electricity
Field: home · Owner: Sam

## History
| Date | What | Amount |
|---|---|---|
| 2026-10-30 | Paid | 812 |

## Script
```js
export default {
  every: 'month',
  kind: 'invoice',
  arrives: 15,
  on: 'last',
  amount: 800,
  account: 'Household',
  pay: { bg: '123-4567', ocr: '99887766' },
};
```
````

The runner lays out the points a year ahead. Which points depends on `kind`:

| `kind` | Points each period |
|---|---|
| `invoice` (the default) | `Invoice arrives` on the `arrives` day, if set, and `Due` on the `on` day |
| `draw` | Money is drawn from an account on a set day: the day before, a point says how much must be on which account, then `Drawn` |
| `card` | `Charged` to a card on a set day. No money is needed on an account first |
| `credit` | Like an invoice, plus the interest worked out from `balance` and `rate`, so it is never hidden. A credit with no payment gets `Interest added` instead of `Due` |
| `income` | `Expected`: money that should come in, such as rent from a lodger |

A date that falls on a Saturday or Sunday moves to the Monday, since banks draw and register on bank days. Income stays on the day the contract says.

**Script settings**

| Setting | What it does |
|---|---|
| `every` | How often: `'month'`, `'quarter'`, `'year'` or `'N months'` |
| `months` | Which months, for a quarterly or yearly process, such as `[3, 6, 9, 12]` |
| `on` | The day it is drawn or due, `1` to `31`, or `'last'`. Default: `'last'` |
| `arrives` | The day the invoice comes. For an `invoice`, a day after `on` means the month before |
| `amount` | The amount each period, a number |
| `changes` | An amount that holds from a date on: `[{ from: '2027-01-01', amount: 850 }]` |
| `account` | The account the money goes from or to |
| `pay` | How to pay, such as `{ bg: '123-4567', ocr: '99887766' }` |
| `balance` | A credit's debt today |
| `rate` | A credit's interest, percent per year |
| `payment` | What is paid each period on a credit. Default: `amount` |
| `until` | The last date, `YYYY-MM-DD` |
| `dates` | Fixed dates to show, such as a renewal: `[{ date: '2027-03-01', name: 'Renewal', amount: 0 }]` |
| `priority` | Which to pay first when money is short, `1` first |
| `prepare` | How many days before the next point it shows as upcoming. Default: `7` |
| `since` | Income only: the first date it was due |
| `checked` | Income only: the bank statements have been read through this date |

**When a point counts as done.** A past point is `done` when the history has a row within 12 days of it, or a row that says `Done in the glass` and names the point's date. Otherwise it is `unconfirmed`, not missed, since the bank statements may not reach that far yet.

**Income.** The runner lays out an income from `since`, at most a year back, so a month that never came stays visible. Everything that came in pays the oldest month first, so a late or partial payment counts where it belongs. A month that is still unpaid on or before `checked` is `missed`. The sum missing is a consequence of the process until it is paid or marked done.

**A credit's way to zero.** For a credit, the runner also works out the balance after each period, with the interest and the payment, until the debt is paid or ten years have passed. The glass draws that curve and the date the credit is paid off.

**The history's columns.** Besides `Date` and `What`, the runner reads these when they are there:

| Column | What it holds |
|---|---|
| `Amount` | What was paid or came in |
| `Receipt` | The receipt behind the row, as a link. Only the word `missing` says it is missing; an empty cell says nothing |
| `Mail` | The mail behind the row, as `[summary](link)` |

**Open invoices.** When each invoice has its own amount and OCR number, list the unpaid ones, and remove a row when it is paid:

```md
## Open invoices
| Invoice | Amount | OCR | Due | Mail |
|---|---|---|---|---|
| 2026-11 | 812 | 99887766 | 2026-11-30 | |
```

**What must be on each account.** The timeline sums, per account, every `Drawn` and `Due` point with an amount in the next 45 days that is not done.

## Daily routines

````md
# Morning check
Field: health · Owner: Sam

## History
| Date | Status | Mood | Energy | Note |
|---|---|---|---|---|
| 2026-11-19 | done | 4 | 3 | |

## Script
```js
export default {
  every: 'day 07:00',
  measure: { mood: [1, 5], energy: [1, 5] },
};
```
````

A routine has a point every day. The history has one row per day: `Date`, `Status`, one column per measure, and `Note`.

| Setting | What it does |
|---|---|
| `every` | `'day'`, or `'day HH:MM'` for a time of day |
| `measure` | The values noted each day, each with its range, such as `{ mood: [1, 5] }` |
| `measuredIn` | With `## Steps`: the number of the step where the values are noted. Default: the last step |
| `since` | The first day. Default: the first history row, or today |
| `onMissed(p)` | Runs when a day is missed. `p.warn(text)` raises a consequence; without it a missed day is quiet |

A day that passes without a row gets one row with the status `skipped`, written once, at most 60 days back. The timeline shows the last 90 days and the next 7, and for the last 7 and 30 days how many days were done and each measure's average. Today counts once it is done.

With `## Steps` and a `## Log` (see [Process files](process-files.md)), each day is a run of the steps.

:::caution[Health data]
Mood, energy and other health values belong only in a private Heim.
:::
