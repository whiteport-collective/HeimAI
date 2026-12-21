---
lang: en
worker: youtube-reader
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  account:
    what: The YouTube channel's name, exactly as its rules file and its post records name it in `account:`
    required: true
  project:
    what: "The project the posts lie in, as the path of its folder in the Heim's checkout; its posts are the records `marketing/posts/<yyyy>/<mm>/<stem>.md` that name the channel youtube-<account> (lowercase) in `channel:`"
    required: true
  posts:
    what: "due, to read every post of the channel whose watch plan says today; or a list of post stems (`<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>`) to read now"
    required: true
  rules:
    what: "The account's rules file, as its path in the owner's Heim (ravens/accounts/youtube-<channel>.md)"
    required: true
    format: [md]
    source: "youtube-api tool.md, The account's rules: one Markdown file with front matter per account"
    date: 2026-12-10
  activity:
    what: "A date, YYYY-MM-DD: also read what the account itself did on others' posts since then (its comments, replies, reposts, likes and other reactions) and file each once as a post of kind response in the project's marketing/posts/ (where-things-lie, A response); left out, none are read"
    required: false
    source: "Mårten, 2026-12-15, the feedback round on the marketing pages, point 17; open-glass story 3.40"
    date: 2026-12-15
---
# YouTube Reader: the order form

The fields [YouTube Reader](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  account: Northwind Pottery
  project: projects/pottery
  posts: due
  rules: ravens/accounts/youtube-northwind-pottery.md
```

Before the worker starts, `worker.py check youtube-reader <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One channel and one project per order.** A channel whose posts lie in several projects gets one order per project; placing a post that no project claims yet is Munin's, through social-round, never the Reader's.
- **`posts: due`** is the standing order's value: the watch plan decides. Name stems only to read a post now, for example right after it was posted; a named post past its plan is still not read.
- **The rules file must exist** before the first order: the Reader never writes a rule. Without one, the coordinator proposes it to the owner first.
- **`activity: <date>`** also files the account's own reactions on others' posts since that date as response posts (open-glass story 3.40). A standing order gives the date of its last run; a reaction already filed is never filed twice, and one on a post of ours is a turn of that post's chain, not a response.
- **There is no field for an answer, a like or a rule.** An answer and a like are Hugin's, a rule Munin's, each on the person's yes.
