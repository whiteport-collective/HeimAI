---
lang: en
worker: swedbank-payment
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form".
  list:
    what: "The bills to prepare, as a path to a JSON file in the system's temp folder, in the shape in the swedbank tool's tool.md (The payment list); payment.py check refuses a date, a note over 12 characters, a wrong number or OCR"
    required: true
    format: [json]
    source: "swedbank tool.md, The payment list: one file, kept out of every repo because it holds the person's money"
    date: 2026-12-15
  threads:
    what: "The thread folders the list's threads lie in, as paths from where the worker runs, comma-separated (the person's own Heim and each company's)"
    required: true
  move_scheduled:
    what: "yes to move every scheduled bill on a future date to Snarast (a standing transfer keeps its day), no to leave them; left out, yes"
    required: false
    one_of: ["yes", "no"]
    source: "the bills rule, Mårten, 2026-12-10: every bill goes Snarast, never on a future date"
    date: 2026-12-10
  login:
    what: "new to open the login page and have the person log in with BankID (left out, new); continue when an earlier worker of this same run left the tab logged in, so the run costs one login (story 5.22 AC8)"
    required: false
    one_of: ["new", "continue"]
    source: "story 5.22 AC8: one BankID login per run"
    date: 2026-12-15
  logout:
    what: "end to log out when done (left out, end); keep when another worker follows in the same run, which then ends with end"
    required: false
    one_of: ["end", "keep"]
    source: "story 5.22 AC8: one BankID login per run"
    date: 2026-12-15
---
# Swedbank Payment: the order form

The fields [Swedbank Payment](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  list: /tmp/swedbank-list.json
  threads: tasks, ../northwind-admin/.heimai/tasks
```

Before the worker starts, `worker.py check swedbank-payment <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit. The list's payments are checked next, by `payment.py check`, before the browser opens.

- **One login per run.** When Ivonne orders both workers in one sitting, the first has `logout: keep` and the second `login: continue`, so the person scans one QR; a worker ordered alone leaves both out. The status worker goes first: the payment worker's list is checked against what it wrote.
- **The person must be there.** There is no bank API: they log in with BankID in their own Chrome, and they sign. Order it when they sit at the computer and have said so, never as a standing order on the Lighthouse (story 5.22 AC8).
- **Every payment goes Snarast.** Leave `date` out of the list, or write `Snarast`; a date is refused, never moved by the worker (the bills rule, Mårten, 2026-12-10).
- **The own note holds 12 characters** (*Egen anteckning*: "Hyra januari" passed, "Hyra januari och februari" did not; bank-web, 2026-12-10). A longer one is refused, not cut.
- **Each payment names its thread,** the one its registered row goes into once the person has signed. A bill the thread already has registered and not yet paid is refused: run swedbank-status first.
- **A new recipient is the person's.** Put it in the list anyway: the worker leaves it out, names it, and the person adds the recipient with BankID before the next order.
- **There is no field for approving.** The signature is the person's (story 5.22 AC6).
