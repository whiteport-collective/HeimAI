---
name: finance-watch
source: heim
owner: all
description: "Watches the money so a silent failure is caught before it becomes debt collection: creditor and debtor watchlists, a bank round with the person signed in, a 30-day payment calendar, cash-flow alerts, a subscription audit, and every sent customer invoice followed until it is paid. Use when someone says \"finance\", \"ekonomi\", \"economy round\", \"is anything on fire with the money\", weekly, or as part of a fire scan."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills financial-watchdog, ekonomikoll and invoice-timeline (2026-12-08, HEI-122), washed of the person's own banks, creditors and customers
---

# Finance watch: catch what stops silently

Payments that stop silently become debt collection. The bank says nothing, so we look ourselves. The origin: a rejected payment can sit in a bank's approval queue for weeks and come back as a collection claim, and a scheduled transfer can fail without a word.

**Reads only.** The person signs in to the bank (the agent never logs in by itself); the agent reads, and the person approves. The agent never approves, deletes or sends anything. Paying and the bill format are in [bills](../bills/SKILL.md).

## The person's own configuration

Facts live in the person's Heim; the Heim's customization of this skill names the files, accounts and report language. Slots (default homes `planning/` and `admin/`):

| Slot | What it holds |
|---|---|
| Creditor watchlist | each recurring bill: creditor, expected day, amount, the mail sender it comes from, payment type (direct debit or manual), the day it counts as missing, and which are high priority |
| Debtor watchlist | money that should come in (see [bills](../bills/SKILL.md)) |
| Account files | one log per bank account, with the running balance |
| Accounts to visit | the bank profiles and accounts the round opens, private and business apart |
| Customer invoices | where each sent invoice lives as a process with its due date |
| Report language | the language the report is written in |

## The creditor watchlist

A known recurring bill that has not appeared in the bills list or been paid by its alert day **must be flagged**. Rank the list by what a miss costs: a high-interest credit first (each missed payment is interest plus a reminder fee), then anything that cuts a service. For an invoice that arrives by mail around a fixed day, search the mailbox in the days before that day, and if it is not there and not in the list, raise a red alert. Do it without fail: the trap is the invoice that should have arrived and did not, because nobody is looking for an absence.

## The bank run: the workers read and prepare

Where a Heim has the [swedbank](../../tools/swedbank/tool.md) tool, the round's Swedbank reading and payment preparing are the workers' (`swedbank-status`, then `swedbank-payment`), not clicks by hand: the person sits down, logs in once with BankID, and the workers read, match against the threads, write the paid rows and prepare each bill for the person to sign. The person asks for it as the tool's *A bank run* says, or the round hands them an issue to sit down. Steps 2 to 4 of the round below are what the status worker's result answers; a bank without a worker (SEB, until built) is read by hand as written there.

## The round

1. **Read** the bills list, recurring costs, the calendar's payment events, the mailbox for "invoice" or "payment" in the latest unread, both watchlists.
2. **Each bank profile**, private and business apart:
   - *Payments waiting for approval:* everything lying there has not gone out. A rejected or stopped one is a **fire**: find out why (usually insufficient funds) and whether the claim has already moved to a collector. Never approve an old payment before that is checked; if the claim changed owner it gets paid twice.
   - *Upcoming transactions:* is the balance enough for what is drawn in the next 10 days? If not, say what bounces first.
   - *E-invoices to pay:* amount, due date, and whether each is in the bills list.
   - *Account history since the last round:* fees, interest, collection or enforcement-authority items; business bills paid from a private account (a debt that must be booked); incoming payments expected on the debtor watchlist.
3. **Loans and credits:** compare each draw with last month. A missing or much smaller draw: open the loan and look for arrears. A business account that must only receive certain income must never be negative (overdraft interest is high).
4. **New transactions:** ask "Any new transactions since last time?", log them in the account file, mark matching bills as paid, ask "What is [item] for [amount]?" for anything unknown, update the balance. If a balance is below the person's safety floor with manual payments due within 14 days: red alert with the shortfall.
5. **Post and receipts:** read new letters as [post-review](../post-review/SKILL.md) says, and go through receipts without documents as [receipt-booking](../receipt-booking/SKILL.md) says.
6. **30-day payment calendar:** date, bill, amount, type; totals for manual and direct debit.
7. **Cash flow:** compare upcoming manual payments with the balance. A shortfall: suggest invoicing a customer, deferring a non-critical payment, or finding other income.
8. **Subscription audit:** flag a service unused for 30 days or duplicated, with its annual cost, against the person's cost goals.

## Customer invoices: every sent invoice until it is paid

Money that should come in is followed like money that goes out. When an invoice is sent, put it on the Heim's timeline as a process with its due date, so the glass warns **before** the due date and the day after it. One process per invoice holds: number, customer, their reference, amount, payment reference, date sent, due date, a point "Paid" and its history.

- **Paid:** seen in the bank file or the bookkeeping system; set the point done, write the date and amount, mark it paid in the system, and move the process to a paid folder at the next month's round.
- **Late:** check the bank first (it may be paid but not imported). Then **draft** a reminder to the customer's contact with number, amount, payment details and due date, and "if it is already paid, disregard this mail". The person sends it. Ten days after the reminder the next step is a call, written as a point for the person.
- **Compare** the bookkeeping system with the Heim each round: every sent or overdue invoice has a process, every open process has an invoice. An invoice migrated from another system that shows as unpaid is checked against the bank first, since older payments may not be matched.
- **Uninvoiced work:** time logged as "to invoice" and not yet invoiced: "You have [X]h uninvoiced for [customer]. Send an invoice?"

## Report

In the person's report language, short: what is on fire, what the person needs to approve, and whether the money lasts the week.

```markdown
## Finance status [date]
**Balance:** X (if known)   **Overdue:** n bills, X   **Next 7 days:** n, X   **Next 30 days:** n, X
**Uninvoiced hours:** Xh ([customer])   **Unnecessary costs:** [flagged]
```

Afterwards: update the bills and incoming lists, write one line per account in the round log (date, balance, number waiting for approval, what was wrong), put stopped payments at the top of the to-do list, and commit.
