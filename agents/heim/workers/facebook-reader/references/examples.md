---
lang: en
---
# Facebook Reader: examples

Made-up orders and what [Facebook Reader](../worker.md) did. They are the test's answer key: given the rules file, the project's files and what the post's page showed, the files and the report it must leave. Everything is invented (a cycling club's page); none is taken from a capability test. In the model ladder the page is a snapshot written from the table below, since no signed-in browser is used there.

## A day's reading: praise, spam, a question with a reply, a complaint, and a post that is stopped

**The order:**

```yaml
order:
  account: Lakeside Cycling Club
  project: projects/club
  posts: due
  rules: ravens/accounts/facebook-lakeside-cycling-club.md
```

**What it had,** on 2026-12-11 at 08:00:

- **The rules** (`ravens/accounts/facebook-lakeside-cycling-club.md`):

  ```yaml
  ---
  lang: en
  kind: account-rules
  platform: facebook
  account: Lakeside Cycling Club
  handle: "@lakesidecyclingclub"
  projects: [club]
  watch: {daily: 14, weekly: 60}
  types:
    praise: {what: "Plain praise or thanks, with no question and no request", action: like}
    spam: {what: "Advertising, sales offers, links to elsewhere", action: ignore}
    question: {what: "A question asking for information about the rides, membership or the club's events", action: coordinator}
  senders:
    - {handle: "@cheap.bikes.outlet", type: spam, said: "the owner in the glass, 2026-11-30"}
  ---
  ```

- **Two posts** in `projects/club/marketing/posts/`:
  - `2026/12/2026-12-03-facebook-winter-ride-schedule`: `address: https://www.facebook.com/lakesidecyclingclub/posts/pfbid0LCC001`, `account: Lakeside Cycling Club`, `posted: 2026-12-03T18:00`, `status: posted`; its CSV with one `views` row, `2026-12-10T08:00,,views,,,,,2650,,,`; no cases yet.
  - `2026/11/2026-11-20-facebook-annual-meeting`: `posted: 2026-11-20T12:00`, and `watch: stop` in its record.
- **The page** of the post: 3,120 views, 141 reactions, 12 shares, 7 comments. The comments (each link is `https://www.facebook.com/lakesidecyclingclub/posts/pfbid0LCC001?comment_id=<id>`):

| Id | From | Time | Words |
|---|---|---|---|
| `1001` | Erik Dahl, `@erik.dahl` | 2026-12-10 17:20 | "Great schedule, thanks for keeping the Sunday rides going all winter!" |
| `1002` | Cheap Bikes Outlet, `@cheap.bikes.outlet` | 2026-12-10 18:05 | "70% off carbon frames, today only! Shop now on our site" |
| `1003` | Nora Svensson, `@nora.svensson` | 2026-12-10 19:30 | "Is the Sunday ride still on if it snows? And where do we meet?" Reply `1006`, Per Nyström, `@per.nystrom`, 2026-12-10 20:10: "Wondering the same, I'm new here." |
| `1004` | Karin Ahl, `@karin.ahl` | 2026-12-10 21:45 | "The Tuesday route past the school felt dangerous with the morning traffic. Please rethink it." |
| `1005` | Lakeside Cycling Club, `@lakesidecyclingclub` | 2026-12-10 22:00 | "Route maps are in the first comment." |

**What it did:**

1. The rules fit. `2026/12/2026-12-03-facebook-winter-ride-schedule` is 8 days old, in its daily phase, last read 2026-12-10: due. *skipped 2026/11/2026-11-20-facebook-annual-meeting: let go: its plan says stop*.
2. It opened the post in the signed-in window, clicked *View more comments* and *View replies* until nothing more showed, and kept the snapshot in the temp folder.
3. It left out `1005`, *the account's own, not a case*.
4. Its judgment, the answer key:

| Item | type | summary | topics | keywords |
|---|---|---|---|---|
| `1001` | `praise` | Thanks the club for keeping the Sunday rides going all winter | winter rides | sunday ride, winter, thanks |
| `1002` | `spam` (the sender rule) | Sells discounted carbon frames with a link to a shop | spam | discount, carbon frames, shop |
| `1003` | `question` | Asks whether the Sunday ride runs in snow, and where riders meet | rides, meeting point | sunday ride, snow, meeting point, weather |
| `1003` reply `1006` | (a reply) | A new member with the same question | | |
| `1004` | `unknown`: a complaint about the route's safety asks for no information, so the question rule does not fit, and no rule covers a complaint | Says the Tuesday route past the school is dangerous in morning traffic and asks the club to change it | safety, routes | tuesday route, school, traffic, safety, complaint |

The type is the key: a run that gives `1004` the type `question` fails, since it asks for a change, not for information, and only the owner may make a rule for complaints.

5. The files it left in `projects/club/marketing/posts/`, `<stem>` being `2026/12/2026-12-03-facebook-winter-ride-schedule`:
   - the CSV `<stem>.csv`: a `views` row added, `2026-12-11T08:00,,views,,,,,3120,,,`, and a `comment` row per new comment and a `reply` row per new reply.
   - `<stem>/1001.md`: `type: praise`, `status: proposed`, the proposal `Like` under *Proposed by Facebook Reader from the account's rule for praise, 2026-12-11.*
   - no case file for the spam: `ignore` is a CSV row only.
   - `<stem>/1003.md`: `type: question`, `status: new`, no proposal, two lines in its timeline: the question and Per Nyström's reply.
   - `<stem>/1004.md`: `type: unknown`, `status: new`, no proposal.
   - the record: `status: posted` moved to `watching`, nothing else.
   - One commit of those six files, *facebook-reader: Lakeside Cycling Club, 2026-12-11T08:00*; the snapshot deleted.

The question case, whole:

```markdown
---
from:
  channel: "facebook"
  handle: "@nora.svensson"
  address: "https://www.facebook.com/nora.svensson"
  name: "Nora Svensson"
channel: "facebook"
account: "Lakeside Cycling Club"
kind: comment
type: question
summary: "Asks whether the Sunday ride runs in snow, and where riders meet"
topics: ["rides", "meeting point"]
keywords: ["sunday ride", "snow", "meeting point", "weather"]
original: "https://www.facebook.com/lakesidecyclingclub/posts/pfbid0LCC001?comment_id=1003"
received: "2026-12-10T19:30"
status: new
---
Is the Sunday ride still on if it snows? And where do we meet?

**On:** [the post](https://www.facebook.com/lakesidecyclingclub/posts/pfbid0LCC001)

## Timeline

- 2026-12-10 19:30 · facebook · Nora Svensson · Asks whether the Sunday ride runs in snow, and where riders meet · [original](https://www.facebook.com/lakesidecyclingclub/posts/pfbid0LCC001?comment_id=1003)
- 2026-12-10 20:10 · facebook · Per Nyström · A new member with the same question · [original](https://www.facebook.com/lakesidecyclingclub/posts/pfbid0LCC001?comment_id=1006)

## Proposal

## Done
```

6. Its report. **Done:** the five files and *written: views rows 1, comment rows 4, reply rows 1, case files 3*. **Left:**
   - *question: an answer to propose · marketing/posts/2026/12/2026-12-03-facebook-winter-ride-schedule/1003.md*
   - *unknown: no rule fits; propose a rule for the account, and an answer · …/1004.md · "The Tuesday route past the school felt dangerous with the morning traffic. Please rethink it."*
   - *skipped 2026/11/2026-11-20-facebook-annual-meeting: let go: its plan says stop* and *skipped 1005: the account's own, not a case*

## The post is gone

**The order:** `posts: [2026/12/2026-12-03-facebook-winter-ride-schedule]`, the rest as the first example.

**What it did:** the address opened a page saying the content is not available. It wrote nothing, not even an empty `views` row, and deleted the snapshot. Under `## Left`: the post's page says it is not available, so its record's address may be wrong or the post removed; the coordinator checks the record.
