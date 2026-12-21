---
lang: en
worker: post-writer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  marketing:
    what: "The Heim's marketing folder in the repo's checkout, as a path (.heimai/marketing)"
    required: true
  lang:
    what: "The post's language (sv, en)"
    required: true
  channel:
    what: "The channel's document name (instagram-anna-berg)"
    required: true
  format:
    what: "The format on that channel (post, video, reel, short, carousel, image, event), as the channel's formats name it"
    required: true
  voice:
    what: "The project's social media instructions the text is written in the voice of: its social.md, or its brief's social media section, as a path"
    required: true
  opening:
    what: "not-i when the account is a person's own and their soul file says a text in their name does not open with I, my or me; else any"
    required: true
    one_of: [any, not-i]
    source: "social-create section 3, from the person's soul file"
    date: 2026-12-16
  action:
    what: "The action's document name (000-02-ny-butik-i-lund), or empty for a loose post"
    required: false
  title:
    what: "The post's title, for a channel that shows one, or for the record"
    required: true
    max_chars: 100
    source: "YouTube's title limit, the longest of the channels Heim posts on"
    date: 2026-12-16
  message:
    what: "For a loose post, what it is to say, as the agent proposed it in the project's voice; empty for an action's post, whose message and prompt are in the action"
    required: false
  date:
    what: "The day it is to go out, YYYY-MM-DD, for the stem's date; or empty while it has none (the day the post is made is taken)"
    required: false
  slug:
    what: "A short name for the stem, or empty to take the action's"
    required: false
  tags:
    what: "The hashtags and the accounts to tag, on one line, for a loose post or beyond the action's prompt; empty to leave them to the prompt"
    required: false
---
# Post Writer: the order form

The fields [Post Writer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  marketing: .heimai/marketing
  lang: sv
  channel: instagram-anna-berg
  format: reel
  voice: .heimai/marketing/social.md
  opening: any
  action: 000-02-ny-butik-i-lund
  title: "Ny butik i Lund"
```

Before the worker starts, `worker.py check post-writer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One post per order:** an action on three accounts is three orders.
- **An action's post is written from the action**: its prompt for the channel and its message. A loose post has no action, so its message is in the order.
- **No media.** The picture or film is Viska Studio's; the post names it when it is made.
