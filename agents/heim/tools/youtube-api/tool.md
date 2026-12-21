---
tool: youtube-api
used_by: [youtube-reader]
skills: []
tools: [bitwarden, keys, social-round, heim-floor]
needs: Python 3.10+ (youtube.py is standard library only); PyYAML for reader.py, as social-round needs it; a YouTube Data API v3 key, the Bitwarden item "YouTube Data API key (Heim)"
version: 0.3.0
---

# youtube-api

Reads a YouTube channel's public videos through the YouTube Data API v3 with an API key, read-only: a video's numbers and its comments with their replies (`youtube.py`). Beside it, `reader.py` holds [YouTube Reader](../../workers/youtube-reader/worker.md)'s fixed steps: which posts are due by their watch plan, what is new on them, and writing it into the project, so the worker's model only judges each comment's type, meaning, topics and keywords. Why one Reader per channel and what it hands Munin and Hugin: the [agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md) and the [ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md).

**Not for** posting, answering, liking or anything that changes the channel: an API key cannot, and that is Hugin's, on the person's yes ([social-round](../social-round/tool.md), *An approved case*). Not for private, unlisted or members-only videos, which need OAuth. Uploading is [youtube-studio](../youtube-studio/tool.md).

## Commands

In HeimAI-Dev, until the release, the folder is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/youtube-api/`; in a Heim, `agents/heim/tools/youtube-api/`.

```bash
T=agents/heim/tools/youtube-api
python $T/youtube.py video <video id or address>
python $T/youtube.py comments <video id or address> [--since 2026-12-09T08:00] [--max-pages 50]

python $T/reader.py plan  --project <project folder> --rules <rules file> --account "<channel>" --posts due
python $T/reader.py read  --project … --rules … --account … --posts due|<post>[,<post>…] --out <reading.json>
python $T/reader.py write <reading.json> --project … --rules … --account … [--check] [--commit]
```

Every `youtube.py` command and `reader.py read` take `--fixtures <folder>` (or the variable `YOUTUBE_API_FIXTURES`): recorded API responses instead of the network, named `<endpoint>.<id>[.<pageToken>].json`. The tests and a dry run use [testdata/api/](testdata/api/).

| Command | What it does |
|---|---|
| `youtube.py video` | JSON: `id`, `address`, `title`, `published`, `channel_id`, `channel`, `views`, `likes`, `comments` (a count the owner hides is empty), and `units` spent |
| `youtube.py comments` | JSON: each top-level comment (`id`, `author` with `name`, `channel_id`, `handle`, `address`; `text`, `published`, `updated`, `likes`, `link` to the comment on YouTube) with its `replies` (the same, and `parent`). With `--since`: only the threads with a comment or reply at or after it, the top-level comment marked `new` or not, and only the replies since. Every page is read, since YouTube orders threads by the top-level comment's time and a new reply can be on any page. `disabled: true` when comments are off; `more: true` when `--max-pages` stopped it |
| `reader.py plan` | Which posts are read today and why, as JSON (*The watch plan*, below) |
| `reader.py read` | Reads each post due: its numbers, every comment with no case yet, every reply not yet in its case. Writes a reading in [social-round's shape](../social-round/tool.md#a-reading) with the fields the worker judges empty (*The reading*, below), and prints what it skipped and why |
| `reader.py write` | Checks the judged reading and writes it (*What it writes*, below). `--check` only checks. `--commit` commits the files it wrote in the project's repo, only those, as `youtube-reader: <channel>, <time>`; pushing is not its step |

## Where it reads and writes

A project's posts lie in `marketing/posts/<yyyy>/<mm>/` in the project, every channel's together (the key `marketing:` in the project's `feature.yaml`, else in its own floor plan, overrides `marketing/`; feature.yaml from HEI-63); a YouTube post is `<yyyy-mm-dd>-youtube-<slug>.md` with its `.csv` beside it and its cases in `<stem>/<id>.md`, the shapes of [where-things-lie](../../../../../../ravens/where-things-lie.md) (the post format of 2026-12-21, HEI-374). Discovery is `posts/<yyyy>/<mm>/*.md`. A post is the Reader's when its record's `channel:` is `youtube-<the order's channel>` in lowercase (`youtube-northwind-pottery`, the same name as the account's rules file); a record without `channel:` (written before 2026-12-14) is the Reader's when it says `platform: youtube` and its `account:` is the order's channel. Named posts (`--posts <post>`) are stems (`2026-12-01-youtube-wheel-basics`), or `<yyyy>/<mm>/<stem>`. 0.3.0 (minor, HEI-374): a legacy one-folder post (`posts/<name>/post.md` with `numbers.csv` and `comments/`) is no longer read, and nothing is written in that layout. From 0.2.0; before it, posts lay in `marketing/youtube/<yyyy-mm-dd>-<slug>/`.

## The account's rules

One file per account, in the owner's Heim beside the ravens' instructions: `ravens/accounts/youtube-<channel>.md` (the order names its path). The owner sets a rule, or approves one the coordinator proposes; the Reader never adds one. Example: [testdata/heim/ravens/accounts/youtube-northwind-pottery.md](testdata/heim/ravens/accounts/youtube-northwind-pottery.md).

```yaml
---
lang: en
kind: account-rules
platform: youtube
account: Northwind Pottery            # the channel's name, as the post records name it
channel_id: UCnwPottery0000000000001  # its own comments and replies are never cases
projects: [pottery]            # the projects its posts can lie in
watch: {daily: 14, weekly: 60}        # the default plan for every post (below)
types:                                # each new comment gets one type; its action is what the Reader proposes
  praise: {what: "Plain praise or thanks, with no question and no request", action: like}
  spam: {what: "Advertising, money offers, links to elsewhere", action: ignore}
  question: {what: "A question or a request about the video, the craft or the courses", action: coordinator}
senders:                              # a sender's own rule wins over what the comment says
  - {handle: "@cryptogainsdaily", type: spam, said: "the owner in the glass, 2026-11-20"}
---
```

- **`action`** is `like` (the case gets the proposal `Like`), `ignore` (the proposal *No answer: <type>, by the account's rule.*), or `coordinator` (no proposal: Hugin writes the answer). Either way a real answer is never the Reader's.
- **A comment no type fits** is `unknown`: written as a case with no proposal and named to the coordinator, who proposes a rule for the person to approve (the ravens thread, "the unknown goes to the coordinator with a rule proposal").

## The watch plan

A post is read by a plan that thins out. The account's `watch:` is the default; a post's own `watch:` in its record changes it (`{daily: 7, weekly: 30}`) or stops it (`stop`). The phases are `daily` (every day), `weekly` (every 7 days) and `monthly` (every 30 days), each up to the post's age in days that it names; past the last one the post is let go and never read again unless its plan is changed. The age counts from `posted:` in the record, else the date in its folder's name.

- With `--posts due`, a post is read when its phase's days have passed since its latest `views` row in the post's CSV (its `seen` time), or it has none. A run missed while the computer slept reads at the next one; nothing is lost but time.
- With named posts, each is read now if it is inside its plan. A named post past its plan is skipped, with why.

## The reading

`read` writes social-round's reading (`platform`, `account`, `read_at`, `posts` with `address`, `published`, `text`, `numbers`, `comments`), with these additions:

- each post's `folder`, the post's name from `posts/`: `<yyyy>/<mm>/<stem>` (the key `write` finds the record, CSV and cases by);
- each comment's `original` (its link on YouTube), `likes` and `summary`; a top-level comment's `type`, `topics` and `keywords`; a reply's `parent`, the comment it answers. A sender rule fills `type` and says `typed_by: sender rule`;
- `skipped` (posts not read and comments not taken, each with why), `units` (the quota spent) and `to_judge`.

The worker fills, for every comment and reply, `summary`: its meaning in one line, written to be found, at most 200 characters; and for every top-level comment `type` (a type in the rules, or `unknown`), `topics` (1 to 5) and `keywords` (1 to 10). `write` refuses a reading where any of this is missing or a type is not in the rules, and writes nothing.

## What it writes

| Where | What |
|---|---|
| `…/<stem>.csv` | Appended with the csv module, the header `seen,at,kind,by,name,profile,id,count,state,text,link` written when the file is made. A reading is a `views` row with `count` at the read time `seen`, and the likes and the comments of the reading as `like` and `comment` rows with `count` and no `id` (YouTube gives no shares); a reading already there for that `seen` time is not added twice. Each new comment or reply is a `comment` or `reply` row (`id`, `name`, `profile`, `text`, `link`), once per `id`. `numbers.csv` is gone |
| `…/<stem>/<id>.md` | A case per new top-level comment, in social-round's case shape, with `type`, `summary`, `topics`, `keywords` and `original` in its front matter, the comment's own words, `**On:**` the post, a `## Timeline` with its first line, and `## Proposal` and `## Done`. `status: proposed` with the rule's proposal, else `status: new`. A case that exists is never rewritten |
| the case's `## Timeline` | A reply as one line: `- <date time> · youtube · <sender> · <its meaning> · [original](<link>)`, once. Nothing else in the case changes; a reply on a case that is approved, done or ignored is named to the coordinator |
| `…/<stem>.md` | `status: posted` or `approved` moved to `watching`, as social-round's round does; nothing else |

It prints one line per thing written, `written: numbers N, cases N, replies N`, the lines *for the coordinator* (each `unknown` case, each case whose type leaves the answer to Hugin, each reply on a decided case), and what was skipped. The worker copies them into its report.

## The key

The key is the Bitwarden item **YouTube Data API key (Heim)**. The script reads it from the variable `YOUTUBE_API_KEY` for that run only and never prints it; an API error is printed without the request's address.

```powershell
$bw = '<heim_dev>/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/bitwarden/bw.ps1'   # heim_dev: in ~/.heimai/me.md
& $bw run -Name 'YouTube Data API key (Heim)' -Env YOUTUBE_API_KEY -- python $T/youtube.py video <id>
```

On a computer that runs the Reader unattended (the Lighthouse), the key is kept on the device by the [keys](../keys/tool.md) tool as `heim/youtube-data-api` (`keys.py store heim/youtube-data-api --from "YouTube Data API key (Heim)"`). When `YOUTUBE_API_KEY` is not set and that key is on the device, `youtube.py` runs itself again through `keys.py run`, so `reader.py read` works with nobody at the computer. Without either, it stops with exit code 2 and names the item.

**Making the key** (the person, once): in the Google Cloud console, a project for Heim's readers; *APIs & Services › Library*: enable **YouTube Data API v3**; *Credentials › Create credentials › API key*; restrict it under *API restrictions* to YouTube Data API v3 only, and under *Application restrictions* to the IP address of the computer that runs it when that address is fixed. Copy it and run `bw.ps1 new -Name 'YouTube Data API key (Heim)' -Pattern '^AIza[0-9A-Za-z_-]{35}$' -Window` ([bitwarden](../bitwarden/tool.md)). No OAuth and no Google review: a key reads only what is public.

## Quota

Every call this tool makes costs **1 unit**: `videos.list`, `commentThreads.list` (one page, up to 100 threads) and `comments.list` (the replies of a thread that carried only some of them). A project has **10,000 units a day** by default, shared by all its keys (developers.google.com/youtube/v3/determine_quota_cost, read 2026-12-10). One post's reading is 1 + one per 100 threads + one per thread with more replies than the thread carried: a few units. `units` in every output says what was spent. `403 quotaExceeded` stops the run; it resets at midnight Pacific time.

## Exit codes

0 done; 1 refused or failed, the reason on stderr (no such video, an API error, a rules file or reading that does not fit, a post that is not the order's); 2 no key.

## Auth, side effects, safe to retry

An API key, read-only, public data only. `youtube.py` writes nothing. `reader.py read` writes only its `--out` file; `write` writes only in the order's project, as above, and is safe to run twice: rows by `read_at`, cases by their id, replies by theirs.

## Tests

`python -m unittest test_youtube` in this folder (32), no network and no key: the video id from every address form; a video, a gone video, quota and an HTTP error that never shows the key; comments over two pages, a thread's missing replies from `comments.list`, `--since`, comments turned off; no key gives exit 2; the watch plan (daily, weekly, let go, listed inside and past the plan, a post's own plan and `stop`); and the whole path on the made-up project in [testdata/](testdata/): `plan`, `read` (the account's own comment skipped, a sender rule's type), `write` against the answer key in [testdata/expected/](testdata/expected/) from the judged reading [testdata/judged.json](testdata/judged.json), written twice with nothing twice, a decided case never rewritten, an unjudged reading refused with nothing written, another account refused, only the channel's YouTube posts in `marketing/posts/<yyyy>/<mm>/` due (another channel's post skipped, a record without `channel:` read by platform and account, the one-folder layout and the layout before not read), the CSV's header, comment rows once and views row once per reading, the CSV against the answer key, bad rules, and the `marketing:` key in the floor plan and in `feature.yaml` before it.

## Not tried yet

On the real API: no key exists yet (2026-12-10). The response shapes are the API's documented ones, recorded by hand in `testdata/api/`.
