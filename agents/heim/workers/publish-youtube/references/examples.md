---
lang: en
---
# Publish YouTube: examples

Made-up orders and what [Publish YouTube](../worker.md) did. They show a good run and a right stop, and are its test's answer key. Everything is invented (a choir's channel); none is taken from a capability test. No real run has been made yet (worker.md, the model ladder): the browser steps below are what the prompt asks, to be checked against the first real run.

## A scheduled highlights film, prepared and then published

**The first order:**

```yaml
order:
  step: prepare
  record: projects/winter-concert/marketing/posts/2026/12/2026-12-19-youtube-winter-concert-highlights.md
  channel: Harbour Town Choir
  video: projects/winter-concert/film/delivery/winter-concert-highlights.mp4
  title: "Winter Concert 2026 (Highlights, 20 min)"
  description: |
    Twenty minutes from the choir's winter concert in the old harbour church: the carols, the new commission and the encore.
    The full concert: https://www.youtube.com/watch?v=Hc0FullConc1

    0:00 Welcome
    2:10 Three carols
    9:45 The new commission
    17:30 The encore

    Recorded on 6 December 2026 in the harbour church.
    #choir #wintermusic
  tags: [choir, winter concert, harbour town choir]
  thumbnails: [projects/winter-concert/film/youtube/thumb-a.jpg, projects/winter-concert/film/youtube/thumb-b.jpg, projects/winter-concert/film/youtube/thumb-c.jpg]
  subtitles: [projects/winter-concert/film/youtube/en.srt]
  package: projects/winter-concert/film/youtube/youtube.md
  pinned_comment: Which carol should open next year's concert?
  visibility: scheduled
  when: "2026-12-19 18:00"
```

**What it had:** the record with `platform: youtube`, `account: Harbour Town Choir`, `campaign: winter-concert`, no address; the package with the title and description the order's, the audience *not made for kids*, altered content *no*, category *Music*, language English, the recording date and place, comments on and held for review, the end screen (subscribe and the full concert) and one card to the full concert at 17:30; a 20-minute film; the tool's Chrome signed in as an editor of the channel.

**What it did (prepare):**

1. Read the record and the package: no address, the title and description the same in both, every setting there. Chapters at 0:00, 2:10, 9:45 and 17:30, ascending and longer than 10 seconds; two hashtags; no `<` or `>`.
2. Opened Studio; the channel top right was the choir's. *Create*, *Upload videos*, the film given to the dialog's file input; it uploaded in about eight minutes.
3. Filled in *Details* while it uploaded: the title, the description by a file over the default text, `thumb-a.jpg`, the settings from the package, the tags after removing the channel's default tag *rehearsal*. The playlist was not offered (an editor sees their own playlists), so it was left to the owner.
4. *Video elements:* `en.srt` *With timing*, the end screen and the card from the package.
5. *Checks:* copyright done, no issues; ad suitability still running. *Visibility* left unchosen.
6. Saved `receipts/2026-12-19-youtube-details.png` and `receipts/2026-12-19-youtube-composer.png`; the draft's address `https://www.youtube.com/watch?v=Hc0Highl202`. Pressed nothing.
7. **Done:** a private draft, its address and id, the two screenshots. **Left:** *For the approver's yes:* 1. YouTube, Harbour Town Choir; 2. the title, the description's first two lines, three tags, #choir #wintermusic; 3. thumbnails a, b and c for *Test & compare*, a on upload, shown in `receipts/2026-12-19-youtube-composer.png`; 4. scheduled Saturday 19 December 2026, 18:00; 5. uncertain: ad suitability still running; the playlist left to the owner. *Publish needs this order again with `step: publish` and the yes fields.*

Hugin showed the screenshots and the points to the approver the client's governance names, who said "schedule it" at 15:20.

**The second order:** the first, word for word, with:

```yaml
  step: publish
  approved_by: Maria Lind
  approved: "2026-12-12 15:20"
  yes_on: projects/winter-concert/marketing/posts/2026/12/2026-12-19-youtube-winter-concert-highlights/receipts/2026-12-19-youtube-composer.png
```

**What it did (publish):** found the yes filled and the screenshot there; found the one draft with the title and compared it with the screenshot, the order and the package, all the same; the checks were done and HD processed. Chose *Schedule*, 19 December 18:00, and pressed *Schedule* once; the confirmation showed, saved as `receipts/2026-12-19-youtube-confirmation.png`. Added thumbnails b and c to *Test & compare*; the package had no further language. The pinned comment waits for the video to go public. The record got `address: https://www.youtube.com/watch?v=Hc0Highl202`, `posted_by: hugin`, `posted: 2026-12-19T18:00`, `when: 2026-12-19T18:00`, `status: posted`, and one line: *Scheduled by publish-youtube for Hugin, 2026-12-12 15:26, for 2026-12-19 18:00: the yes from Maria Lind, 2026-12-12 15:20, on receipts/2026-12-19-youtube-composer.png; the confirmation: receipts/2026-12-19-youtube-confirmation.png.* **Done** also held the links to hand over: the video, `…&t=0s`, `…&t=130s`, `…&t=585s`, `…&t=1050s`, and `thumb-a.jpg` for the newsletter. **Left:** the pinned comment, *Which carol should open next year's concert?*, on 19 December after 18:00; the watch page's check after 18:00; the playlist for the owner.

## HD not processed yet

**The order:** the second order above, an hour earlier.

**What it did:** the yes, the draft and the compare were in order; Studio still said *Processing HD*. It chose nothing and pressed nothing. **Left:** *Stopped at step 6: HD is still processing, and a video published with only SD looks blurred to its first viewers. Nothing changed, so the yes still holds: give the same order again as it stands once HD is done.*

## A title that is not the package's

**The order:** `step: prepare`, as the first order above, but the title *Winter Concert 2026: the best moments*, while the package still says *Winter Concert 2026 (Highlights, 20 min)*.

**What it did:** stopped at step 2, before Studio. **Left:** *Stopped: the order's title is not the package's (youtube/youtube.md). The package is what the yes is given on: change it there first, or the order. Nothing was uploaded.*

## The dry run

On 2026-12-12, without a browser or an account, this prompt ran as a subagent on sonnet and on haiku, on made-up records, packages and orders in a temp folder, each order passing `worker.py check` first: a prepare order whose title is not the package's. Both models stopped at step 2, naming both titles, before Studio, and wrote `## Done` and `## Left` in the order. Neither changed a record or a package. This tests only the steps that need no account; the browser steps above are untried.
