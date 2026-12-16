---
name: receipt-booking
source: heim
owner: all
description: "Books a receipt or an expense in the person's bookkeeping system from a photo: reads it, asks who paid, proposes the accounts, shows a dry run and books only on a yes; and writes a substitute voucher for bank rows whose receipt cannot be found. Use when someone says \"book this\", \"receipt\", \"kvitto\", \"utlägg\", \"expense\", sends a photo of a receipt, or when a receipt hunt ends without a receipt."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills kvitto and bokforingsorder (2026-12-08, HEI-122), washed of the person's own company, accounts and archive
---

# Receipt booking: from a photo to a voucher

The agent needs only what is on the receipt. The person takes a photo and sends it in the chat; the agent reads it and proposes the accounts, and **the person approves**. Never approve or book without a yes in the chat. Works the same on the phone and the computer when the bookkeeping system's connector is reachable from both.

## The person's own configuration

The Heim's customization of this skill (`agents/heim/customizations/skills/receipt-booking/additions.md`) names: the company (and its id in the bookkeeping system), the accounts for the usual cases, which cards and bank accounts belong to the company, the receipt log, the archive folder and naming, the rule and tool for substitute vouchers, and the report language.

| Slot | What it holds |
|---|---|
| Company and id | which books; **send the company id on every call**, since the system's default company is the wrong one |
| Account habits | the accounts the company already uses per kind of cost (telephony, insurance, software, entertainment) |
| Receipt log | one line per receipt: date, supplier, amount, VAT, private or company, account, voucher number or "waiting" |
| Archive | where receipt images are kept, one folder per month |

If the system's tools are not reachable in this session, say so in one line, read the receipt anyway, write the log line with "waiting", and book it at the computer.

## Flow

1. **Read the receipt:** date, supplier, total, VAT per rate, currency, what was bought. Show it on one line and let the person correct it. If something cannot be read, ask; do not guess.
2. **Who paid?** The one question that must always be asked, unless it was already answered.
   - *The person's private card or account (an expense claim):* create the expense claim in the system, so the liability to the owner is booked on the owner's liability account. Do not force another account as the liability line if the system rejects it; ask the customization.
   - *The company's card or account:* book once the bank transaction is in the system; save the details so the transaction is categorized with them.
   - *An invoice to be paid later:* save the details; the supplier invoice is registered at the computer.
3. **Account and VAT.** Compare with how the company booked the same supplier before (the system's category suggestion). If the account is uncertain, say so and give two alternatives; never guess silently. Software and services from abroad: check whether reverse charge applies, and never for travel, hotels or food. Entertainment and food: ask about the purpose and who took part before booking.
4. **Dry run first.** Show the voucher in a short table: date, account, debit, credit, text. On a yes: stage, then approve.
5. **Write it down.** One line in the receipt log. An expense increases the company's liability to the person: say the new total if it can be read.
6. **Documentation afterwards** (at the finance round): go through the log lines with no attached image, get the photos from the person, save them in the month folder named `<date>_<Supplier>_<amount>kr.jpg`, upload them with the company id and attach them to the voucher. Write via the storage's folder, not via an API.

## Substitute voucher (when the receipt is missing)

Every row on the company's account needs supporting documentation. When the original cannot be obtained (the supplier sends no receipts, someone else bought, the app keeps them locally) **and the information is good**, write a voucher of our own instead of letting the row wait. The local bookkeeping rules decide whether this is allowed and in what form; the customization names the rule and the tool that produces the form.

- **Good information** means we know what was bought, from whom, the amount, the date and the payment method: the bank row gives amount, date and card; emails, order confirmations and the person's own words give the rest.
- **Not** when we do not know what the row was: ask the person first. Better a question than an invented business transaction. **Not** for incoming payments, fees documented on the bank statement, or rows waiting for a receipt that is coming today.
- **Every field true and traceable.** Counterparty, what and why come from the bank row, emails or the person's words; unknown is written as unknown. Say concretely why the original is missing: where we looked and what we found.
- **VAT:** no input VAT without a receipt. A foreign supplier: "no domestic VAT", with the reverse-charge question for the auditor in a footnote.
- **The account coding is a proposal** the accountant can change. One page, the same form every time, from the tool's template, never hand-written. The order is unsigned until the person signs; that does not stop it from being attached. If the receipt is found later, it replaces the order.
- **Flow:** collect the rows in a file, run the tool (PDF, storage, upload, staged attachments), approve the attachments one per row, mark the rows in the list of bank rows without receipt, and show the person which rows got an order and which need an answer.
