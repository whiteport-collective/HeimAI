---
lang: en
worker: publish-youtube
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  step:
    what: "prepare, to upload the film and fill YouTube Studio up to the last button, then stop with a screenshot; publish, to press it after the approver's yes to that screenshot and finish what Studio offers after publishing"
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
  channel:
    what: "The YouTube channel's name exactly as Studio shows it top right, never a sign-in"
    required: true
  video:
    what: "The delivery file rendered for YouTube (youtube-publish, Before), as the path to the file; never the review copy"
    required: true
    format: [mov, mpeg, mpg, mp4, avi, wmv, mpegps, flv, 3gp, 3gpp, webm]
    max_mb: 262144
    max_minutes: 720
    source: "YouTube Help, answer 71673 on longer uploads: 256 GB or 12 hours, whichever is less, 15 minutes for a channel that is not verified; YouTube Help, Supported YouTube file formats (troubleshooter 2888402): MOV, MPEG-1, MPEG-2, MPEG4, MP4, MPG, AVI, WMV, MPEGPS, FLV, 3GPP, WebM, DNxHR, ProRes, CineForm, HEVC (DNxHR, ProRes, CineForm and HEVC are codecs, carried in a mov or mp4 file)"
    date: 2026-12-12
  title:
    what: "The title, in the channel's own naming (youtube-publish, The package, 1)"
    required: true
    max_chars: 100
    source: "YouTube Data API reference, videos, snippet.title: at most 100 characters, no < or >"
    date: 2026-12-12
  description:
    what: "The whole description as it goes in, the chapters, the links, the hashtags and the channel's default upload text included (youtube-publish, The package, 2 and 3)"
    required: true
    max_chars: 5000
    source: "YouTube Data API reference, videos, snippet.description: at most 5,000 characters, no < or >; YouTube Help, Video chapters (9884579): the first timestamp 00:00, at least three in ascending order, each at least 10 seconds; YouTube Help, answer 6390658 on hashtags: more than 60 and every hashtag is ignored, up to three are shown by the title"
    date: 2026-12-12
  tags:
    what: "The tags, as a list; empty for none beside the channel's defaults"
    required: false
    max_chars: 500
    source: "YouTube Data API reference, videos, snippet.tags: at most 500 characters in all; the youtube-studio tool, Rules learned: the channel's default tags count too, and a tag with a space costs two characters more"
    date: 2026-12-12
  thumbnails:
    what: "One to three thumbnails for Test & compare, as paths to the files, the first the one set on upload (youtube-publish, The package, 6)"
    required: true
    format: [jpg, jpeg, png]
    max_mb: 50
    source: "YouTube Help, Add video thumbnails (72431): JPG or PNG, at most 50 MB on a computer, 16:9, at least 640 pixels wide, 3840 x 2160 recommended"
    date: 2026-12-12
  subtitles:
    what: "The subtitle files, one per language, named by the language's code (sv.srt, en.srt), the video's own language first; empty for none"
    required: false
    format: [srt]
    source: "the youtube-publish skill, The package, 4: subtitles uploaded as SRT, never left to automatic captions"
    date: 2026-12-12
  package:
    what: "The package the yes is given on, youtube/youtube.md beside the film: the settings, the translations, the end screen, the cards and the playlist (youtube-publish, The package)"
    required: true
    format: [md]
    source: "the youtube-publish skill: the package is written in the film's folder as youtube/youtube.md"
    date: 2026-12-12
  pinned_comment:
    what: "The comment to write on the watch page and pin once it is public; empty for none"
    required: false
  visibility:
    what: "public, published once the checks and HD are done; scheduled, at the time in when"
    required: true
    one_of: [public, scheduled]
    source: "the youtube-publish skill, The yes and the upload; the youtube-studio tool, Steps 6"
    date: 2026-12-12
  when:
    what: "With visibility scheduled: the date and time it goes public, YYYY-MM-DD HH:MM in the channel's time zone; empty with public"
    required: false
  uncertain:
    what: "What the ordering agent knows is uncertain about the video, for the approver to see beside the screenshot; empty when nothing"
    required: false
  approved_by:
    what: "With step publish: who said yes, the approver the client's governance names; empty with step prepare"
    required: false
  approved:
    what: "With step publish: when the yes was given, YYYY-MM-DD HH:MM; empty with step prepare"
    required: false
  yes_on:
    what: "With step publish: the Studio screenshot the yes was given on, as the prepare run wrote it in the record's receipts/; empty with step prepare"
    required: false
    format: [png]
    source: "the prepare run's screenshot is a png (the chrome-devtools tool, take_screenshot)"
    date: 2026-12-12
---
# Publish YouTube: the order form

The fields [Publish YouTube](worker.md) can handle, and nothing else. Hugin, who speaks for the Lighthouse, fills them from the package Viska made with [youtube-publish](../../skills/youtube-publish/SKILL.md); any other agent may too, though posting goes through Hugin ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md): any agent wakes the raven, who orders the workers). It adds no field of its own.

One video needs two orders: `step: prepare`, then, after the approver's yes to the screenshot it gave, the same order again with `step: publish` and the three yes fields filled. A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  step: prepare
  record: projects/winter-concert/marketing/posts/2026/12/2026-12-19-youtube-winter-concert-highlights.md
  channel: Harbour Town Choir
  video: projects/winter-concert/film/delivery/winter-concert-highlights.mp4
  title: "Winter Concert 2026 (Highlights, 20 min)"
  description: |
    Twenty minutes from the choir's winter concert in the old harbour church ...
  thumbnails: [projects/winter-concert/film/youtube/thumb-a.jpg, projects/winter-concert/film/youtube/thumb-b.jpg]
  subtitles: [projects/winter-concert/film/youtube/en.srt]
  package: projects/winter-concert/film/youtube/youtube.md
  visibility: scheduled
  when: "2026-12-19 18:00"
```

Before the worker starts, `worker.py check publish-youtube <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One video and one channel per order.** A short and its long version are two records and two orders.
- **The package is made before the order,** by Viska with youtube-publish: the texts, the chapters from the timeline's markers, the subtitles and the translations checked, the thumbnails. The worker fills in Studio from the order and the package and writes none of it. When the order's title or description differs from the package's, the worker stops.
- **The record exists before the first order,** in the project the video belongs to, with `platform: youtube`, `account` (the channel), `campaign` and no address. The worker never chooses a project or a folder.
- **Limits the check cannot count:** no `<` or `>` in the title or the description; the chapters' rules; at most 60 hashtags, and more than three is listed as uncertain (youtube-publish asks for at most three); a film over 15 minutes needs a verified channel. The worker stops on what breaks a rule before it uploads.
- **Thumbnails:** youtube-publish asks for 1280 x 720, JPEG under 2 MB, YouTube's old limit; YouTube's help as read 2026-12-12 takes up to 50 MB and recommends 3840 x 2160. The form holds YouTube's limit.
- **The publish order repeats the prepare order word for word,** with only `step` and the yes fields changed. A changed word, file, time or setting needs a new prepare and a new yes (social-publish, *The yes*).
- **There is no field for a change to another video** on the channel (a link back from the long version, its chapters): that is its own question and its own yes (youtube-publish, Before).
