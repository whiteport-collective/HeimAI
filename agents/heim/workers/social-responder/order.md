---
lang: en
worker: social-responder
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  cases:
    what: "The cases to draft an answer for, each as its path in the project's checkout (marketing/posts/<yyyy>/<mm>/<stem>/<id>.md), as a reader's report named them under Left"
    required: true
    format: [md]
    source: "where-things-lie, section 1: a case is <stem>/<id>.md, one Markdown file for a comment that becomes a case"
    date: 2026-12-12
  voice:
    what: "The project's social media instructions Hugin reads its voice from: the project's brief with its Social media section, or social.md in its Marketing or Communication folder"
    required: true
    format: [md]
    source: "where-things-lie, section 3: a project's instructions for the social media, in that order"
    date: 2026-12-12
  note:
    what: "Hugin's direction for the drafts in a line or two (decline kindly, point to the course page), or empty"
    required: false
---
# Social Responder: the order form

The fields [Social Responder](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  cases:
    - projects/example/marketing/posts/2026/12/2026-12-05-instagram-a-post/18003.md
  voice: projects/example/marketing/social.md
  note: ""
```

Before the worker starts, `worker.py check social-responder <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One project per order:** the cases share one voice. Cases from several projects are one order per project.
- **The cases a reader named** under `## Left` (*an answer to propose*, *unknown*, *a reply on a decided case*) are the ones to send; a case with a rule's proposal is already handled.
- **There is no field for a fact.** What the answer needs to say (a price, a date) is in the post, the case or the voice, or Hugin writes it in `note`; the worker never looks it up.
- **No limit on a draft's length is checked here:** no platform's own documents read on 2026-12-12 gave a comment's maximum length, so none is set until one is read at its source.
