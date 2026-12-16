---
lang: en
worker: swedbank-status
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form".
  profiles:
    what: "all, or the profiles to read as the bank's profile chooser names them, comma-separated (Privat, Northwind Pottery AB)"
    required: true
  threads:
    what: "The thread folders to match against, as paths from where the worker runs, comma-separated: every Heim whose bills the accounts pay (the person's own and each company's)"
    required: true
  status:
    what: "The status file to write, as its path in the owner's Heim; its last_run says since when to read"
    required: true
    format: [md]
    source: "swedbank tool.md, The status file: one Markdown file per bank, rewritten at each run"
    date: 2026-12-15
  since:
    what: "A date, YYYY-MM-DD, to read from instead of the status file's last run; left out, the last run (or 30 days back at the first run)"
    required: false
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
# Swedbank Status: the order form

The fields [Swedbank Status](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  profiles: all
  threads: tasks, ../northwind-admin/.heimai/tasks
  status: tasks/economy/accounts/swedbank-status.md
```

Before the worker starts, `worker.py check swedbank-status <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One login per run.** When Ivonne orders both workers in one sitting, the first has `logout: keep` and the second `login: continue`, so the person scans one QR; a worker ordered alone leaves both out. The status worker goes first: the payment worker's list is checked against what it wrote.
- **The person must be there.** There is no bank API: the worker opens the login page and the person logs in with BankID in their own Chrome. Order it when they sit at the computer and have said so, never as a standing order on the Lighthouse (story 5.22 AC8).
- **Give every thread folder the accounts pay into.** A company's bill paid from the private account, or the other way round, is matched wherever its thread lies; a folder left out makes its payments anomalies.
- **One status file per bank and person,** in the Heim the person reads their economy in. The worker rewrites it whole at each run.
- **There is no field for paying, moving a date or approving.** Those are the payment worker's and the person's (story 5.22 AC5 to AC7).
