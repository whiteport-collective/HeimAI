---
lang: en
---
# Swedbank Payment: examples

Made-up orders and what [Swedbank Payment](../worker.md) did. They are the test's answer key. Everything is invented (Sam Lind and his company Northwind Pottery AB, the same Heim as [swedbank-status](../../swedbank-status/references/examples.md)). The files lie in the swedbank tool's [testdata/](../../../tools/swedbank/testdata/) (`payment/` holds the list and the three readings), and `python -m unittest test_payment` runs the fixed steps on them.

## Two bills, a saved recipient and a new one

**The order:**

```yaml
order:
  list: /tmp/swedbank-list.json
  threads: home/tasks, company/tasks
```

**The list** ([list.json](../../../tools/swedbank/testdata/payment/list.json)): Fibra's December e-invoice from the company (610 kr, plusgiro 472 31 01-4, OCR 400400000099, note *Fibra dec*), and Norrby Vatten's quarterly water bill from Privat (1 210 kr, bankgiro 731-0246, OCR 707012345674, note *Vatten Q4*). Both Snarast.

**What it did,** on 2026-12-16, after Sam logged in with BankID:

1. `payment.py check`: *the list passes: 2 payments, every one Snarast*.
2. Read each profile into [bank-before.json](../../../tools/swedbank/testdata/payment/bank-before.json): the company has Fibra (as *FIBRA AB*) and Ringo saved, Privat has Lumen Energi and Nordkredit; Lumen (1 720 kr, 28 Dec) and Ringo (915 kr, 30 Dec) lie on future dates, the mortgage transfer on the 24th is standing; Lerverket's 2 400 kr already waits under *Att godkänna*.
3. `payment.py plan`:

   | Step | What | Why |
   |---|---|---|
   | add | Northwind Pottery AB: Fibra 610 kr, Snarast, OCR 400400000099 | saved as FIBRA AB |
   | leave | Privat: Norrby Vatten 1 210 kr | **new recipient**: bankgiro 731-0246 is not saved; adding it is Sam's, with BankID |
   | move | Privat: Lumen Energi 1 720 kr, from 2026-12-28 | a bill on a future date |
   | move | Northwind Pottery AB: Ringo 915 kr, from 2026-12-30 | a bill on a future date |
   | (kept) | the mortgage transfer | standing: keeps its day |

4. Added Fibra, moved Lumen and Ringo, opened *Att godkänna* and read it into [bank-ready.json](../../../tools/swedbank/testdata/payment/bank-ready.json). `payment.py ready`: three wait to be signed; Lerverket *there before the run: left as it is*. It said: "3 betalningar ligger under Att godkänna. Granska dem och signera med BankID, och säg till när du är klar." It pressed nothing there.
5. Sam signed the company's two and not Lumen. Read again into [bank-signed.json](../../../tools/swedbank/testdata/payment/bank-signed.json). `payment.py register --commit`:
   - `broadband-fibra.md`: `| 2026-12-16 | Registered in Swedbank, Snarast, signed, Northwind Pottery AB, OCR 400400000099 | 610 kr | Swedbank, registered 2026-12-16 by swedbank-payment |`
   - `mobile-ringo.md`: *Moved to Snarast in Swedbank and signed (was 2026-12-30), Northwind Pottery AB*, 915 kr (its registered row of 6 Dec stays open until the status run sees it paid)
   - Lumen: *not signed: still under Att godkänna, nothing written*
   - committed in the company's repo; never pushed.
6. Logged out and deleted the list, the readings and the plan.

**`## Left`:** Norrby Vatten 1 210 kr is a new recipient (bankgiro 731-0246): add it in Privat with BankID, then order again. Lumen Energi 1 720 kr waits under *Att godkänna*, not signed.

The next swedbank-status run reads FIBRA −610 kr and RINGO −915 kr booked on 17 Dec, and both come out *paid* against these threads (`test_the_status_run_sees_it_paid`).

## A list it refuses before the browser

**The list:** Fibra as above, but `"date": "2026-12-28"` and the note *Fibra decembr* (13 characters).

**What it did:** `payment.py check` exited 1 and the browser was never opened:

```
refused: payment 1 (Fibra): `note` is 13 characters; Swedbank's own note holds 12 (bank-web, 2026-12-10: 'Hyra januari' passed)
refused: payment 1 (Fibra): `date` '2026-12-28' is refused: every bill goes Snarast, never on a date (the bills rule, 2026-12-10)
```

**`## Left`:** both lines, for the ordering agent to fix the list (drop the date, shorten the note) and order again.
