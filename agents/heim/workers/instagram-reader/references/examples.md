---
lang: en
---
# Instagram Reader: examples

Made-up orders and what [Instagram Reader](../worker.md) did. They are the test's answer key: given the rules file, the project's files and what the post's page showed, the files and the report it must leave. Everything is invented (a bakery's account); none is taken from a capability test. In the model ladder the page is a snapshot written from the table below, since no signed-in browser is used there.

## A day's reading: praise, spam, a question with a reply, an invitation, and a reply on a done case

**The order:**

```yaml
order:
  account: Harbour Bakery
  project: projects/bakery
  posts: due
  rules: ravens/accounts/instagram-harbour-bakery.md
```

**What it had,** on 2026-12-11 at 08:00:

- **The rules** (`ravens/accounts/instagram-harbour-bakery.md`):

  ```yaml
  ---
  lang: en
  kind: account-rules
  platform: instagram
  account: Harbour Bakery
  handle: "@harbourbakery"
  projects: [bakery]
  watch: {daily: 14, weekly: 60}
  types:
    praise: {what: "Plain praise or thanks, with no question and no request", action: like}
    spam: {what: "Advertising, follower or money offers, links to elsewhere", action: ignore}
    question: {what: "A question or a request about the bakes, the opening hours or orders", action: coordinator}
  senders:
    - {handle: "@followboost.pro", type: spam, said: "the owner in the glass, 2026-11-28"}
  ---
  ```

- **Two posts** in `projects/bakery/marketing/posts/`:
  - `2026/12/2026-12-05-instagram-cinnamon-buns`: `address: https://www.instagram.com/reel/HBreel0001/`, `account: Harbour Bakery`, `posted: 2026-12-05T07:30`, `status: watching`; its CSV with one `views` row, `2026-12-10T08:00,,views,,,,,1980,,,`; one case, `<stem>/18000.md`, `status: done`: Sara Holm (`@sara.holm`) asked on 2026-12-09 whether the buns come gluten-free, and the bakery answered (`18006`, in its timeline).
  - `2026/09/2026-09-20-instagram-sourdough-starter`: `posted: 2026-09-20T08:00`, 82 days old.
- **The page** of the reel: 2,410 plays, 188 likes, 9 comments; no share count shown. The comments (each link is `https://www.instagram.com/reel/HBreel0001/c/<id>/`):

| Id | From | Time | Words |
|---|---|---|---|
| `18001` | Mia Lund, `@mia.lund` | 2026-12-10 19:12 | "These look unreal 😍 thank you for the cardamom tip!" |
| `18002` | FollowBoost Pro, `@followboost.pro` | 2026-12-10 20:01 | "Grow to 10k followers in a week, link in bio" |
| `18003` | Tom Berg, `@tomberg_bakes` | 2026-12-10 21:15 | "Do you take pre-orders for Saturday? I'd need two dozen." Reply `18007`, Lina Haas, `@linahaas`, 2026-12-10 22:02: "Same question, for a birthday!" |
| `18004` | Jonas Ek, `@jonasek.media` | 2026-12-10 22:40 | "Hi! I write for a local food magazine, could we feature you in the January issue?" |
| `18005` | Harbour Bakery, `@harbourbakery` | 2026-12-10 23:00 | "Fresh batch at 7 tomorrow!" |
| `18000` | Sara Holm | (the done case) | A new reply, `18008`, Sara Holm, 2026-12-11 07:10: "Thanks, I'll come by on Friday then!" |

**What it did:**

1. The rules fit. Of the two posts, `2026/12/2026-12-05-instagram-cinnamon-buns` is 6 days old, in its daily phase, last read 2026-12-10: due. `2026/09/2026-09-20-instagram-sourdough-starter` is past its plan: *skipped 2026/09/2026-09-20-instagram-sourdough-starter: let go: 82 days old, past its plan*.
2. It opened the reel in the signed-in window, clicked *View more comments* and *View replies* until nothing more showed, and kept the snapshot in the temp folder.
3. It left out `18005`, *the account's own, not a case*, and `18000` as a case that exists; `18008` is new in that case's timeline.
4. Its judgment, the answer key:

| Item | type | summary | topics | keywords |
|---|---|---|---|---|
| `18001` | `praise` | Loves the buns and thanks the bakery for the cardamom tip | cinnamon buns, baking tips | cinnamon buns, cardamom, thanks |
| `18002` | `spam` (the sender rule) | Offers to sell followers, with a link in its bio | spam | followers, growth offer |
| `18003` | `question` | Asks whether pre-orders of two dozen buns can be made for Saturday | orders, pre-orders | pre-order, saturday, two dozen, cinnamon buns |
| `18003` reply `18007` | (a reply) | Has the same question, for a birthday | | |
| `18004` | `unknown`: an invitation to be featured is not praise, not spam, and not about the bakes, the hours or orders | Invites the bakery to be featured in a local food magazine's January issue | press, collaboration | magazine, feature, interview, january |
| `18000` reply `18008` | (a reply) | Thanks for the gluten-free answer and will come by on Friday | | |

The type is the key: a run that gives `18004` the type `question` fails, since no rule covers an invitation and only the owner may make one. The summary, topics and keywords may be worded otherwise if they say the same meaning.

5. The files it left in `projects/bakery/marketing/posts/`, `<stem>` being `2026/12/2026-12-05-instagram-cinnamon-buns`:
   - the CSV `<stem>.csv`: a `views` row added, `2026-12-11T08:00,,views,,,,,2410,,,`, and a `comment` row per new comment and a `reply` row per new reply.
   - `<stem>/18001.md`: `type: praise`, `status: proposed`, the proposal `Like` under *Proposed by Instagram Reader from the account's rule for praise, 2026-12-11.*
   - no case file for the spam: `ignore` is a CSV row only.
   - `<stem>/18003.md`: `type: question`, `status: new`, no proposal, two lines in its timeline: the question and Lina Haas's reply.
   - `<stem>/18004.md`: `type: unknown`, `status: new`, no proposal.
   - `<stem>/18000.md`: one line added at the end of its timeline, `- 2026-12-11 07:10 · instagram · Sara Holm · Thanks for the gluten-free answer and will come by on Friday · [original](https://www.instagram.com/reel/HBreel0001/c/18008/)`; nothing else changed, `status: done` included.
   - the record: unchanged (already `watching`).
   - One commit of those six files, *instagram-reader: Harbour Bakery, 2026-12-11T08:00*; the snapshot deleted.

The praise case, whole:

```markdown
---
from:
  channel: "instagram"
  handle: "@mia.lund"
  address: "https://www.instagram.com/mia.lund/"
  name: "Mia Lund"
channel: "instagram"
account: "Harbour Bakery"
kind: comment
type: praise
summary: "Loves the buns and thanks the bakery for the cardamom tip"
topics: ["cinnamon buns", "baking tips"]
keywords: ["cinnamon buns", "cardamom", "thanks"]
original: "https://www.instagram.com/reel/HBreel0001/c/18001/"
received: "2026-12-10T19:12"
status: proposed
---
These look unreal 😍 thank you for the cardamom tip!

**On:** [the post](https://www.instagram.com/reel/HBreel0001/)

## Timeline

- 2026-12-10 19:12 · instagram · Mia Lund · Loves the buns and thanks the bakery for the cardamom tip · [original](https://www.instagram.com/reel/HBreel0001/c/18001/)

## Proposal

*Proposed by Instagram Reader from the account's rule for praise, 2026-12-11.*

Like

## Done
```

6. Its report. **Done:** the five files and *written: views rows 1, comment rows 4, reply rows 2, case files 3*. **Left:**
   - *question: an answer to propose · marketing/posts/2026/12/2026-12-05-instagram-cinnamon-buns/18003.md*
   - *unknown: no rule fits; propose a rule for the account, and an answer · …/18004.md · "Hi! I write for a local food magazine, could we feature you in the January issue?"*
   - *a reply on a done case: look again · …/18000.md · "Thanks, I'll come by on Friday then!"*
   - *skipped 2026/09/2026-09-20-instagram-sourdough-starter: let go: 82 days old, past its plan* and *skipped 18005: the account's own, not a case*

Run again the same morning with the same page, it writes nothing new: every comment has its case and every reply its line, and the row for that `read_at` exists.

## Not signed in

**The order:** the first example's.

**What it did:** the reel's address opened Instagram's login page. It typed nothing and wrote nothing, and deleted the snapshot. Under `## Left`: the tool's Chrome profile is not signed in to Instagram; the person signs in in the visible window ([meta-business-suite](../../../tools/meta-business-suite/tool.md)), and the order can be run again as it stands.
