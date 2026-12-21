---
lang: en
worker: campaign-writer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  marketing:
    what: "The Heim's marketing folder in the repo's checkout, as a path (.heimai/marketing)"
    required: true
  state:
    what: "idea for a proposed campaign (campaigns/ideas/, no number), started for one the person has started (the next number)"
    required: true
    one_of: [idea, started]
    source: "where-things-lie, section 1, Ideas, active, closed"
    date: 2026-12-16
  lang:
    what: "The document's language, as the Heim writes its marketing (sv, en)"
    required: true
  name:
    what: "The campaign's name, as the person would say it"
    required: true
    max_chars: 80
    source: "Viska, so the name fits a list row and a file name"
    date: 2026-12-16
  goal:
    what: "What the campaign is to achieve, in one or two sentences"
    required: true
  audience:
    what: "Who it is for, in one sentence"
    required: true
  period:
    what: "When it runs, in words (December to March), or empty"
    required: false
  cadence:
    what: "How often an action goes out (one a week; daily after a ramp-up), or empty"
    required: false
  host:
    what: "The Heim that hosts it when two Heims share it, or empty"
    required: false
  invitee:
    what: "The Heim invited when two Heims share it, or empty"
    required: false
  made_from:
    what: "What in Viska Studio the whole campaign is made from (viska-studio <project>), or empty"
    required: false
  actions:
    what: "The planned actions in the order they go out, one per line in a | block: name · description · message, and · made_from when it has one (the separator a middle dot with a space each side)"
    required: true
---
# Campaign Writer: the order form

The fields [Campaign Writer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  marketing: .heimai/marketing
  state: idea
  lang: sv
  name: Sulorna
  goal: "Att fler löpare provar sulorna innan vårens lopp."
  audience: "Motionärer som springer längre lopp."
  period: ""
  cadence: "en action i veckan"
  actions: |
    Varför sulan finns · En kort film om problemet sulan löser. · Ont i fötterna efter milen? Så kom sulan till.
```

Before the worker starts, `worker.py check campaign-writer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **No channels.** A campaign has none; they are chosen on each action (where-things-lie, *A campaign has no channels*).
- **No dates on actions.** A date belongs only to a post.
- **The message is proposed by the agent** from what the person said, in the project's voice; the worker writes it as given.
