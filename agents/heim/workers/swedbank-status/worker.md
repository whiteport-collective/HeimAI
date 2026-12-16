---
worker: swedbank-status
description: "Reads the person's Swedbank, every profile, in their own Chrome after their BankID login, and writes into the Heim what it saw: the balances, each booking matched against the threads (a registered payment becomes paid), every deposit identified, what waits, and the anomalies. Read only: it never changes anything in the bank. Ivonne orders it, at an economy sweep."
model: sonnet
effort: high
skills: []
tools: [swedbank, read, write, shell]
test: "The answer key in references/examples.md comes out whole: the paid rows, the deposits, the anomalies and the waiting list, nothing written twice and nothing clicked that changes the bank. What counts as failing: test.md"
used_by: [ivonne]
needs: "Python 3.10+; Google Chrome on the computer the person sits at, with Claude in Chrome connected and the person there to log in with BankID; a checkout with git of each Heim whose threads it matches"
version: 0.1.0
---

# swedbank-status

Swedbank Status is a worker: a specialized domain agent with no why of its own, which any agent may call. It reads the person's Swedbank, each profile (Privat and each company), after they have logged in with BankID in their own Chrome, and writes into the Heim what the bank shows: the balances, each booking since the last run matched against the threads, every deposit identified, the scheduled payments, those waiting under *Granska och godkänn*, the e-invoices, and the anomalies. Ivonne orders it at an economy sweep and gets back one table per account and the anomalies to act on. This is story 5.22 AC1 to AC4 in the [PRD](../../../../../prd/prd.md); the sweep it replaces is Ivonne's by hand of 2026-12-10.

- **What it does:** per profile, the booked and available balance (the credit spelled out); every booking since the last run, where a payment out that a thread has as *registered* becomes *paid* by itself (a row in that thread), a deposit is named (an invoice by its number, a transfer between the person's own accounts, else by reading it), and what fits nothing is an anomaly; the bills on a future date; the e-invoices, new or marked not to pay. It writes the thread rows and the status file, and commits only those.
- **What it never does:** click anything that changes the bank. It opens pages, tabs and a booking's details, and nothing else: never *Godkänn*, *Skriv under*, *Ändra*, *Ta bort*, *Spara*, *Lägg till*, *Betala* or a field in a form. Moving a bill to *Snarast* and paying are the payment worker's and the person's (AC5 to AC7). It never logs in for the person and never asks for their BankID.
- **Its order:** the fields are in [order.md](order.md): the profiles, the thread folders and the status file. An order that does not fit is refused before it starts (`worker.py check swedbank-status <order>`).
- **Who does what:** the [swedbank](../../tools/swedbank/tool.md) tool's `swedbank.py` does what has one right answer: since when to read, matching a booking to a registered row by amount, date and recipient or OCR, the not-to-pay OCRs, an invoice by its number, an own transfer, a future date, the rows' and the status file's shapes. The model reads the bank's pages into a reading, and judges only what the script leaves: who a deposit is from and what for, a payment out that no registered row fits, several rows that fit one booking.
- **Where it runs:** as a subagent on the computer the person sits at, started by Ivonne, with the person there for the BankID login (story 5.22 AC8). There is no bank API, so it cannot run alone on the Lighthouse. A Paperclip order may ask the person to sit down; the run itself is still on their computer.
- **Its model:** `sonnet`, untried. Reading a bank's tables into exact numbers and judging a deposit are worth more than the price step from haiku; try haiku on the next real run with the same reading, and keep the cheaper model if it gives the same result. The script's part was tried 2026-12-15 on the owner's Heim with the threads as they stood before the sweep of 2026-12-10 and that day's bookings as the reading: all twelve bills registered 6 Dec came out paid, the two double payments and the two not-to-pay e-invoices were flagged, the six bills on a future date found, the four deposits named (two already recorded, one invoice without a thread, one left to judge), and a second run wrote nothing.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [swedbank](../../tools/swedbank/tool.md): `swedbank.py since`, `match` and `write`, the only commands it runs.
  - The browser through Claude in Chrome: picking the Chrome on this computer, opening pages, `read_page`, and the clicks the prompt lists. Nothing else.
  - `read` and `write`: the order, the reading and the result, in the system's temp folder.
  - `shell`: to run `swedbank.py`, nothing else.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
