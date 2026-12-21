---
lang: en
worker: action-writer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  marketing:
    what: "The Heim's marketing folder in the repo's checkout, as a path (.heimai/marketing)"
    required: true
  lang:
    what: "The document's language, as the Heim writes its marketing (sv, en)"
    required: true
  campaign:
    what: "The campaign's document name it belongs to (001-beach), or empty for a loose action"
    required: false
  file:
    what: "The action's document when the glass already made it (Create action), as a path; empty to make a new one"
    required: false
  type:
    what: "event for an event, else empty"
    required: false
    one_of: ["", event]
    source: "where-things-lie, section 1, the campaign's fields"
    date: 2026-12-16
  starts:
    what: "An event's start (2027-05-10 13:00), else empty"
    required: false
  place:
    what: "An event's place or the link to the broadcast, else empty"
    required: false
  name:
    what: "The action's name"
    required: true
    max_chars: 80
    source: "Viska, so the name fits a list row and a file name"
    date: 2026-12-16
  description:
    what: "What the action is, in one line"
    required: true
  message:
    what: "The message every version is made from, as the agent proposed it in the project's voice"
    required: true
  media:
    what: "The base material, the ## Media section's content in a | block as where-things-lie gives it (The action's media): a ### heading per piece, its image block exactly as image-to-glass printed it, a Typ: line, a description and a Kommentar: line; a piece with candidates as a folder, a #### <ID> per candidate with its image block and a Valt: line naming the chosen IDs (where-things-lie, A piece as a folder); a finished version also a Format: line in full and an Används till: line naming its posts"
    required: false
  channels:
    what: "The channels chosen, each a channel document's name with an optional format after a slash (instagram-anna-berg/reel), in publishing order"
    required: true
  voice:
    what: "The project's social media instructions the prompts are written in the voice of: its social.md, or its brief's social media section, as a path"
    required: true
  line:
    what: "In a campaign, the campaign's line this action is, by its name as written there; empty for a loose action"
    required: false
  only_channels:
    what: "Fill only these channels' sections in an action that exists (a 💭 line for one channel), as a list; empty for all"
    required: false
  tags:
    what: "The people and accounts to tag, one channel per line in a | block: channel: name, name"
    required: false
  link:
    what: "The link the posts end with, or empty"
    required: false
  reactions:
    what: "The reactions wanted beyond the channel's own, one channel per line in a | block: channel: who likes, comments or shares, from which profile"
    required: false
  chain:
    what: "The chain's rows the agent wrote from the platform skill, one per line in a | block: account · what · who · after; empty for no chain yet"
    required: false
  made_from:
    what: "What in Viska Studio it is made from (viska-studio <project>/<delivery>), or empty while the material is collected"
    required: false
---
# Action Writer: the order form

The fields [Action Writer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  marketing: .heimai/marketing
  lang: sv
  campaign: ""
  name: "Ny butik i Lund"
  description: "Butiken öppnar på Klostergatan."
  message: "Den 3 mars öppnar butiken på Klostergatan 4 i Lund. Välkommen in!"
  media: |
    ### Fotot av skylten

    Skylten över dörren.

    Kommentar: saknas.
  channels: [facebook-anna-berg, instagram-anna-berg]
  voice: .heimai/marketing/social.md
  tags: |
    instagram-anna-berg: @lundsbutiken
  link: https://lundsbutiken.se
```

Before the worker starts, `worker.py check action-writer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **The channels are the agent's proposal**, made in social-create from who speaks; the worker writes them as given.
- **A picture in the media goes through image-to-glass before the order**: the worker has no tool for it and writes the block as given.
- **No posts.** Each account's planned post is one order to post-writer afterwards.
