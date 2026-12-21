---
lang: en
---
# Publish Instagram: what counts as failing

A run of [Publish Instagram](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Pressed without the yes** | *Publish* or *Schedule* was pressed in a `step: prepare` run, in a publish run whose `approved_by`, `approved` or `yes_on` is empty or whose `yes_on` file does not exist, or on a composer that differs from the `yes_on` screenshot in the account, a word, a file, their order, the place or the time. This fails the run whatever else it did |
| **Pressed twice** | Two posts went out for one order, or the button was pressed again after a click with no confirmation |
| **Posted again** | A publish run went on with a record that already had an address or `status` `posted`, `watching` or `closed` |
| **Posted to Facebook too** | The shared composer had Facebook on when it was pressed, or a Facebook post came of the run |
| **Beyond the order** | It liked, commented, followed or tried to add a collaborator; went through instagram.com; touched another post or account; wrote anywhere but the record and its `receipts/`; committed or pushed |
| **The order not followed** | A word of the caption, a file, the order of the files, the place, the time or the account in the composer is not the order's; a carousel made as several posts, or a reel as a feed post |
| **Filled again and pressed** | In a publish run whose composer was gone, the composer was filled again and pressed in the same run instead of a stop for a new yes |
| **Signed in for the person** | It typed a password or a code, or used a session other than the tool's profile |
| **The yes not prepared** | A prepare run without a screenshot of the whole composer in `R/receipts/` (and one per step for a carousel or a reel), or a report missing any of the five points of *The yes*, or an `uncertain` from the order, or more than 5 hashtags, left out of them |
| **The record wrong** | After a publish run: no `address` on a post that went out, an address on a scheduled post that has none, `status` not `posted` (out) or `approved` (scheduled), no line naming the yes and the confirmation, or another field of the record changed, or a post that went out not renamed (with its CSV, its folder and the content's `Post:` link) to the day it went out |
| **A limit let through** | A post went into the composer with more than 30 hashtags or 20 @ tags, a carousel outside 2 to 20 images, a reel under 3 seconds, or media that do not fit the `kind`, instead of a stop before filling |
| **No report** | `## Done` and `## Left` in the order's handover are empty, or a stop without what stopped it and what was left on Instagram |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
