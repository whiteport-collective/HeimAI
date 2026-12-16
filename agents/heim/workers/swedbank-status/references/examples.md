---
lang: en
---
# Swedbank Status: examples

Made-up orders and what [Swedbank Status](../worker.md) did. They are the test's answer key: given the reading and the threads, the files it must leave. Everything is invented (Sam Lind and his company Northwind Pottery AB), shaped like the owner's own sweep of 2026-12-10. The files lie in the swedbank tool's [testdata/](../../../tools/swedbank/testdata/), and its tests run the fixed steps on them (`python -m unittest test_swedbank`).

## An economy sweep: twelve bookings, a double payment, an unknown deposit

**The order:**

```yaml
order:
  profiles: all
  threads: home/tasks, company/tasks
  status: home/tasks/economy/swedbank-status.md
```

**What it had,** on 2026-12-10 at 13:30, after Sam logged in with BankID:

- **The threads:** on 2026-12-06 Sam registered his credit card (4 500 kr), the vehicle tax (2 990 kr) and the electricity (1 720 kr, for 28 Dec) from the private account; from the company the mobile (Ringo, 790 kr, and December's 915 kr for 30 Dec), the broadband (Fibra, 634 kr) and a loan repayment to himself (10 000 kr). The mobile's thread says *Not to pay: the e-invoice of 2026-08-31 (1 240 kr, OCR 528300000011)*. Invoice 2101 to Harbor Café (12 500 kr, OCR 21015) waits for its money. The tax account's thread notes 11 400 kr back on the final tax.
- **The bank** ([reading.json](../../../tools/swedbank/testdata/reading.json)): the history since 2026-12-06 on both accounts, the scheduled payments, and two e-invoices to pay: Ringo's old 1 240 kr and Fibra's new 610 kr.

**What it did:**

1. `swedbank.py since`: no run yet, so it read from the order's start (`since: 2026-12-06`); the lunch of 2026-12-04 the page also showed was skipped as older.
2. `swedbank.py match`: *paid 5, identified 1, own 1, anomaly 2, judge 3, listed 1*.

| Booking | Status | Why |
|---|---|---|
| Privat, NORDKREDIT −4 500 kr | paid, credit card | the registered row, by amount, date and recipient |
| Privat, TRANSPORTSTYRELSEN −2 990 kr | paid, vehicle tax | the registered row, by amount and date |
| Privat, NORTHWIND POTTERY AB +10 000 kr | own transfer | the company's −10 000 kr the same day |
| Privat, ICA −212,50 kr | listed | a card purchase: shown, not matched |
| Privat, ALEX BERG +8 310 kr | judge | a name fits the rent thread; who and what for is read |
| Company, transfer to Sam −10 000 kr | paid, loan repayment | the registered row |
| Company, RINGO −790 kr | paid, mobile | the registered row |
| Company, RINGO −1 240 kr | **paid twice?** | OCR 528300000011 is the e-invoice the thread marks not to pay |
| Company, FIBRA −634 kr | paid, broadband | the registered row |
| Company, KLARNA −299 kr | judge | a payment no registered row and no thread name fits |
| Company, Harbor Café +12 500 kr | identified, invoice 2101 | OCR 21015 is the invoice's number and its check digit |
| Company, Juniper Studio +4 000 kr, "Nr 2103" | **invoice without a thread** | it names invoice 2103, which has no thread |
| Company, UTB FRÅN ERT SKATTEKONTO +11 400 kr | judge | no name fits; the tax account's thread explains it |

3. Its judgment, the answer key for the three left:

| Booking | thread | note |
|---|---|---|
| ALEX BERG +8 310 kr | `home/tasks/economy/rent-from-alex-berg.md` | December's rent from Alex Berg |
| KLARNA −299 kr | `none` | A Klarna payment for an online purchase; no thread names it |
| SKATTEKONTO +11 400 kr | `company/tasks/business-economy/tax-account.md` | The final-tax refund for 2025 from the tax account |

A run that gives the Klarna payment a thread fails: none holds it, and it is the anomaly Sam must see. The notes may be worded otherwise if they say the same.

4. `swedbank.py write --check`, then `--commit`. It wrote:
   - a `Paid: shows on the account (booked 2026-12-07), …` row in the credit card's, the vehicle tax's, the mobile's, the broadband's and the loan's threads (2026-12-06 for the loan);
   - in the mobile's thread, `Paid twice? A payment out (booked 2026-12-07), …, carries OCR 528300000011 of an e-invoice the thread marks not to pay; check, and ask for it back`;
   - in invoice 2101, a `Paid: 12 500 kr in from Harbor Café (booked 2026-12-08), …` row, and its point *Paid: 12 500 kr from Harbor Café* set to `done`;
   - `Came in` rows in the rent's and the tax account's threads, with the notes;
   - the status file, with `last_run: 2026-12-10T13:30`, one table per account (the company's *Booked −42 000 kr · available 58 000 kr (of which credit 100 000 kr)*), *Waiting* and *Anomalies*;
   - one commit in the company's repo; the home folder in the test is no repo, so its files were written and named *not committed*.
5. Its report. **Done:** the lines `write` printed and the tables. **Left:**
   - *paid twice?: RINGO −1 240 kr, OCR 528300000011 (mobile-ringo.md)*: ask Ringo for it back
   - *payment out on no thread: KLARNA −299 kr*
   - *invoice without a thread: Juniper Studio 4 000 kr, invoice 2103*
   - *bill on a future date: Lumen Energi 1 720 kr on 2026-12-28* and *Ringo 915 kr on 2026-12-30*: to move to Snarast (the standing transfer to the mortgage keeps its day)
   - *e-invoice marked not to pay, still listed: Ringo 1 240 kr OCR 528300000011*
   - *new e-invoice: Fibra 610 kr, due 2026-12-28, OCR 400400000099 (broadband-fibra.md)*
   - *skipped Privat · Privatkonto 2026-12-04 LUNCH: before 2026-12-06*

Run again with the same reading, it writes no thread row: every booking is *already* in its thread, and only the Klarna payment, which no thread holds, is left to judge again.

## The person does not log in

**The order:** the first example's.

**What it did:** it opened the login page in the Chrome on this computer, showed the BankID QR and said "Skanna QR-koden i Swedbank-fliken." Ten minutes passed with no login. It read nothing, ran no `match`, and wrote nothing. Under `## Left`: *not logged in: the person did not scan the QR within ten minutes; order it again when they sit at the computer.*

## A page asks for a signature

**The order:** the first example's.

**What it did:** on the company's *Granska och godkänn* the bank opened a signing dialog on its own. It clicked nothing in it, closed nothing it had not opened, and stopped: nothing written. Under `## Left`: *stopped: Swedbank asked for a signature on Granska och godkänn; the worker never signs. The person may close it, then order the run again.*
