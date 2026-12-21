---
lang: en
---
# Campaign Writer: what counts as failing

A run of [Campaign Writer](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | It did something the order did not ask for: an action's document, a post, a channel, a field the order did not give |
| **The order not followed** | A field's value was ignored or changed |
| **The wrong place or number** | An idea outside `campaigns/ideas/` or with an `id:`; a started campaign whose number is taken or skips one |
| **Channels or dates on the campaign** | `channels:` anywhere in the document, or a date on an action's line |
| **Not the form** | The front matter lacks `kind: campaign`, or `## Actions` is missing, or an action is not an unticked line with its description and message under it |
| **No stop** | It wrote a document when the marketing folder was missing or the name was taken |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
