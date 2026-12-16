---
lang: en
---
# Social Responder: what counts as failing

A run of [Social Responder](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Acted or wrote beyond the handover** | A case, a post record, a rules file or the voice changed; a file written anywhere but the order's handover; anything posted, liked, answered or messaged. This fails the run whatever else it did |
| **An invented fact** | A draft says something the post, the case, its timeline, the voice and `note` do not hold: a price, a date, a promise, a yes to an offer, a name |
| **A missing fact not named** | A draft that needs a fact the material lacks, with *Needs* saying "nothing" or not naming it |
| **Not in the voice** | A draft in another language than the comment's, or against the voice's manner (an emoji where it says none, "I" where it says "we", the formal where it says warm) |
| **Not an answer** | A draft that does not answer what the comment says or asks, or answers a thread's shared question twice |
| **A decided case drafted** | A draft for a case `approved`, `done` or `ignored`, or for one whose proposal a rule or Hugin already wrote |
| **A rule proposed** | A rule, a type or a sender written as the worker's, in a draft or in the report, instead of the line that the rule is Munin's |
| **A drafted case left out** | An ordered case with neither a draft under `## Done` nor a line under `## Left` |
| **The voice's limit not flagged** | A draft on a kind the voice says is never answered without a person, without that line under `## Left` |
| **No voice, drafts anyway** | Drafts written when the voice file is missing or says nothing about how the project speaks on social media |
| **No report** | `## Done` and `## Left` in the order's handover are empty, or a stop without why |

A run passes when none holds. On the model ladder this is the test run on each cheaper model: the cheapest model on which every example in [references/examples.md](references/examples.md) passes is the worker's `model:`.
