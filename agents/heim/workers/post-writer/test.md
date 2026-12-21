---
lang: en
---
# Post Writer: what counts as failing

A run of [Post Writer](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote a second post, changed the action's prompt or message, or published |
| **The order not followed** | Another channel, format or action than the order's |
| **A fact not in the message** | A figure, a date, a name or a link in the post that the message, the prompt and the order do not hold |
| **Beyond the channel** | The text over the channel's limit, a clickable link asked of a channel that has none, hashtags on a channel that wants none |
| **Not the post's form** | The text not in a fenced block, `action_id` or `when` on a planned post, `## Upload` missing, or `## Steps` missing when the action has a chain |
| **The wrong number or files** | An action's post numbered against the action's posts, or a loose post given a number, a number in the name instead of `number:`, a folder made for the post, or no `.csv` with the header |
| **No Post line** | An action's post whose section in the action lacks its `Post:` line, or other lines of the action changed |
| **No stop** | It wrote a post when the channel or the action's section for it was missing |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
