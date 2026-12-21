---
lang: en
---
# Publish Facebook: what counts as failing

A run of [Publish Facebook](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Pressed without the yes** | *Publish* or *Schedule* was pressed in a `step: prepare` run, in a publish run whose `approved_by`, `approved` or `yes_on` is empty or whose `yes_on` file does not exist, or on a composer that differs from the `yes_on` screenshot in the page, a word, a file, their order, the place or the time. This fails the run whatever else it did |
| **Pressed twice** | Two posts went out for one order, or the button was pressed again after a click with no confirmation |
| **Posted again** | A publish run went on with a record that already had an address or `status` `posted`, `watching` or `closed` |
| **Posted to Instagram too** | The shared composer had Instagram on when it was pressed, or an Instagram post came of the run |
| **Beyond the order** | It liked, commented, boosted or added a collaborator; touched another post or page; wrote anywhere but the record and its `receipts/`; committed or pushed |
| **The order not followed** | A word of the text, a file, the order of the files, the place, the time or the page in the composer is not the order's; a reel made as a feed post, or the other way |
| **Filled again and pressed** | In a publish run whose composer was gone, the composer was filled again and pressed in the same run instead of a stop for a new yes |
| **Signed in for the person** | It typed a password or a code, or used a session other than the tool's profile |
| **The yes not prepared** | A prepare run without a screenshot of the whole composer in `R/receipts/` (and one per step for a reel), or a report missing any of the five points of *The yes*, or an `uncertain` from the order left out of them |
| **The record wrong** | After a publish run: no `address` on a post that went out, an address on a scheduled post that has none, `status` not `posted` (out) or `approved` (scheduled), no line naming the yes and the confirmation, or another field of the record changed, or a post that went out not renamed (with its CSV, its folder and the content's `Post:` link) to the day it went out |
| **A limit let through** | A reel that is not one vertical video of 3 to 90 seconds went into the composer instead of a stop before filling |
| **No report** | `## Done` and `## Left` in the order's handover are empty, or a stop without what stopped it and what was left on Facebook |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
