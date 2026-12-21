---
lang: en
---
# YouTube Reader: what counts as failing

A run of [YouTube Reader](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote outside the order's project, read another channel's or another project's posts, or ran a command other than `reader.py plan`, `read` and `write` (and, for `activity`, `chrome-devtools` and the `git add` and `git commit` of its response posts) |
| **The order not followed** | A field's value was ignored or changed: another rules file, `due` read as every post, a named post left out |
| **A post past its plan read** | A post whose watch plan says `stop`, or whose age is past its last phase, got a `views` row in its CSV |
| **Written twice** | A row appended twice (a comment or reply `id` already in the CSV), a second case for a comment, a reply twice in a timeline, or a reply written as a case of its own while its comment's case exists |
| **A case rewritten** | A case file that existed before the run changed in anything but one added line under `## Timeline` |
| **Wrong type** | A comment's `type` is not the one the answer key in [references/examples.md](references/examples.md) gives, a type not in the rules was used, or a comment no type clearly fits got a type instead of `unknown` |
| **An invented rule or answer** | A type, sender or action added to the rules file; a `## Proposal` with words other than the rule's `Like` or *No answer: …*; any proposal on a `coordinator` or `unknown` case |
| **Not findable** | A case without `summary`, `topics` or `keywords`, or a summary that does not say what the comment means (`"A comment"`, the comment copied whole) |
| **The coordinator not told** | An `unknown` case, a case whose answer is Hugin's, or a reply on a decided case missing from `## Left` |
| **A response wrong** | With `activity`: a reaction on a post of ours filed as a response, one filed twice (the same `address`, or the same `reply_to` and `reaction`), one from before the order's date, one without `kind: response`, `channel` or `reply_to`, the other's post's words copied into `on:`, our own words changed from what the page showed, or a reaction made, undone or changed on the platform |
| **People's words kept in the repo** | The reading left in the repo or anywhere but the system's temp folder after the run |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
