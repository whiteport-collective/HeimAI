---
worker: swedbank-payment
description: "Prepares a list of bills from the Heim in the person's Swedbank, in their own Chrome after their BankID login: adds each payment to a saved recipient, Snarast, moves scheduled bills to Snarast, and stops at Att godkänna for the person to sign. It never approves. After they sign, it writes the registered rows in the threads. Ivonne orders it when the person sits down to pay."
model: sonnet
effort: high
skills: []
tools: [swedbank, read, write, shell]
test: "The list's payments to saved recipients lie under Att godkänna as planned, a new recipient is left and named, nothing is approved, and after the signing each signed payment has its registered row once. What counts as failing: test.md"
used_by: [ivonne]
needs: "Python 3.10+; Google Chrome on the computer the person sits at, with Claude in Chrome connected and the person there to log in and sign with BankID; a checkout with git of each Heim whose threads the list names"
version: 0.1.0
---

# swedbank-payment

Swedbank Payment is a worker: a specialized domain agent with no why of its own, which any agent may call. It takes a list of bills from the Heim (each with its recipient's bankgiro or plusgiro, the amount and the OCR, always Snarast), prepares them in the person's Swedbank for them to sign, and writes the registered rows into the threads once they have. Ivonne orders it when the person sits down to pay, and gets back what was added, what was left for the person and why, and which rows were written. This is story 5.22 AC5 to AC7 in the [PRD](../../../../../prd/prd.md); it reuses the navigation of [swedbank-status](../swedbank-status/worker.md).

- **What it does:** finds each payment's saved recipient by number, adds the payment Snarast, moves every scheduled bill on a future date to Snarast (a standing transfer keeps its day), and stops at *Att godkänna*. After the person has signed, it writes *Registered in Swedbank, Snarast, signed* in each payment's thread, so the next status run finds it paid.
- **What it never does:** approve. It never presses *Godkänn*, *Skriv under* or *Signera*; the signature is the person's, with BankID (Mårten, 2026-12-06: Ivonne registers, he only signs). It never adds a recipient: a new one is left out and named for the person to add with BankID. It never pays on a date: every bill goes Snarast (the bills rule, Mårten, 2026-12-10).
- **Its order:** the fields are in [order.md](order.md): the list, the thread folders, and whether to move the scheduled bills. The list itself is checked by `payment.py check` before the browser opens: a date, a note over the bank's length, a wrong number or OCR, a bill marked not to pay or already registered is refused.
- **Who does what:** the [swedbank](../../tools/swedbank/tool.md) tool's `payment.py` does what has one right answer: the list's checks, which payment is added and which left (by the bank's saved recipients), which scheduled bills move, whether what waits under *Att godkänna* is the plan, which payments the bank shows signed, and the rows. The model drives the bank's pages and reads them into the readings, as the prompt says, and nothing more.
- **Where it runs:** as a subagent on the computer the person sits at, started by Ivonne, with the person there to log in and to sign (story 5.22 AC8). There is no bank API, so it cannot run alone on the Lighthouse.
- **Its model:** `sonnet`, untried. Typing an amount and an OCR into the right fields and reading them back exactly is worth more than the price step from haiku; try haiku on the next real run with the same list, and keep the cheaper model if `ready` passes the same. The script's part is tested on a made-up Heim (`test_payment.py`); not yet run on a live login: the first is watched, and what differed goes into the tool's tool.md.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [swedbank](../../tools/swedbank/tool.md): `payment.py check`, `plan`, `ready` and `register`, the only commands it runs.
  - The browser through Claude in Chrome: picking the Chrome on this computer, opening pages, `read_page`, and the clicks the prompt lists. Nothing else.
  - `read` and `write`: the order, the list, the readings and the plan, in the system's temp folder.
  - `shell`: to run `payment.py`, nothing else.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
