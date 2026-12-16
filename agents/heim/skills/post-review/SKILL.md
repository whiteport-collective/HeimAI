---
name: post-review
source: heim
owner: all
description: "Reads every new document in the person's digital mail (bills, authority letters, insurance, tax notices) in full while the person is signed in, logs bills with full payment details, flags what an authority sent, and archives and uploads every business document as a PDF. Use when someone says \"post\", \"digital mail\", \"kivra\", \"check my letters\", or as part of the weekly review and the finance round."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills/kivra-review (2026-12-08, HEI-122), washed of the person's own service, company and archive
---

# Post review: digital mail does not wait

Invoices hide and deadlines pass. The one rule above all: **read every document in full.** The inbox list is never enough: amount, reference, due date and what it concerns are only in the document itself. Never skip an item because the list makes it look like "just info".

**Reads and downloads only.** The person signs in (a strong-identity login cannot and must not be automated); the agent never logs in, pays, marks or moves anything in the mail service. If the session times out midway, ask the person to sign in again and continue where you were.

## The person's own configuration

The Heim's customization of this skill (`agents/heim/customizations/skills/post-review/additions.md`) names the mail service and its address, the accounts the person has there (private, and the business if any), the archive folder for business documents and its naming, the bookkeeping system and company id, the list that logs documents, and the report language. Slots (default homes `planning/`, `admin/`):

| Slot | What it holds |
|---|---|
| Mail accounts | each account and what it is (private, business) |
| Bills list | where bills go (see [bills](../bills/SKILL.md)) |
| Archive | where business PDFs are saved, and the naming |
| Supporting-documents list | one row per archived document |
| Download tool | the tool, if any, that saves letters (a Heim tool, named there) |

## Flow

1. **Open the service** in the person's browser, ask them to sign in, and wait for their reply. Check on screen that it is the right account.
2. **Per account, open and read every new document** (inbox and payments tab). Download every relevant letter you read to the person's storage with the download tool if one is named.
3. **Sort:**

| Type | Action |
|---|---|
| Invoice | amount, due date, account and reference into the bills list in full, plus a calendar reminder three days before |
| Tax notice | note in the week's file |
| Insurance letter | note, and flag if something should be cancelled |
| **Letter from an authority** | **flag for the person**, top of the report; if it holds an amount to pay or paid, treat as a fee decision (below) |
| Information or advertising | note and skip |

4. **A private document that concerns the business** (invoiced to it, paid from its account or card, or a business insurance) is treated as a business document in step 5. Otherwise it is logged only in the bills list.
5. **Business documents: archive every one.** For every invoice, reminder, credit note, receipt and fee decision, **including those already paid**, because the supporting document is needed for the bookkeeping either way:
   - *Already archived?* Search the archive and the supporting-documents list by invoice number and supplier first.
   - *Download the PDF* with the mail service's own download button. If the letter is only a web page, print it to PDF and note in the list that it is a printout. Never click a menu item that deletes. Take the newest file in the downloads folder (the same name can exist from earlier years), and copy rather than move (the browser keeps the file locked for a while), then check that the hash matches.
   - *Name it* `<document date>_<Supplier>_<type><number>_<amount>kr.pdf`, with no spaces or national letters in the supplier, the type one of invoice, reminder, credit note, receipt, decision. **Save it in the folder of the month in which the bank line for the payment falls**, so the document sits with the transaction; unpaid or no bank line: the month of the document date. An authority fee drawn from a tax account: still search the bank for a matching payment first.
   - *Upload* to the bookkeeping system **with the business's company id on every call** (without it the file lands in the wrong company), then attach it to the voucher when the bank line is already booked, otherwise leave it in the system's inbox to be matched at bookkeeping. If the tools are missing in this session, archive anyway and write "not uploaded" in the list.
   - *Add a row* to the supporting-documents list: document date, supplier, type and number, amount, bank line, archive folder, uploaded.
6. **Payment information** for every unpaid invoice goes into the bills list in the copy-paste shape of [bills](../bills/SKILL.md), with a calendar reminder.

## Traps

- **An authority letter hides among noise.** Tax authority, company registry, enforcement authority and pension or benefit funds arrive next to advertising. Read them first, and put them first in the report.
- **A debt-collection invoice** triggers the verification step in [bills](../bills/SKILL.md) before anyone pays it.
- **Some services arrive as e-invoices in the bank, not in the mail service**, and some are direct debit. The customization names which, so their absence is not mistaken for a missing bill.
- **Document date is not payment date.** A document from last year paid this year belongs in this year's folder; one from last year that was not paid this year does not belong in it.

## Report

In the person's report language, and put it in the week's file:

```markdown
## Post review [date]
### Private    - n new letters, n invoices (X in total), next due date
### Business   - n new letters, n invoices (X in total), n archived and uploaded, next due date
### Actions created   - [ ] [items added to the lists]
```

Commit the lists; the PDFs live in the storage, not in the repo.
