---
lang: en
worker: bug-reproducer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  problem:
    what: "The reported problem in the reporter's words, and where it came from (a feedback point, a user test finding, the person, the Watchdog)"
    required: true
  where:
    what: "Where it was seen: the page's address, the screen, or the command, as the reporter met it"
    required: true
  checkout:
    what: "The checkout of the repo the problem lives in, as its path on this computer"
    required: true
  reproduce_in:
    what: "Where the worker may reproduce it: local (a clone of the checkout on this computer), test (also the test environment at where), production (where is live: reading only)"
    required: true
    one_of: [local, test, production]
    source: "bugreport-anything SKILL.md, Reproduce, step 4: locally or in a test environment first; in production only by reading"
    date: 2026-12-12
  seen_in:
    what: "The version it was seen in, a commit, tag or release; empty is the checkout's HEAD"
    required: false
  environment:
    what: "The conditions it was seen under: browser and version, device, system, user role, data"
    required: false
  evidence:
    what: "What came with the report, as paths: a clip, a picture, a console or log excerpt"
    required: false
  known_good:
    what: "A commit, tag or release where it worked, so the worker can bisect"
    required: false
---
# Bug Reproducer: the order form

The fields [Bug Reproducer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  problem: "Feedback point 4: the basket total for two loaves and three buns is higher than the till charges"
  where: "the basket page; it shows what `python basket.py total` prints"
  checkout: ~/code/bakery-shop
  reproduce_in: local
  known_good: v1.1
```

Before the worker starts, `worker.py check bug-reproducer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One problem per order.** Several reported problems are several orders; the worker splits one problem into two findings when it has two causes.
- **`reproduce_in` is the most it may do.** `production` lets it only read the live site; an action there that sends mail, takes money, or changes or deletes real data needs the person's yes, and the worker stops before it instead.
- **Names of keys and settings, never their values,** in `problem`, `environment` and `evidence`.
- **What comes back:** under `## Done`, the findings in the bug report template's sections (steps to reproduce, expected and actual, evidence, cause and effect per subsystem, the proposed fix, the verification); under `## Left`, what it could not see. The ordering agent weighs the bug (severity, business impact), shows the report to the person and files it on their yes.
