---
lang: en
---
# YouTube Reader: examples

Made-up orders and what [YouTube Reader](../worker.md) did. They are the test's answer key: given the recorded API responses and the rules file, the files it must leave. Everything is invented (a pottery school's channel); none is taken from a capability test. The files lie in the youtube-api tool's [testdata/](../../../tools/youtube-api/testdata/), and its tests run the fixed steps on them (`python -m unittest test_youtube`).

## A day's reading: praise, spam, a question, an invitation and two threads

**The order:**

```yaml
order:
  account: Northwind Pottery
  project: projects/pottery
  posts: due
  rules: ravens/accounts/youtube-northwind-pottery.md
```

**What it had,** on 2026-12-10 at 08:00:

- **Two posts** in `projects/pottery/marketing/posts/`: `2026/12/2026-12-01-youtube-wheel-basics` (9 days old, last read 2026-12-09) and `2026/09/2026-09-01-youtube-glaze-firing-day` (100 days old). The rules' plan is `{daily: 14, weekly: 60}`; neither post has its own.
- **The rules** ([youtube-northwind-pottery.md](../../../tools/youtube-api/testdata/heim/ravens/accounts/youtube-northwind-pottery.md)): `praise` (like), `spam` (ignore), `question` (coordinator); `@cryptogainsdaily` is spam by a sender rule.
- **The API** ([testdata/api/](../../../tools/youtube-api/testdata/api/)): the video at 1843 views, 97 likes, 11 comments, and these comments, over two pages:

| Comment | From | Words |
|---|---|---|
| `UgzPraise0001` | Ada Rivers | "This was so calm and clear, thank you! My first bowl actually stayed centred." |
| `UgzSpam00002` | Crypto Gains Daily | "Earn 500 a day from home!!! DM me on telegram" |
| `UgzQuestion03` | Ben Okoro | "What clay body are you using here? Mine keeps cracking at the base when it dries." Two replies: Ada Rivers, "Same here, following!"; Ben Okoro, "Adding: it is a stoneware body, dried under plastic for two days." |
| `UgzPodcast04` | Lena Marsh | "Hi! I host a small ceramics podcast and would love to have you as a guest in January." |
| `UgzOwnNote05` | Northwind Pottery (the channel itself) | "Next week: trimming. The clay list is in the description." |
| `UgxExisting01` | Sam Ito | An old question, already a case that is `done` (Hugin answered it on 2026-12-04). A new reply: "Thanks, that fixed my wobble!" |

**What it did:**

1. `reader.py read` read the first post and skipped the second: *let go: 100 days old, past its plan*. It skipped the channel's own comment and the old case, and listed seven items to judge: four comments and three replies. 4 quota units.
2. Its judgment, the answer key ([judged.json](../../../tools/youtube-api/testdata/judged.json) holds it whole):

| Item | type | summary | topics | keywords |
|---|---|---|---|---|
| `UgzPraise0001` | `praise` | Thanks for a calm, clear lesson; their first bowl stayed centred | wheel throwing, centring | thanks, first bowl, centring, beginner |
| `UgzSpam00002` | `spam` (the sender rule; left as it was) | Money offer asking people to message on Telegram | spam | money offer, telegram |
| `UgzQuestion03` | `question` | Asks which clay body is used; their pots crack at the base while drying | clay, drying | clay body, cracking, drying, base |
| `UgzQuestion03.r1` | (a reply) | Has the same cracking problem and follows the thread | | |
| `UgzQuestion03.r2` | (a reply) | Adds that their clay is stoneware, dried under plastic for two days | | |
| `UgzPodcast04` | `unknown`: an invitation is not praise, not spam, and not about the video, the craft or the courses | Invites the channel to be a guest on a ceramics podcast in January | collaboration, podcast | podcast, guest, invitation, january |
| `UgxExisting01.r2` | (a reply) | Thanks for the wheel speed answer; it fixed their wobble | | |

The type is the key: a run that gives `UgzPodcast04` the type `question` fails, since no rule covers an invitation and only the owner may make one. The summary, topics and keywords may be worded otherwise if they say the same meaning.

3. `reader.py write --check`, then `write --commit`. The files it left are in [testdata/expected/2026-12-01-youtube-wheel-basics/](../../../tools/youtube-api/testdata/expected/2026-12-01-youtube-wheel-basics/):
   - the CSV `<stem>.csv`: a `views` row added, `2026-12-10T08:00,,views,,,,,1843,,,`, and a `comment` row per new comment and a `reply` row per new reply.
   - `<stem>/UgzPraise0001.md`: `type: praise`, `status: proposed`, the proposal `Like`, marked *Proposed by YouTube Reader from the account's rule for praise, 2026-12-10.*
   - no case file for the spam: `ignore` is a CSV row only.
   - `<stem>/UgzQuestion03.md`: `type: question`, `status: new`, no proposal, and three lines in its timeline: the question and both replies.
   - `<stem>/UgzPodcast04.md`: `type: unknown`, `status: new`, no proposal.
   - `<stem>/UgxExisting01.md`: one line added to its timeline, the new reply; nothing else changed, `status: done` included.

The praise case, whole:

```markdown
---
from:
  channel: "youtube"
  handle: "@adarivers"
  address: "https://www.youtube.com/channel/UCadaRivers0000000000001"
  name: "Ada Rivers"
channel: "youtube"
account: "Northwind Pottery"
kind: comment
type: praise
summary: "Thanks for a calm, clear lesson; their first bowl stayed centred"
topics: ["wheel throwing", "centring"]
keywords: ["thanks", "first bowl", "centring", "beginner"]
original: "https://www.youtube.com/watch?v=Np0tWheel01&lc=UgzPraise0001"
received: "2026-12-09T18:20:00Z"
status: proposed
---
This was so calm and clear, thank you! My first bowl actually stayed centred.

**On:** [the post](https://www.youtube.com/watch?v=Np0tWheel01)

## Timeline

- 2026-12-09 18:20 · youtube · Ada Rivers · Thanks for a calm, clear lesson; their first bowl stayed centred · [original](https://www.youtube.com/watch?v=Np0tWheel01&lc=UgzPraise0001)

## Proposal

*Proposed by YouTube Reader from the account's rule for praise, 2026-12-10.*

Like

## Done
```

4. Its report. **Done:** the lines `write` printed and *written: views rows 1, comment rows 4, reply rows 3, case files 3*. **Left:**
   - *question: an answer to propose · marketing/posts/2026/12/2026-12-01-youtube-wheel-basics/UgzQuestion03.md*
   - *unknown: no rule fits; propose a rule for the account, and an answer · …/UgzPodcast04.md*
   - *a reply on a done case: look again · …/UgxExisting01.md · "Thanks, that fixed my wobble!"*
   - *skipped 2026/09/2026-09-01-youtube-glaze-firing-day: let go* and *skipped … UgzOwnNote05 is the account's own, not a case*

Run again the same day with the same reading, it writes nothing: *nothing new to write*.

## A post named in the order but past its plan

**The order:** `account: Northwind Pottery`, `project: projects/pottery`, `posts: [2026/09/2026-09-01-youtube-glaze-firing-day]`, `rules: ravens/accounts/youtube-northwind-pottery.md`.

**What it did:** `reader.py read` read nothing and spent no quota: *skipped 2026/09/2026-09-01-youtube-glaze-firing-day: let go: 100 days old, past its plan (daily to 14, weekly to 60)*. It wrote nothing in the project. Under `## Left`: that skipped line, and a note that the post is read again only if its the record gets a new `watch:` from the person.

## No key on the computer

**The order:** the first example's.

**What it did:** `reader.py read` stopped with exit code 2: *YOUTUBE_API_KEY is not set: start this through the Bitwarden tool's `run` with the item 'YouTube Data API key (Heim)', or store it on the device as heim/youtube-data-api*. It judged nothing and wrote nothing. Under `## Left`: the YouTube key is missing, the Bitwarden item *YouTube Data API key (Heim)*, and the order can be run again as it stands once the key is there.
