---
name: bills
source: heim
owner: all
description: "Shows what is due, overdue and coming, together with the money that should come in, checks the balance against it, and hands each bill over copy-paste ready for the person to pay. Use when someone says \"bills\", \"what is due\", \"pay\", \"räkningar\" or \"betala\", or on any finance round."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills bill-overview, bills, pay and pay-bills (2026-12-08, HEI-122), washed of the person's own banks, creditors and amounts
---

# Bills: what is due, what is coming in, and how to pay

Money going out and money that should come in are one view. A missing incoming payment is as urgent as an unpaid invoice: same amount, same consequence, opposite sign. The origin: an expected incoming payment can stay away for weeks unnoticed when only one direction is watched.

## Reads only, or acts

Reading, listing and preparing payment details: free. **Paying, approving or signing: never without the person's yes in the chat, and the person does the final click** (the bank's own sign-in and approval stay theirs). The agent never deletes or moves anything in a bank or a post service.

## The person's own configuration

The facts live in the person's Heim, never in this skill. The Heim's customization of this skill (`agents/heim/customizations/skills/bills/additions.md`) names the file for each slot; the default home is `planning/` for lists and `admin/` for standing facts:

| Slot | What it holds |
|---|---|
| Bills list | open and overdue bills with sender, amount, due date, payment account, reference (OCR), a tag for whose bill it is, and a paid section |
| Incoming list | money that should come in: source, expected day, amount, the day it counts as missing |
| Recurring costs | fixed monthly and yearly costs, which are direct debit and which are manual |
| Balance | where the last known balance of each account is noted |
| Report language | the language the person reads reports in (headings and labels follow it) |
| Calendar | where payment reminders go |

If a slot has no file, say so in one line and create it empty rather than guessing.

## The round

1. **Read** the bills list, the incoming list, the recurring costs, the calendar's payment events and the current week's tasks. Read the incoming list in the same breath as the bills, never as a round of its own: separate routines get forgotten.
2. **Present out and in together, in priority order:** overdue, due within 7 days (with payment details), upcoming, direct debits (no action). Then the incoming list: expected, received, missing.
3. **Incoming entries carry the amount, never the question.** Write "1 234 kr missing from Example Tenant", not "ask Nora about the rent": a question reads as paperwork and gets postponed. Missing for more than five days counts as red, like an overdue bill.
4. **Balance check.** If a balance is noted: total of the manual payments coming, what is left after them, and a flag if it will not cover them. Before suggesting that everything be paid at once, check that the money left covers living until the next income, and offer a smaller extra payment on a credit instead of an empty account.
5. **Recurring costs.** Say the monthly total and the next direct debit. Flag a subscription that looks unused or duplicated.
6. **Offer to pay.** "Pay now? I give you the account, amount and reference to copy."

## Payment details: copy-paste ready

For each bill, exactly this shape, with the labels in the person's report language and each value alone in its own code block so one click copies it:

```
### Example Energy: 1 234 kr  [PRIVATE]
Account:   (the giro or account number)
Amount:    (digits only)
Reference: (OCR or message)
Paid? [y/n]
```

- Order: account, amount, reference. It matches the flow in the bank app.
- Mark every heading with whose bill it is (private or the business) and present them in separate groups, never mixed. Add a VAT comment only on a business invoice: a private bill has no VAT to recover.
- **Payment route:** the route that draws the amount directly and at once comes first (an instant mobile payment), manual entry in the bank second. Avoid a route that delays the payment by days or hands the bill to a third-party payment service. The customization names the person's order.

## Traps

- **A debt-collection claim: verify before paying.** For a bill from a collector (or any sender you do not recognise as the original creditor): warn "Collection claim. Verify that the debt exists before you pay", and have the person check the collector's portal or call. Digital copies go out of date: the debt may already be paid, may have moved to another owner, or may be paid twice. Double-paying a collector is common and hard to recover.
- **A stopped payment is a fire.** A rejected or unapproved payment waiting in the bank turns into a reminder fee and then a collection claim. Never approve an old payment before checking whether the claim has changed owner.
- **A deduction follows the buyer.** An invoice with a tax deduction for home work or household services is paid from the account of the person the deduction is taken against. Never pay it for someone else from your own account: transfer the money to them and let them pay the supplier. The gap between buyer and payer can make the tax authority question the deduction later.
- **Keep whose expense it is apart.** A business bill paid from a private account (or the reverse) becomes a debt between the two and must be booked: flag it when you see it.
- **An overdue e-invoice needs a new date:** open it, clear the past date so it reads "as soon as possible", then add it again. **A new recipient** needs the person's own approval with their bank sign-in; search the saved recipients by giro number first.

## After payment

Ask "Paid? [y/n]" per bill. On a yes: move it from to-pay to paid this month with the date, and update the balance if one is kept. When you registered the payment in the bank yourself and the person only signs, mark it **registered**, never **paid**, until the bank shows it. Pay everything that can be registered at once, each with its due date as payment date, so nothing lies around; name in one line each what cannot be registered yet (a missing reference, a new recipient, an e-invoice that has not arrived).

Commit the lists. End with: "[X] bills paid, [Y] in total. Next due: [date]."
