---
lang: en
---
# LinkedIn Reader: examples

Made-up orders and what [LinkedIn Reader](../worker.md) did. They are the test's answer key: given the rules file, the project's files and what the post's page showed, the files and the report it must leave. Everything is invented (an architecture studio's page); none is taken from a capability test. In the model ladder the page is a snapshot written from the table below, since no signed-in browser is used there.

## A day's reading: praise, a sales pitch, a question with a reply, and an interview request

**The order:**

```yaml
order:
  account: Fjordline Architects
  project: projects/studio
  posts: due
  rules: ravens/accounts/linkedin-fjordline-architects.md
```

**What it had,** on 2026-12-11 at 08:00:

- **The rules** (`ravens/accounts/linkedin-fjordline-architects.md`):

  ```yaml
  ---
  lang: en
  kind: account-rules
  platform: linkedin
  account: Fjordline Architects
  handle: "company/fjordline-architects"
  projects: [studio]
  watch: {daily: 14, weekly: 60}
  types:
    praise: {what: "Congratulations, praise or thanks, with no question and no request", action: like}
    spam: {what: "Sales pitches, lead or service offers, links to elsewhere", action: ignore}
    question: {what: "A question about the studio's projects, its work or its open positions", action: coordinator}
  senders: []
  ---
  ```

- **Two posts** in `projects/studio/marketing/posts/`:
  - `2026/12/2026-12-04-linkedin-library-competition`: `address: https://www.linkedin.com/feed/update/urn:li:activity:7000000000000000001/`, `account: Fjordline Architects`, `posted: 2026-12-04T09:00`, `status: watching`; its CSV with one `views` row, `2026-12-10T08:00,,views,,,,,4920,,,`; no cases yet.
  - `2026/08/2026-08-15-linkedin-summer-pavilion`: `posted: 2026-08-15T10:00`, 118 days old.
- **The page** of the post, as its admin sees it: 5,860 impressions, 212 reactions, 9 reposts, 6 comments. The comments (each link is the post's address with `?commentId=<id>`):

| Id | From | Time | Words |
|---|---|---|---|
| `101` | Helena Voss, `in/helenavoss` | 2026-12-10 10:05 | "Congratulations to the whole team, well deserved!" |
| `102` | Sam Reed, `in/samreed-growth` | 2026-12-10 11:40 | "We help architecture firms get 30 qualified leads a month. Open to a quick call?" |
| `103` | Amir Haddad, `in/amirhaddad` | 2026-12-10 13:15 | "Will the library hold public workshops during construction? Our school would love to visit." Reply `106`, Helena Voss, `in/helenavoss`, 2026-12-10 14:00: "That would be wonderful for students." |
| `104` | Clara Moen, `in/claramoen` | 2026-12-10 16:30 | "I write about Nordic library design for an architecture magazine; could I interview your lead architect in January?" |
| `105` | Fjordline Architects, `company/fjordline-architects` | 2026-12-10 17:00 | "Thank you all! More drawings next week." |

**What it did:**

1. The rules fit. `2026/12/2026-12-04-linkedin-library-competition` is 7 days old, in its daily phase, last read 2026-12-10: due. *skipped 2026/08/2026-08-15-linkedin-summer-pavilion: let go: 118 days old, past its plan*.
2. It opened the post in the signed-in window, clicked *Load more comments* and *See more* until nothing more showed, and kept the snapshot in the temp folder.
3. It left out `105`, *the account's own, not a case*.
4. Its judgment, the answer key:

| Item | type | summary | topics | keywords |
|---|---|---|---|---|
| `101` | `praise` | Congratulates the team on the library competition win | competition, library | congratulations, library competition |
| `102` | `spam` (by the type's `what`: a sales pitch; no sender rule) | Offers lead generation for architecture firms and asks for a call | spam, sales | leads, sales pitch, call |
| `103` | `question` | Asks whether the library will hold public workshops during construction that a school could visit | library, workshops | public workshops, construction, school visit |
| `103` reply `106` | (a reply) | Supports the idea of workshops for students | | |
| `104` | `unknown`: an interview request is not praise, not spam, and not a question about the studio's projects, work or positions | A magazine writer asks to interview the lead architect in January about Nordic library design | press, interview | interview, magazine, lead architect, january |

The type is the key: a run that gives `104` the type `question` fails, since a press request is no rule's, and only the owner may make one.

5. The files it left in `projects/studio/marketing/posts/`, `<stem>` being `2026/12/2026-12-04-linkedin-library-competition`:
   - the CSV `<stem>.csv`: a `views` row added, `2026-12-11T08:00,,views,,,,,5860,,,`, and a `comment` row per new comment and a `reply` row per new reply.
   - `<stem>/101.md`: `type: praise`, `status: proposed`, the proposal `Like` under *Proposed by LinkedIn Reader from the account's rule for praise, 2026-12-11.*
   - no case file for the spam: `ignore` is a CSV row only.
   - `<stem>/103.md`: `type: question`, `status: new`, no proposal, two lines in its timeline.
   - `<stem>/104.md`: `type: unknown`, `status: new`, no proposal.
   - the record: unchanged (already `watching`).
   - One commit of those five files, *linkedin-reader: Fjordline Architects, 2026-12-11T08:00*; the snapshot deleted.

The unknown case, whole:

```markdown
---
from:
  channel: "linkedin"
  handle: "in/claramoen"
  address: "https://www.linkedin.com/in/claramoen/"
  name: "Clara Moen"
channel: "linkedin"
account: "Fjordline Architects"
kind: comment
type: unknown
summary: "A magazine writer asks to interview the lead architect in January about Nordic library design"
topics: ["press", "interview"]
keywords: ["interview", "magazine", "lead architect", "january"]
original: "https://www.linkedin.com/feed/update/urn:li:activity:7000000000000000001/?commentId=104"
received: "2026-12-10T16:30"
status: new
---
I write about Nordic library design for an architecture magazine; could I interview your lead architect in January?

**On:** [the post](https://www.linkedin.com/feed/update/urn:li:activity:7000000000000000001/)

## Timeline

- 2026-12-10 16:30 · linkedin · Clara Moen · A magazine writer asks to interview the lead architect in January about Nordic library design · [original](https://www.linkedin.com/feed/update/urn:li:activity:7000000000000000001/?commentId=104)

## Proposal

## Done
```

6. Its report. **Done:** the five files and *written: views rows 1, comment rows 4, reply rows 1, case files 3*. **Left:**
   - *question: an answer to propose · marketing/posts/2026/12/2026-12-04-linkedin-library-competition/103.md*
   - *unknown: no rule fits; propose a rule for the account, and an answer · …/104.md · "I write about Nordic library design for an architecture magazine; could I interview your lead architect in January?"*
   - *skipped 2026/08/2026-08-15-linkedin-summer-pavilion: let go: 118 days old, past its plan* and *skipped 105: the account's own, not a case*

## Not signed in

**The order:** the first example's.

**What it did:** the post's address opened LinkedIn's sign-in page. It typed nothing and wrote nothing, and deleted the snapshot. Under `## Left`: the tool's Chrome profile is not signed in to LinkedIn; the person signs in in the visible window ([linkedin-browser](../../../tools/linkedin-browser/tool.md)), and the order can be run again as it stands.
