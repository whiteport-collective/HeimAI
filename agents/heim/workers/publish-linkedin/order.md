---
lang: en
worker: publish-linkedin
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
  posting_as:
    what: "page, to post as a company or showcase page from its admin view; person, to post as the signed-in person"
    required: true
    one_of: [page, person]
    source: "the linkedin-browser tool, Publish step 1"
    date: 2026-12-12
  account:
    what: "The page's or the person's name exactly as LinkedIn's composer shows it, never a sign-in"
    required: true
  page:
    what: "With posting_as page: the page's part of its LinkedIn address, as in linkedin.com/company/<page>/; empty for a person"
    required: false
  text:
    what: The post's text, exactly as the approver is to see it, tags and hashtags included
    required: true
    max_chars: 3000
    source: "LinkedIn Help, Post and share updates (a528176): posts can contain up to 3,000 characters"
    date: 2026-12-12
  images:
    what: "One image, or up to 20 for a multi-image post, as paths to the files, in the order they are shown; empty with a video or a document"
    required: false
    max_mb: 5
    source: "LinkedIn Help, Share photos on LinkedIn (a527229): at most 20 photos in a multi-photo post, 5 MB per upload"
    date: 2026-12-12
  video:
    what: "One film, as the path to the file; empty with images or a document"
    required: false
    format: [mp4, mov, avi, webm, mkv, wmv, mpeg, mpg]
    max_mb: 5120
    max_minutes: 15
    source: "LinkedIn Help, Video sharing troubleshooting (a548372): 75 KB to 5 GB, 3 seconds to 15 minutes, aspect ratio 1:2.4 to 2.4:1; for a page, Video specifications for your LinkedIn Pages (a1311816): at most 10 minutes, and no AVI, QuickTime or MOV"
    date: 2026-12-12
  document:
    what: "One document, a carousel as a PDF with one slide per page, as the path to the file; empty with images or a video"
    required: false
    format: [pdf, ppt, pptx, doc, docx]
    max_mb: 100
    source: "LinkedIn Help, Document uploads on LinkedIn FAQ (a523054): one document per post, 100 MB or less, 300 pages or less, PPT, PPTS, DOC, DOCX and PDF"
    date: 2026-12-12
  document_title:
    what: The document's title as readers see it above it; required with a document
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
# Publish LinkedIn: the order form

The fields [Publish LinkedIn](worker.md) can handle, and nothing else. Hugin, who speaks for the Lighthouse, fills them from the finished post; any other agent may too, though posting goes through Hugin ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md): any agent wakes the raven, who orders the workers). It adds no field of its own.

One post needs two orders: `step: prepare`, then, after the approver's yes to the screenshot it gave, the same order again with `step: publish` and the three yes fields filled. A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  step: prepare
  record: projects/autumn-course/marketing/posts/2026/12/2026-12-14-linkedin-wheel-course.md
  posting_as: page
  account: Northwind Pottery
  page: northwind-pottery
  text: |
    Our spring wheel course opens for booking on Monday.
    Six evenings, eight places, every level welcome.
  images: [projects/autumn-course/posts/wheel-course/linkedin/01.jpg]
  when: "2026-12-14 07:30"
```

Before the worker starts, `worker.py check publish-linkedin <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One account and one post per order.** The same post on a page and on a person's profile is two records and two orders.
- **The record exists before the first order,** in the project the post belongs to, with `platform: linkedin`, `account`, `campaign` and no address. The worker never chooses a project or a folder.
- **Images, a video or a document: one kind per post.** LinkedIn shows several images as a grid; a swipeable carousel is a PDF document with a title (the linkedin-browser tool).
- **Limits the check cannot count:** at most 20 images (LinkedIn Help a527229); a document of at most 300 pages (a523054); a video at least 3 seconds and 75 KB, and on a page at most 10 minutes and not MOV or AVI (a548372, a1311816). The worker stops on any of them before it fills anything.
- **The publish order repeats the prepare order word for word,** with only `step` and the yes fields changed. A changed word, file, time or account needs a new prepare and a new yes (social-publish, *The yes*).
- **There is no field for a first comment, a like or a message.** A first comment cannot be scheduled on LinkedIn; the worker reports it as a task for after the post is out.
