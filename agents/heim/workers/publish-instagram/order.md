---
lang: en
worker: publish-instagram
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
  account:
    what: "The Instagram account's name exactly as Meta Business Suite's channel picker shows it, never a sign-in"
    required: true
  kind:
    what: "post, one image; carousel, 2 to 20 images; reel, one vertical video"
    required: true
    one_of: [post, carousel, reel]
    source: "the meta-business-suite tool, Tried: one image is tried, a carousel and a reel are not; Meta for Developers, Instagram Platform, IG User Media reference: a carousel has up to 20 images, videos or a mix"
    date: 2026-12-12
  text:
    what: "The caption, exactly as the approver is to see it, @accounts and hashtags included"
    required: true
    max_chars: 2200
    source: "Meta for Developers, Instagram Platform, IG User Media reference: a caption is at most 2,200 characters, 30 hashtags and 20 @ tags"
    date: 2026-12-12
  images:
    what: "One image for a post, 2 to 20 for a carousel, as paths to the files in the order they are shown; empty for a reel"
    required: false
    format: [jpg, jpeg]
    max_mb: 8
    source: "Meta for Developers, Instagram Platform, IG User Media reference: an image is JPEG, at most 8 MB, its aspect ratio within 4:5 to 1.91:1"
    date: 2026-12-12
  video:
    what: "With kind reel: the one film, as the path to the file, vertical (9:16); empty otherwise"
    required: false
    format: [mp4, mov]
    max_mb: 300
    max_minutes: 15
    source: "Meta for Developers, Instagram Platform, IG User Media reference: a reel is MOV or MP4, 3 seconds to 15 minutes, at most 300 MB, 9:16 recommended"
    date: 2026-12-12
  place:
    what: The place to tag, as Instagram names it; empty for none
    required: false
  when:
    what: "now, to publish at once; or the date and time to schedule it, YYYY-MM-DD HH:MM in the account's time zone"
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
# Publish Instagram: the order form

The fields [Publish Instagram](worker.md) can handle, and nothing else. Hugin, who speaks for the Lighthouse, fills them from the finished post; any other agent may too, though posting goes through Hugin ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md): any agent wakes the raven, who orders the workers). It adds no field of its own.

One post needs two orders: `step: prepare`, then, after the approver's yes to the screenshot it gave, the same order again with `step: publish` and the three yes fields filled. A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  step: prepare
  record: projects/spring-fair/marketing/posts/2026/12/2026-12-16-instagram-stall-list.md
  account: riversideallotments
  kind: carousel
  text: |
    Twelve growers, one cake table. The spring fair's stall list, swipe through.
    #allotment #springfair
  images: [projects/spring-fair/productions/stall-list/instagram/01.jpg, projects/spring-fair/productions/stall-list/instagram/02.jpg]
  when: "2026-12-16 18:00"
```

Before the worker starts, `worker.py check publish-instagram <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One account and one post per order.** The same production on Facebook is its own record and an order to [publish-facebook](../publish-facebook/worker.md); the worker turns Facebook off in the shared composer.
- **The record exists before the first order,** in the project the post belongs to, with `platform: instagram`, `account`, `campaign` and no address. The worker never chooses a project or a folder.
- **The limits are the ones Meta publishes for Instagram's content publishing (its Graph API reference, read 2026-12-12);** the worker posts through Business Suite's composer, which may differ. Limits the check cannot count: at most 30 hashtags and 20 @ tags in the caption; 2 to 20 images in a carousel; a reel at least 3 seconds; an image between 4:5 and 1.91:1. The worker stops on any of them before it fills anything.
- **Hashtags:** several news reports from December 2025 say Instagram now takes at most 5 per post; Meta's Graph API reference still said 30 when read on 2026-12-12, and Instagram's help page on hashtags could not be read that day. The worker lists more than 5 as uncertain for the approver.
- **Collaborators** (a collab post) are added only in the Instagram app (the meta-business-suite tool); there is no field for them. Hugin makes it the person's task after the post is out.
- **The publish order repeats the prepare order word for word,** with only `step` and the yes fields changed. A changed word, file, time or account needs a new prepare and a new yes (social-publish, *The yes*).
