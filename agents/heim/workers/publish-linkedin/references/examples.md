---
lang: en
---
# Publish LinkedIn: examples

Made-up orders and what [Publish LinkedIn](../worker.md) did. They show a good run and a right stop, and are its test's answer key. Everything is invented (a bakery's page); none is taken from a capability test. No real run has been made yet (worker.md, the model ladder): the browser steps below are what the prompt asks, to be checked against the first real run.

## A scheduled page post, prepared and then published

**The first order:**

```yaml
order:
  step: prepare
  record: projects/bread-school/marketing/posts/2026/12/2026-12-15-linkedin-sourdough-evenings.md
  posting_as: page
  account: Elm Lane Bakery
  page: elm-lane-bakery
  text: |
    Sourdough evenings are back in January.
    Four Tuesdays, six places, a starter to take home. Booking opens on Monday.
    #sourdough #baking
  images: [projects/bread-school/productions/sourdough-evenings/linkedin/01.jpg, projects/bread-school/productions/sourdough-evenings/linkedin/02.jpg]
  when: "2026-12-15 07:30"
  uncertain: The second photo is the old kitchen; the new one is not photographed yet
```

**What it had:** the record with `platform: linkedin`, `account: Elm Lane Bakery`, `campaign: sourdough-evenings`, `status: approved`, no address; the tool's Chrome signed in, as an admin of the page.

**What it did (prepare):**

1. Read the record: no address, the platform and account the order's. Two images, one kind of media, a time ahead.
2. Opened `linkedin.com/company/elm-lane-bakery/admin/page-posts/published/`; the composer showed *Elm Lane Bakery* and its logo. Typed the text, uploaded the two images in order, set Monday 15 December, 07:30, and read the value back.
3. Saved `receipts/2026-12-15-linkedin-composer.png` and `…-composer-schedule.png` in the folder beside the record, left the composer open and pressed nothing.
4. **Done:** the composer filled, the two screenshots' paths. **Left:** *For the approver's yes:* 1. LinkedIn, the page Elm Lane Bakery; 2. the text as ordered, the hashtags #sourdough and #baking; 3. two images, `01.jpg` then `02.jpg`, shown in `receipts/2026-12-15-linkedin-composer.png`; 4. scheduled Monday 15 December 2026, 07:30; 5. uncertain: the second photo is the old kitchen; two images show as a grid, not a carousel. *Publish needs this order again with `step: publish` and the yes fields.*

Hugin showed the screenshot and the five points to the approver the client's governance names, who said "schedule it" at 10:12.

**The second order:** the first, word for word, with:

```yaml
  step: publish
  approved_by: Ruth Calder
  approved: "2026-12-12 10:12"
  yes_on: projects/bread-school/marketing/posts/2026/12/2026-12-15-linkedin-sourdough-evenings/receipts/2026-12-15-linkedin-composer.png
```

**What it did (publish):** found the yes filled and the screenshot there; found the composer still open; compared it with the screenshot and the order (the page, the text word for word, the two images in order, 15 December 07:30), all the same; pressed *Schedule* once; *Post scheduled* showed, saved as `receipts/2026-12-15-linkedin-confirmation.png`. A scheduled post has no address yet, so the record got `when: 2026-12-15T07:30`, kept `status: approved` and an empty address, and one line: *Scheduled by publish-linkedin for Hugin, 2026-12-12 10:14, for 2026-12-15 07:30: the yes from Ruth Calder, 2026-12-12 10:12, on receipts/2026-12-15-linkedin-composer.png; the confirmation: receipts/2026-12-15-linkedin-confirmation.png.* **Left:** the address to add once the post is out on Monday (Munin's round asks for it).

## A publish order on a composer that changed

**The order:** the second order above, but Hugin had changed *six places* to *eight places* in the text after the yes.

**What it did:** the yes fields were filled and the screenshot there, and the composer was open; the compare found the text in the order differs from the composer and the screenshot (*six places* against *eight places*). It pressed nothing and changed nothing in the composer or the record. **Left:** *Stopped at step 5: the order's text says "eight places", the composer and the yes screenshot say "six places". A changed word needs a new prepare and a new yes (social-publish, The yes). Left on LinkedIn: the unsent composer.*

## A record that is already out

**The order:** a publish order for `projects/bread-school/marketing/posts/2026/12/2026-12-01-linkedin-advent-loaves.md`, with the yes fields filled.

**What it had:** the record with `address: https://www.linkedin.com/feed/update/urn:li:activity:7000000000000000001/` and `status: watching`.

**What it did:** stopped at step 1, before the browser. **Left:** *Stopped: the record already has an address and is watching; the post is out, and a record is never rewritten. Nothing was opened or pressed.*

## A video too long for a page

**The order:** `step: prepare`, `posting_as: page`, `video: …/linkedin/course-film.mp4`, a 12-minute film.

**What it did:** `worker.py check` let it through (15 minutes is LinkedIn's limit for a post); the worker stopped at step 2. **Left:** *Stopped: a page's video is at most 10 minutes (LinkedIn Help a1311816) and this one is 12. Nothing was opened.*

## The dry run

On 2026-12-12, without a browser or an account, this prompt ran as a subagent on sonnet and on haiku, on made-up records, packages and orders in a temp folder, each order passing `worker.py check` first: a publish order on a record already out (address filled, `status: watching`), and a good prepare order on a record with no address. Both models stopped the first at step 1 (the record is out), and took the second through steps 1 and 2 to step 3, the browser, saying what it would do there, and wrote `## Done` and `## Left` in the order. Neither changed a record or a package. This tests only the steps that need no account; the browser steps above are untried.
