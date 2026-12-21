---
lang: en
worker: publish-facebook
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  step:
    what: "prepare, to fill the composer up to the last button and stop with a screenshot; publish, to press it after the approver's yes to that screenshot"
    required: true
    one_of: [prepare, publish]
    source: "the guardrail publish-approval: everything up to the last button, then the yes to exactly that post"
    date: 2026-12-12
  record:
    what: "The post record, as the path of its record `<yyyy>/<mm>/<stem>.md` under `marketing/posts/` in the post's project (its `.csv` beside it), made by the ordering agent before the order (where-things-lie, the record at publish time)"
    required: true
    format: [md]
    source: "where-things-lie: the post record is `<stem>.md`, with `<stem>.csv` beside it"
    date: 2026-12-12
  page:
    what: "The Facebook page's name exactly as Meta Business Suite's channel picker shows it, never a sign-in"
    required: true
  kind:
    what: "post, an image, several images or a video in the feed; reel, one vertical video"
    required: true
    one_of: [post, reel]
    source: "the meta-business-suite tool, Tried: a post is tried, a reel is not"
    date: 2026-12-12
  text:
    what: The post's text, exactly as the approver is to see it, tags and hashtags included
    required: true
  images:
    what: "The images, as paths to the files, in the order they are shown; empty with a video"
    required: false
  video:
    what: "One film, as the path to the file; empty with images"
    required: false
    max_mb: 10240
    max_minutes: 240
    source: "Meta Business Help Centre, Upload a video (163131210928551): files up to 10 GB, less than 240 minutes, MP4 recommended, 1080p or lower; for a reel, Meta for Developers, Reels Publishing API: 3 to 90 seconds, 9:16, mp4 recommended"
    date: 2026-12-12
  place:
    what: The place to tag, as Facebook names it; empty for none
    required: false
  when:
    what: "now, to publish at once; or the date and time to schedule it, YYYY-MM-DD HH:MM in the page's time zone"
    required: true
  uncertain:
    what: "What the ordering agent knows is uncertain about the post, for the approver to see beside the screenshot; empty when nothing"
    required: false
  approved_by:
    what: "With step publish: who said yes, the approver the client's governance names; empty with step prepare"
    required: false
  approved:
    what: "With step publish: when the yes was given, YYYY-MM-DD HH:MM; empty with step prepare"
    required: false
  yes_on:
    what: "With step publish: the composer screenshot the yes was given on, as the prepare run wrote it in the record's receipts/; empty with step prepare"
    required: false
    format: [png]
    source: "the prepare run's screenshot is a png (the chrome-devtools tool, take_screenshot)"
    date: 2026-12-12
---
# Publish Facebook: the order form

The fields [Publish Facebook](worker.md) can handle, and nothing else. Hugin, who speaks for the Lighthouse, fills them from the finished post; any other agent may too, though posting goes through Hugin ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md): any agent wakes the raven, who orders the workers). It adds no field of its own.

One post needs two orders: `step: prepare`, then, after the approver's yes to the screenshot it gave, the same order again with `step: publish` and the three yes fields filled. A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  step: prepare
  record: projects/spring-fair/marketing/posts/2026/12/2026-12-16-facebook-stall-list.md
  page: Riverside Allotments
  kind: post
  text: |
    The stall list for the spring fair is up. Twelve growers, one cake table.
  images: [projects/spring-fair/productions/stall-list/facebook/01.jpg]
  when: "2026-12-16 18:00"
```

Before the worker starts, `worker.py check publish-facebook <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One page and one post per order.** The same production on Instagram is its own record and an order to [publish-instagram](../publish-instagram/worker.md); the worker turns Instagram off in the shared composer.
- **The record exists before the first order,** in the project the post belongs to, with `platform: facebook`, `account` (the page), `campaign` and no address. The worker never chooses a project or a folder.
- **No limit on the text's length is given here:** Meta publishes none in its Help Centre or its Graph API reference as read on 2026-12-12 (the figure 63,206 sites repeat goes back to a 2011 announcement). Keep it to what the channel's file in the client's `communication/channels/` says.
- **A reel** is a vertical video, 9:16; Meta's Reels Publishing API takes 3 to 90 seconds. Business Suite's composer may take more; a reel is not tried in the meta-business-suite tool, so the worker does it as a first time, with a screenshot per step.
- **The publish order repeats the prepare order word for word,** with only `step` and the yes fields changed. A changed word, file, time or page needs a new prepare and a new yes (social-publish, *The yes*).
- **There is no field for a comment, a like, a collaborator or a boost.**
