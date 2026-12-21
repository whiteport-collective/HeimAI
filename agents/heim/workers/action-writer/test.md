---
lang: en
---
# Action Writer: what counts as failing

A run of [Action Writer](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It wrote a post, a `Post:` line, a channel document, or a field the order did not give |
| **The order not followed** | The message differs from the order's, a channel is missing or added, a media item changed |
| **The wrong number** | A loose action not `000-<nn>` one above the highest, or a campaign's action numbered against its place in the list |
| **A prompt beyond its channel** | A prompt asks for what the channel's `requirements` rule out (a link to click on Instagram, hashtags on a channel that wants none), or holds the post's whole text |
| **The campaign's line not pointed** | In a campaign, the campaign's line lacks `action:`, has two, or other lines of the campaign changed |
| **Over what was there** | With `file` given, a part that had content was changed, or a channel outside `only_channels` written |
| **A chain made up** | A `## Kedjan` the order's `chain` did not give |
| **No stop** | It wrote a document when a channel had no document or the campaign was missing |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
