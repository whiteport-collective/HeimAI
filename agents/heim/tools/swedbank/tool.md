---
tool: swedbank
used_by: [ivonne]
skills: []
tools: [heim/thread]
needs: Python 3.10+ (standard library only); git for the commit
version: 0.2.0
---

# swedbank

The fixed steps of the [swedbank-status](../../workers/swedbank-status/worker.md) and [swedbank-payment](../../workers/swedbank-payment/worker.md) workers. For the status worker (`swedbank.py`): since when to read, matching what the bank showed against the Heim's threads, and writing it down. There is no bank API: the worker reads Swedbank's pages in the person's own Chrome after their BankID login and writes what it saw as a *reading*; this tool does everything after that which has one right answer, and leaves the worker only what must be read. It reads and writes files; it never touches the bank. This is story 5.22 AC1 to AC4 in the [PRD](../../../../../prd/prd.md); the payment worker's part (`payment.py`, AC5 to AC7) is under [Payments](#payments).

## Commands

```bash
python agents/heim/tools/swedbank/swedbank.py since --status tasks/economy/accounts/swedbank-status.md
python agents/heim/tools/swedbank/swedbank.py match /tmp/swedbank-reading.json --threads tasks,../northwind-admin/.heimai/tasks --out /tmp/swedbank-result.json
python agents/heim/tools/swedbank/swedbank.py write /tmp/swedbank-result.json --threads tasks,../northwind-admin/.heimai/tasks --status tasks/economy/accounts/swedbank-status.md --check
python agents/heim/tools/swedbank/swedbank.py write /tmp/swedbank-result.json --threads … --status … --commit
```

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/swedbank/`. The reading and the result hold the person's money: keep them in the system's temp folder, never in a repo.

- **`since --status <file>`** prints the status file's `last_run`, or `no run yet: read the last 30 days`.
- **`match <reading> --threads <folders>`** checks the reading's shape (exit 2 with each field that is wrong), loads every thread under the folders (a `.md` with a `## History` table; `field.md`, `inbox.md` and `queue.md` are not threads), matches, and writes the result (`--out`, else over the reading). It prints the counts (*paid, identified, own, already, anomaly, judge, listed*), one `judge` line per booking left to the worker with its candidates, and each booking skipped as older than `since`.
- **`write <result> --threads <folders> --status <file>`** refuses (exit 1) a result with a judged booking whose `thread` is empty or not a thread, or whose `note` is empty or over 200 characters. With `--check` it stops there and prints the tables; with `--commit` it writes a row in each thread a booking concerns, sets a paid customer invoice's point to `done`, rewrites the status file, and commits only those files, one commit per repo (`swedbank-status: Swedbank read <time>`); it never pushes. A folder that is no git repo is written and named *not committed*.

A thread is named by its repo and its path in it (`alex-heim/tasks/economy/rent.md`); outside a repo by its folder's parent and name. Two folders that would give the same names are refused.

## A bank run: where it runs and who starts it

Story 5.22 AC8. The bank has no API and BankID is the person's alone, so a run is attended: the workers run as subagents on the computer the person sits at, in that computer's Chrome (never the Lighthouse's), and a run costs one login.

1. **Who starts it.** Ivonne, when the person says they sit down for the money ("kör ett svep", a payday, a bill to pay). When no one is there (the weekly round on the Lighthouse, a bill found in the night), the agent does not wait or run: it files a Paperclip issue **handed to the person** ("Sit down for the bank run: <why>") and the round's `notify` tells them on Telegram (paperclip tool.md). They open Ivonne on the computer they sit at and say the issue's number; the run starts there.
2. **The right Chrome.** Each worker lists the connected browsers and takes the one with `onThisComputer: true` (prompt step 2). The Lighthouse's Chrome is never driven for a bank.
3. **One login.** Ivonne orders the status worker with `logout: keep`, then the payment worker (when there is a list) with `login: continue`, which ends with `logout: end`. The person scans one QR. Swedbank ends a session after a few idle minutes: when the tab has ended before the second worker, it stops and says so, and Ivonne starts the pair again, not the second worker alone.
4. **The pair, in this order.** `swedbank-status` first, so the payment list is made from what the bank and the threads show now; then `swedbank-payment`, which stops at *Att godkänna* for the person to sign. A bank other than Swedbank follows the same way: [SEB](#seb).

### SEB

Not built yet, on purpose (AC9): SEB is made the same way, a read-only worker and a tool beside it, once Swedbank's pair has run on a live login and its pattern holds. The first live run is attended and watched, and what differed goes into this file. The navigation SEB needs is already written down by the person's Ivonne (company: Business Arena, `apps.seb.se`, BankID, the QR lives five minutes; private: seb.se → *Internetbanken privat*); it is the source for the SEB worker's prompt. Until then SEB is read by hand as the person's Heim says.

## The reading

What the worker writes from the bank's pages, one file:

```json
{
  "bank": "swedbank",
  "read_at": "2026-12-10T13:30",
  "since": "2026-12-06",
  "profiles": [
    {
      "profile": "Northwind Pottery AB",
      "accounts": [
        {"account": "Företagskonto 1", "number": "8000-1, 900 000 002-2", "booked": -42000, "available": 58000, "credit": 100000,
         "transactions": [
           {"date": "2026-12-07", "text": "RINGO", "amount": -1240, "kind": "payment", "ocr": "528300000011", "message": "", "reference": ""},
           {"date": "2026-12-08", "text": "BG INBETALNING", "amount": 12500, "sender": "Harbor Café", "ocr": "21015"}
         ]}
      ],
      "scheduled": [{"date": "2026-12-30", "recipient": "Ringo", "amount": 915, "ocr": "", "kind": "payment"}],
      "to_approve": [],
      "einvoices": [{"sender": "Ringo", "amount": 1240, "due": "2026-08-31", "ocr": "528300000011"}]
    }
  ]
}
```

- Amounts are numbers in kronor, negative out. Each account needs `account`, `booked` and `available`; `credit` is the credit line when the account runs on one.
- Each booking needs `date` (the booking date), `text` and `amount`; a payment out has `kind`: `payment`, `transfer`, `autogiro`, `card`, `fee` or `other`. Only `payment` and `transfer` are matched as bills; the others are matched when a registered row fits, and otherwise only listed. `ocr`, `message`, `sender` and `reference` come from the booking's *Transaktionsinformation* and, for a bankgiro deposit, *Batchbokade inbetalningar*.
- `scheduled`, `to_approve` and `einvoices` are lists, empty when the page shows none; a standing transfer has `kind: standing` and keeps its day.

## The matching

What the script decides, in this order, for each booking since `since`:

| Booking | Becomes | When |
|---|---|---|
| out | **anomaly, paid twice?** | its OCR is one a thread marks *Not to pay: … (<amount> kr, OCR <number>)*; without an OCR, the same amount in a thread whose name fits |
| out | **paid** | one thread has a registered row of the same amount from up to 45 days before (a row whose What or Source says *registered*, not yet closed by a later *Paid* row of the same amount); with several, the OCR in the thread, then the recipient's name (the thread's title, file name, bankgiro or plusgiro) decides |
| out, in | **already** | a thread already has a *Paid* or *Came in* row of that amount on the booking day (or *booked <day>*), written by hand or by an earlier run |
| in | **own** | another account in the reading has the same amount out within a day: a transfer between the person's own accounts |
| in | **identified** | a number in its text, message, OCR or reference is a customer invoice's number (`<number>-<customer>-….md`), or that number and a check digit |
| in | **anomaly, invoice without a thread** | its message names an invoice (`Nr 2103`, `faktura 2103`) that has no thread |
| out (card, autogiro, fee, other) | **listed** | nothing fits: shown in the table, not an anomaly |
| out (payment, transfer), in | **judge** | nothing above fits, or several threads do: the worker sets `thread` (or `none`) and `note`, and `already: true` when the thread records it in other words |

A judged payment out with `thread: none` is the anomaly *payment out on no thread*. A scheduled payment or one to approve is tied to a thread by an open registered row of its amount and the recipient's name; one dated after `read_at` that is not standing is the anomaly *bill on a future date* (every bill goes Snarast: the bills rule of 2026-12-10). An e-invoice whose OCR a thread marks not to pay is the anomaly *e-invoice marked not to pay, still listed*; one whose OCR is in a thread is *known*; the rest are *new*, with the thread whose name fits.

## The rows it writes

In the thread's own History table, by its header (`Date | What | Amount | Source | …`, or `Date | What | Note` with the amount in What), after its last row:

- paid: `Paid: shows on the account (booked <day>), <profile> · <account>[, OCR <ocr>]`
- paid twice: `Paid twice? A payment out (booked <day>), <profile> · <account>, carries OCR <ocr> of an e-invoice the thread marks not to pay; check, and ask for it back`
- an invoice paid: `Paid: <amount> in from <sender> (booked <day>), <profile> · <account>`, and its `Paid: …` point set to `done` when the amounts are the same
- judged: `Paid: drawn from the account (booked <day>), …: <note>` or `Came in (booked <day>), …: <note>`

The Source (or Note) is `Swedbank, read <day> by swedbank-status`. Nothing else in a thread is changed.

## The status file

The order's `status` path, rewritten whole at each run, for the glass to show: front matter `bank`, `last_run` (the next run reads from it), `since` and `read_by`; then one section per account with the booked and available balance (the credit spelled out) and a table of its bookings (*Date, Text, Amount, Thread, What*); *Waiting* (scheduled, to approve, e-invoices); and *Anomalies*. `write` prints the same tables: they are the worker's report.

## Tested

`python -m unittest test_swedbank` runs the made-up sweep in [testdata/](testdata/) (the worker's [examples](../../workers/swedbank-status/references/examples.md)): the answer key, the waiting list, a reading not in the shape refused, an unjudged result refused, the rows, the point and the status file written and committed, and a second run that writes nothing.

Tried 2026-12-15 on a copy of a real Heim's threads, with that day's bookings rebuilt from notes as the reading: every bill registered earlier came out paid, payments the threads mark not to pay came out *paid twice?*, the bills on a future date were found (a standing transfer left alone), and the deposits were matched or left to judge. Run again, it wrote nothing. Not yet run on a live login: the first is watched, and what differed goes here.

## Payments

`payment.py` is the [swedbank-payment](../../workers/swedbank-payment/worker.md) worker's fixed steps. The worker prepares bills in the person's own Chrome and **never approves**: the person signs with BankID. The script reuses `swedbank.py`'s threads, rows and commit.

```bash
python agents/heim/tools/swedbank/payment.py check /tmp/swedbank-list.json --threads tasks,../northwind-admin/.heimai/tasks
python agents/heim/tools/swedbank/payment.py plan /tmp/swedbank-list.json --bank /tmp/swedbank-bank-before.json --threads … [--move no] --out /tmp/swedbank-plan.json
python agents/heim/tools/swedbank/payment.py ready /tmp/swedbank-plan.json --bank /tmp/swedbank-bank-ready.json
python agents/heim/tools/swedbank/payment.py register /tmp/swedbank-plan.json --bank /tmp/swedbank-bank-signed.json --threads … --check
python agents/heim/tools/swedbank/payment.py register … --commit
```

- **`check <list> --threads`** refuses (exit 1, one `refused:` line each) a payment with a `date` other than *Snarast* (the bills rule, 2026-12-10: never a future date), a `note` over 12 characters (Swedbank's *Egen anteckning*: "Hyra januari" passed, "Hyra januari och februari" did not, bank-web 2026-12-10), a bankgiro (7 or 8 digits) or plusgiro (2 to 8) or OCR whose last digit is not its mod 10 check digit, neither OCR nor message, an amount not above 0 or with more than öre, a `thread` that is not a thread, an OCR a thread marks *Not to pay*, a bill its thread already has *registered* and not yet paid, or the same payment twice.
- **`plan <list> --bank <reading> --threads`** checks the list the same way, then decides per payment: `add` when the profile's saved recipients hold its number (the bank's name for it is kept); `leave` when they do not (*new recipient: adding a recipient is the person's own, with BankID*), when the profile was not read, or when the same payment already lies scheduled or under *Att godkänna*. With `--move yes` (the order's `move_scheduled`, the default), every scheduled payment dated after `read_at` that is not `kind: standing` is a `move` to Snarast, tied to its thread as the status run ties it. The last line is always the stop at *Att godkänna*.
- **`ready <plan> --bank <reading>`** checks that every `add` and `move` lies under *Att godkänna*, Snarast (or *Så snart som möjligt*, or today), with its OCR; exit 1 names what is missing or differs. What else lies there is named *there before the run* or *not ours*, and left as it is.
- **`register <plan> --bank <reading> --threads`** finds each `add` and `move` in the reading made after the person said they signed: still under *Att godkänna* is *not signed*; among the scheduled payments or the history is *signed*; neither is *not found*. With `--commit` it writes, only for the signed ones with a thread, `Registered in Swedbank, Snarast, signed, <profile>, OCR <ocr>` (an `add`, which the status run then matches as a registered row) or `Moved to Snarast in Swedbank and signed (was <date>), <profile>` (a `move`, whose own registered row stays open), with the Source `Swedbank, registered <day> by swedbank-payment`, and commits only those threads, one commit per repo; it never pushes. A row already written is not written again.

### The payment list

What the ordering agent writes from the Heim, in the system's temp folder:

```json
{"bank": "swedbank", "payments": [
  {"profile": "Northwind Pottery AB", "recipient": "Fibra", "plusgiro": "472 31 01-4", "amount": 610,
   "ocr": "400400000099", "note": "Fibra dec", "thread": "northwind-admin/tasks/business-economy/broadband-fibra.md"}
]}
```

`profile`, `recipient`, `bankgiro` or `plusgiro`, `amount`, `ocr` or `message`, and `thread` (its name as `swedbank.py` gives it) are required; `note` and `date` (only `Snarast`) are not.

### The payment readings

What the worker reads from the bank's pages, the same shape at each of the three points (before adding, at *Att godkänna*, after the signing):

```json
{"bank": "swedbank", "read_at": "2026-12-16T09:00", "profiles": [
  {"profile": "Northwind Pottery AB",
   "recipients": [{"name": "FIBRA AB", "number": "472 31 01-4"}],
   "scheduled": [{"date": "2026-12-30", "recipient": "Ringo", "amount": 915, "kind": "payment"}],
   "to_approve": [{"date": "Snarast", "recipient": "FIBRA AB", "amount": 610, "ocr": "400400000099"}],
   "transactions": []}
]}
```

Every list is empty when the page shows none; `recipients` is needed only before adding. A row on the page is a planned payment when the amount is the same and the OCR (when both have one), else the number, else the recipient's name (as the list or the bank names it) is.

Tested by `python -m unittest test_payment` on [testdata/payment/](testdata/payment/), the worker's [examples](../../workers/swedbank-payment/references/examples.md): a list with a saved and a new recipient, the refusals, the plan, `ready`, the rows after a partial signing, a second `register` that writes nothing, the status run finding the payments paid, and the prompt's clicks never including an approval. Not yet run on a live login.

## Exit codes

0 done, 1 `write` refused the result (and for `payment.py`: `check` or `plan` refused the list, `ready` found the plan not ready), 2 on an error (a reading not in the shape, a thread folder missing, two folders with the same names).
