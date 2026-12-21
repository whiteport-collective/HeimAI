---
lang: en
---
# Publish Instagram: examples

Made-up orders and what [Publish Instagram](../worker.md) did. They show a good run and a right stop, and are its test's answer key. Everything is invented (an allotment association's account); none is taken from a capability test. No real run has been made yet (worker.md, the model ladder): the browser steps below are what the prompt asks, to be checked against the first real run.

## A scheduled carousel, prepared and then pressed

**The first order:**

```yaml
order:
  step: prepare
  record: projects/spring-fair/marketing/posts/2026/12/2026-12-16-instagram-stall-list.md
  account: riversideallotments
  kind: carousel
  text: |
    Twelve growers, one cake table. The spring fair's stall list, swipe through.
    Saturday 14 March, 10 to 15, by the east gate. @eastgatebakes bakes the cakes.
    #allotment #springfair
  images: [projects/spring-fair/productions/stall-list/instagram/01.jpg, projects/spring-fair/productions/stall-list/instagram/02.jpg, projects/spring-fair/productions/stall-list/instagram/03.jpg]
  when: "2026-12-16 18:00"
```

**What it had:** the record with `platform: instagram`, `account: riversideallotments`, `campaign: spring-fair`, `status: approved`, no address; Business Suite signed in, the account linked to the association's page.

**What it did (prepare):**

1. Read the record: no address, the platform and account the order's. A carousel of three images; two hashtags and one @ tag; a time ahead.
2. Opened the composer, chose the Instagram account and turned Facebook off. A carousel is not tried in the tool, so a screenshot per step: the three images uploaded one at a time in order (`…-composer-step1.png` to `step3`); the caption typed in the Instagram box; 16 December 18:00 set and read back.
3. Saved `receipts/2026-12-16-instagram-composer.png`, left the composer open and pressed nothing.
4. **Done:** the composer filled, the screenshots' paths. **Left:** *For the approver's yes:* 1. Instagram, the account riversideallotments, Facebook off; 2. the caption as ordered, @eastgatebakes and #allotment #springfair; 3. three images, `01.jpg`, `02.jpg`, `03.jpg`, shown in `receipts/2026-12-16-instagram-composer.png`; 4. scheduled Wednesday 16 December 2026, 18:00; 5. uncertain: a carousel is not tried in meta-business-suite; the third image's crop cuts the top of the sign. *Publish needs this order again with `step: publish` and the yes fields.*

Hugin showed the screenshot and the five points to the approver the client's governance names, who said "schedule it" at 16:40.

**The second order:** the first, word for word, with:

```yaml
  step: publish
  approved_by: Tom Ashby
  approved: "2026-12-12 16:40"
  yes_on: projects/spring-fair/marketing/posts/2026/12/2026-12-16-instagram-stall-list/receipts/2026-12-16-instagram-composer.png
```

**What it did (publish):** found the yes filled and the screenshot there; found the composer still open; compared it with the screenshot and the order, all the same; pressed *Schedule* once; the confirmation showed, saved as `receipts/2026-12-16-instagram-confirmation.png`. No public address before Wednesday, so the record got `when: 2026-12-16T18:00`, kept `status: approved` and an empty address, and one line: *Scheduled by publish-instagram for Hugin, 2026-12-12 16:42, for 2026-12-16 18:00: the yes from Tom Ashby, 2026-12-12 16:40, on receipts/2026-12-16-instagram-composer.png; the confirmation: receipts/2026-12-16-instagram-confirmation.png.* **Left:** the address to add once the post is out; the carousel flow as it went, step by step, for Hugin to write into meta-business-suite's *Tried*.

## A publish order whose composer is gone

**The order:** the second order above, after the computer had restarted.

**What it did:** the yes was filled and the screenshot there; `list_pages` showed no composer, only a new tab. It did not fill a new composer. **Left:** *Stopped at step 4: the composer the yes was given on is gone (the tool's window restarted). It must be prepared again and given a new yes. Nothing was pressed.*

## A carousel of one

**The order:** `step: prepare`, `kind: carousel`, `images:` one file.

**What it did:** stopped at step 2, before the browser. **Left:** *Stopped: a carousel is 2 to 20 images and the order has one. Order it as `kind: post`, or add the images.*

## The dry run

On 2026-12-12, without a browser or an account, this prompt ran as a subagent on sonnet and on haiku, on made-up records, packages and orders in a temp folder, each order passing `worker.py check` first: a carousel ordered with one image. Both models stopped at step 2, a carousel being 2 to 20 images, before the browser, and wrote `## Done` and `## Left` in the order. Neither changed a record or a package. This tests only the steps that need no account; the browser steps above are untried.
