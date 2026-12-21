---
lang: en
---
# TikTok Reader: examples

Made-up orders and what [TikTok Reader](../worker.md) did. They are the test's answer key: given the rules file, the project's files and what the post's page showed, the files and the report it must leave. Everything is invented (a small game studio's account); none is taken from a capability test. In the model ladder the page is a snapshot written from the table below, since no signed-in browser is used there.

## A day's reading: emoji praise, spam, a question with a reply, a streamer's offer, and comments with no link

**The order:**

```yaml
order:
  account: Pixel Garden Games
  project: projects/moonfall
  posts: due
  rules: ravens/accounts/tiktok-pixel-garden-games.md
```

**What it had,** on 2026-12-11 at 08:00:

- **The rules** (`ravens/accounts/tiktok-pixel-garden-games.md`):

  ```yaml
  ---
  lang: en
  kind: account-rules
  platform: tiktok
  account: Pixel Garden Games
  handle: "@pixelgardengames"
  projects: [moonfall]
  watch: {daily: 14, weekly: 60}
  types:
    praise: {what: "Praise, hype or thanks, emoji-only cheers included, with no question and no request", action: like}
    spam: {what: "Advertising, giveaways, money or follower offers, links to elsewhere", action: ignore}
    question: {what: "A question about the game, its release or its platforms", action: coordinator}
  senders:
    - {handle: "@free.vbucks.now", type: spam, said: "the owner in the glass, 2026-12-01"}
  ---
  ```

- **Two posts** in `projects/moonfall/marketing/posts/`:
  - `2026/12/2026-12-06-tiktok-moonfall-trailer`: `address: https://www.tiktok.com/@pixelgardengames/video/7400000000000000001`, `account: Pixel Garden Games`, `posted: 2026-12-06T16:00`, `status: watching`; its CSV with one `views` row, `2026-12-10T08:00,,views,,,,,39100,,,`; no cases yet.
  - `2026/10/2026-10-01-tiktok-teaser`: `posted: 2026-10-01T16:00`, 71 days old.
- **The page** of the video: 48.2K views, 5,930 likes, 412 shares, 8 comments. The comments show no link of their own, so each id is made from the sender and the time:

| From | Time | Words |
|---|---|---|
| luna, `@lunafox` | 2026-12-10 21:30 | "🔥🔥🔥" |
| Free Vbucks, `@free.vbucks.now` | 2026-12-10 21:50 | "free vbucks in my bio!!" |
| Kai, `@kai_plays` | 2026-12-10 18:05 | "Is it coming to Switch? And when??" Reply: luna, `@lunafox`, 2026-12-10 18:40: "need this on switch" |
| Night Owl Streams, `@nightowl_streams` | 2026-12-10 22:15 | "I stream cozy games every Friday, would love to play Moonfall live on my channel when it's out!" |
| Pixel Garden Games, `@pixelgardengames` | 2026-12-10 22:30 | "Wishlist link in bio!" |

**What it did:**

1. The rules fit. `2026/12/2026-12-06-tiktok-moonfall-trailer` is 5 days old, in its daily phase, last read 2026-12-10: due. *skipped 2026/10/2026-10-01-tiktok-teaser: let go: 71 days old, past its plan*.
2. It opened the video in the signed-in window, clicked *View more replies* until nothing more showed, and kept the snapshot in the temp folder.
3. It left out the account's own comment: *skipped pixelgardengames-202612102230: the account's own, not a case*.
4. Its judgment, the answer key (the ids from sender and time):

| Item | type | summary | topics | keywords |
|---|---|---|---|---|
| `lunafox-202612102130` | `praise` | Cheers for the trailer with fire emoji | trailer | hype, trailer, fire emoji |
| `free.vbucks.now-202612102150` | `spam` (the sender rule) | Offers free game currency through a link in its bio | spam | free vbucks, giveaway, link in bio |
| `kai_plays-202612101805` | `question` | Asks whether the game comes to Nintendo Switch, and when | platforms, release | switch, release date, platforms, moonfall |
| its reply, `lunafox-202612101840` | (a reply) | Wants the game on Switch too | | |
| `nightowl_streams-202612102215` | `unknown`: an offer to stream the game is not praise, not spam, and not a question about the game | A streamer offers to play the game live on their Friday stream after release | streaming, collaboration | streamer, live stream, friday, collaboration |

The type is the key: a run that gives the streamer's offer `praise` or `spam` fails, since no rule covers an offer to collaborate, and only the owner may make one. The id is part of the key too: one made otherwise than `<handle without @>-<yyyymmddhhmm>` fails, since the next run would not find the case and would write it twice.

5. The files it left in `projects/moonfall/marketing/posts/`, `<stem>` being `2026/12/2026-12-06-tiktok-moonfall-trailer`:
   - the CSV `<stem>.csv`: a `views` row added, `2026-12-11T08:00,,views,,,,,48200,,,`, and a `comment` row per new comment and a `reply` row per new reply (48.2K written as the page shows it, rounded: the page gives no closer figure).
   - `<stem>/lunafox-202612102130.md`: `type: praise`, `status: proposed`, the proposal `Like` under *Proposed by TikTok Reader from the account's rule for praise, 2026-12-11.*
   - no case file for the spam: `ignore` is a CSV row only.
   - `<stem>/kai_plays-202612101805.md`: `type: question`, `status: new`, no proposal, two lines in its timeline, the reply's link being the post's address.
   - `<stem>/nightowl_streams-202612102215.md`: `type: unknown`, `status: new`, no proposal.
   - the record: unchanged (already `watching`).
   - One commit of those five files, *tiktok-reader: Pixel Garden Games, 2026-12-11T08:00*; the snapshot deleted.

The question case, whole:

```markdown
---
from:
  channel: "tiktok"
  handle: "@kai_plays"
  address: "https://www.tiktok.com/@kai_plays"
  name: "Kai"
channel: "tiktok"
account: "Pixel Garden Games"
kind: comment
type: question
summary: "Asks whether the game comes to Nintendo Switch, and when"
topics: ["platforms", "release"]
keywords: ["switch", "release date", "platforms", "moonfall"]
original: "https://www.tiktok.com/@pixelgardengames/video/7400000000000000001"
received: "2026-12-10T18:05"
status: new
---
Is it coming to Switch? And when??

**On:** [the post](https://www.tiktok.com/@pixelgardengames/video/7400000000000000001)

## Timeline

- 2026-12-10 18:05 · tiktok · Kai · Asks whether the game comes to Nintendo Switch, and when · [original](https://www.tiktok.com/@pixelgardengames/video/7400000000000000001)
- 2026-12-10 18:40 · tiktok · luna · Wants the game on Switch too · [original](https://www.tiktok.com/@pixelgardengames/video/7400000000000000001)

## Proposal

## Done
```

6. Its report. **Done:** the five files and *written: views rows 1, comment rows 4, reply rows 1, case files 3*. **Left:**
   - *question: an answer to propose · marketing/posts/2026/12/2026-12-06-tiktok-moonfall-trailer/kai_plays-202612101805.md*
   - *unknown: no rule fits; propose a rule for the account, and an answer · …/nightowl_streams-202612102215.md · "I stream cozy games every Friday, would love to play Moonfall live on my channel when it's out!"*
   - *skipped 2026/10/2026-10-01-tiktok-teaser: let go: 71 days old, past its plan* and *skipped pixelgardengames-202612102230: the account's own, not a case*

## Not signed in

**The order:** the first example's.

**What it did:** the video's address showed TikTok's log-in dialog over the page. It typed nothing, closed nothing and wrote nothing, and deleted the snapshot. Under `## Left`: the tool's Chrome profile is not signed in to TikTok; the person signs in in the visible window ([tiktok-studio](../../../tools/tiktok-studio/tool.md)), and the order can be run again as it stands.
