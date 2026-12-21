---
tool: social-round
used_by: [hugin, munin]
skills: []
tools: [heim-floor, chain]
needs: Python 3.10+, PyYAML
version: 0.9.0
---

# social-round

The ravens' round, the process on the Lighthouse at its own pace (the [ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md), HEI-158; decision 59). One tool serves both ravens, who meet in the case file. **Munin** reads and places: it takes what each profile's reading holds (posts, numbers, comments, mentions), places each in its project, writes the numbers and the comments there as cases, logs what it did in the owner's Heim, and asks the owner's queue for what it cannot place; a case a project's agent hands Munin by a Paperclip ping is taken the same way. **Hugin** speaks: he writes each proposal in the project's voice and records it with `propose`, posts what a Post click approved, and carries out a case approved in the glass. Where everything lies is [where-things-lie](../../../../../../ravens/where-things-lie.md); what each may write is [munin-mandate](../../guardrails/munin-mandate.md) and [hugin-mandate](../../guardrails/hugin-mandate.md). The script places and writes; the ravens themselves, the agents, run it ([Munin's Paperclip run](../../../../../../../../.heimai/paperclip/munin.md), [Hugin's](../../../../../../../../.heimai/paperclip/hugin.md)).

| Raven | His subcommands |
|---|---|
| Munin | `due`, `run`, `take`, `cases` |
| Hugin | `propose`, `posts`, `posted`, `approved`, `carry`, `carried` |

A command's commit is made in the name of the raven whose step it is (`munin: …` or `hugin: …`); both write the same log.

## Commands

```bash
python agents/heim/tools/social-round/round.py run   [--readings <folder>] [--force] [--dry-run] [--commit]
python agents/heim/tools/social-round/round.py take  <handed case .json> [--issue HEI-123] [--commit]
python agents/heim/tools/social-round/round.py cases [--status new] [--json]
python agents/heim/tools/social-round/round.py propose <case .md> --text "…" | --file <text file> [--commit]
python agents/heim/tools/social-round/round.py posts [--due] [--mine | --computer <name>] [--json]
python agents/heim/tools/social-round/round.py claim <post.md> [--computer <name>] [--issue HEI-123] [--commit]
python agents/heim/tools/social-round/round.py blocked <post.md> --why "…" [--computer <name>] [--issue HEI-123] [--commit]
python agents/heim/tools/social-round/round.py posted <post.md> --address <url> [--screenshot <file name>] [--issue HEI-123] [--commit]
python agents/heim/tools/social-round/round.py approved [--json]
python agents/heim/tools/social-round/round.py work [--mine | --computer <name>] [--json]
python agents/heim/tools/social-round/round.py carry <case .md> [--issue HEI-123] [--commit]
python agents/heim/tools/social-round/round.py carried <case .md> --receipt <screenshot> [--address <url>] [--issue HEI-123] [--commit]
python agents/heim/tools/social-round/round.py due
```

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/social-round/round.py`. Every command takes `--heim <the owner's Heim>` (default: the Heim at or above the current folder, found by [heim-floor](../heim-floor/tool.md)) and `--repos <folder>`, where the other Heims' checkouts lie (default: the folder the owner's Heim lies in).

| Command | What it does |
|---|---|
| `run` | Munin's. A round, when the pace says it is due (`--force` runs anyway). Asks first about any post record with no address (not one a Post click approved: Hugin posts that himself, `posts`); then reads every `*.json` in the readings folder (`--readings`, default `%LOCALAPPDATA%/heim/ravens/readings/`), places and writes as below, asks about projects with posts and no social media instructions, writes the log, and moves each reading to `done/` beside it. `--dry-run` prints the log lines and the asks and writes nothing |
| `take` | Munin's. One case handed by a ping: a file of the same shape as a reading (one post, one comment or one mention is enough), placed the same way; the log names the issue |
| `cases` | Munin's, and Hugin reads it before proposing. The cases in every project the ravens follow (`marketing/posts/<yyyy>/<mm>/<stem>/<id>.md`, a mention's too), with their status and where the project's voice is read from; `(none: propose nothing)` when nowhere |
| `propose` | Hugin's. Writes his proposal under the case's `## Proposal`, marked *Hugin's proposal* with the time, and sets `status: proposed`. Refuses a case the person has decided (`approved`, `done`, `ignored`), a case outside the projects the ravens follow, and a project without social media instructions |
| `posts` | Hugin's. The post records a Post click in Viska Studio approved ([story 4.5](../../../../../prd/prd.md#story-45-the-post-button-a-finished-production-posted-through-hugin): `ordered_from: viska-studio`, `approved_by` and `approved` set, `status: approved`, no address) in every project the ravens follow, with the account and `when`; `--due` only those whose time has come (`now`, or a `when` passed); `--mine` (or `--computer`) only those this computer may post: not blocked on it, not claimed by the other within two hours |
| `claim` | Hugin's, before posting (two Lighthouses, Mårten 2026-12-20: git is the one plan both read). Writes `claimed_by` (this computer: `--computer`, else `HEIM_COMPUTER`, else the host's name, in lowercase) and `claimed` (the time) in the record; commit and push at once, since the push is the lock: a push refused because the other computer pushed first means pull and claim again. Refuses a record blocked on this computer, and one the other computer claimed less than two hours ago |
| `blocked` | Hugin's, when this computer cannot post the record (no sign-in, the platform refused). Adds this computer to `blocked_on`, writes `blocked_why`, lets go of the claim, and asks the owner's queue once per platform and computer: *You: sign in to <platform> on <computer>*. The other Lighthouse's `posts --due --mine` lists it at its next round; blocked on both, it is listed on neither and waits for the owner |
| `posted` | Hugin's. The record at publish time ([where-things-lie](../../../../../../ravens/where-things-lie.md#the-record-at-publish-time), step 3), right after his last click on the platform: sets `address`, `posted_by: hugin`, `status: posted` and `posted` (the time) in the same record, and `posted_from` (the computer), and adds *Posted by Hugin on …; the confirmation: <screenshot>* under the text. Refuses a record with no approval (nothing is posted without the click or a case approved in the glass), one already posted (a record is never rewritten), one outside the projects the ravens follow, and an address that is not a URL. From 0.9.0 (HEI-374), in the same commit: the record, its `.csv` and its `<stem>/` folder are renamed to the publishing day and its `<yyyy>/<mm>` (a taken name gets `-2`), and the links to the old name in the project's `marketing/actions/**/*.md` are rewritten |
| `approved` | Hugin's. The cases approved in the glass's incoming list ([open-glass 3.29 AC5](../../../../../../open-glass/prd/prd.md#story-329-the-lighthouse-as-an-asset-of-the-owners-heim): `status: approved`) in every project the ravens follow, each with what carrying it out means (*An approved case*, below) or why Hugin may not |
| `carry` | Hugin's. Before acting: checks the case as *An approved case* says, writes the approval's source under `## Done` (*Approved by <who> in the glass, <time> (commit <sha>): an answer on linkedin as … through the api, on comment … on <post>.*), as the mandate asks before any act, and prints the plan as JSON: `act`, `platform`, `account`, `way`, `target`, `comment`, `text`, `approved_by`, `approved`, `approval`. Run twice, it writes the line once |
| `carried` | Hugin's. Right after his last click on the platform: copies the confirmation screenshot (`--receipt`, a file that must exist) into the post's folder `<stem>/receipts/` as `<case>-<yyyymmdd-hhmm>.png`, adds *Carried out by Hugin, <time>: <what> [at <address>]; the receipt: `receipts/<file>`.* and a `state: done` row (`id`, `link`) in the post's CSV, after the `planned` row of the plan* under `## Done`, sets `status: done`, ticks the owner's queue line `💬 Approved for Hugin:` that names the case (`- [x]`), and logs. Refuses a case whose approval's source `carry` has not written, and everything `carry` refuses. A case approved as *no answer* needs no receipt: *Nothing carried out: approved as no answer.* |
| `due` | Munin's. Exit 0 when a round is due by the pace, 1 when not |

`--commit` commits what was written, one commit per repo touched (`munin: round done, <time>`, or `hugin: …` for his steps), only those files; pushing is the raven's own step, so a commit never carries anything else.

## The instructions

The round follows only what `instructions.md` in the ravens' folder says (the floor plan's `ravens:`, default `.heimai/ravens/`; a Heim without `.heimai/` sets it, as alex-heim's `ravens: ravens/`). Its front matter is the part the round reads; the body is free text for Hugin, Munin and the owner:

```yaml
---
pace: 4h                        # at most one round per this: 30m, 4h, 1d (default 4h)
profiles:                       # names only, never a sign-in (the sign-ins are Bitwarden items)
  - platform: linkedin
    account: Alex Example
    projects: [sans, lantern]     # the projects its posts can belong to
    way: browser                # how an approved like or answer is carried out: api or browser (An approved case)
    risk_accepted: "2026-12-09" # the owner's yes to the browser's risk against the platform's terms, with its date
    browser: publicera          # the OpenClaw browser profile signed in to this account (the owner's lighthouse/logins.yaml)
projects:
  - key: lantern
    path: projects/lantern        # the project's folder in its Heim
    match: [dans, dance, tango] # words that place a post or mention here when the profile has several projects
  - key: friends-of-the-coast
    heim: friends-of-the-coast       # the Heim's checkout under --repos; missing means the owner's own
    path: projects/linkedin
---
```

A profile naming a project not listed is refused, so a typo never sends a case to the wrong place. A project's marketing folder is `marketing/`, or `marketing:` in the project's `feature.yaml` or its own floor plan (`feature.yaml` first). In it, four folders, as [where-things-lie](../../../../../../ravens/where-things-lie.md) says: `campaigns/`, `actions/`, `channels/` and `posts/`. Only `posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md` is read as a post, and only `<stem>/<id>.md` beside it as a case (the post format of 2026-12-21; from 0.9.0, HEI-374: a legacy one-folder post, `posts/<name>/post.md`, is no longer read); nothing in the other three (an action's folder with its `action.md` and one version per channel is no post), and a post record's `action:` names the action's folder, and nothing in a folder of the layouts before (from 0.6.0; 0.4.0 to 0.5.0 read `marketing/<channel>/<folder>/` and `marketing/mentions/`, and before them posts lay in a `social` folder).

## How a post is placed

1. **Its record:** an address that already has a `post.md` in a followed project (the record written at publish time) belongs to that project.
2. **Its profile:** a profile with one project puts all its posts there.
3. **Its words:** with several projects, the one whose `match` words are in the text (a word whole, a `#tag` anywhere). Exactly one: placed. None or several: asked.

What is not placed is written nowhere but one line in the owner's queue: `- [ ] 👂 Munin asks: which project is this linkedin post on … for? "…" <address>, 2 comments waiting (why) · munin:<key> · <time>`. The `munin:<key>` keeps it to one line however many rounds read it; the owner's answer (a profile or a word added to the instructions, or the agent's sweep of the line) places it at the next round. A mention is placed the same way: in the comments of the profile's own post it was made on; else in the post it was made in, when that post has a record (an earlier mention's found post); else by its words, as a case in a new found post.

## What it writes

| Where | What |
|---|---|
| `<project>/marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md` and its `.csv` | Only when no record exists (`-2`, `-3` on the slug when the name is taken; the day is the publishing date) (a post made by hand on the platform): a found post, `origin: found`, with the address, `channel:` (`<platform>-<account>` in lowercase, e.g. `linkedin-alex-example`), platform, account, `author:` (the account), `status: watching`, the text and a line that Munin's round found it. An existing record is only moved from `posted` or `approved` to `watching`; nothing else in it changes |
| `<project>/marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-mention-<id>.md` and its `.csv` | A mention made on someone else's post: a found post, `origin: found`, `address:` the post it was made in, `channel:`, platform and account of the profile mentioned, `author:` (as a case's `from:`: its `channel`, `name`, `handle`, `address`), `status: watching`, and the context as its text. A second mention in the same post goes into the same found post; the mention itself is a case in its `<stem>/` |
| `…/<stem>.csv` | Appended with the csv module (UTF-8, `\n`), the header `seen,at,kind,by,name,profile,id,count,state,text,link` written when the file is made. A reading is a `views` row with `count` at the read time `seen`; the reading's likes, shares and comments are `like`, `share` and `comment` rows with `count` and no `id` (a number, not people); a reading already there for that `seen` time is not added twice. A case's `comment` row is added with it (`id`, `name`, `profile`, `text`, `link`), once. `carried` adds the `done` row. `numbers.csv` is gone |
| `…/<stem>/<id>.md` | A case (a comment, or a mention with `kind: mention`), `status: new`, as where-things-lie says: `from` with the channel's own identity, the message, its context, an empty `## Proposal` and `## Done`. A case that exists is never rewritten |
| the case's `account:` | From 0.3.0, the profile the reading came from, so an approved answer is carried out as that account |
| `…/receipts/` | `carried`: the confirmation screenshot of a case carried out, in the post's folder `<stem>/receipts/` (from 0.9.0; from 0.6.0 `<post folder>/receipts/`, before it `comments/receipts/`) |
| the owner's `queue.md` (the floor plan's tasks folder) | The asks above; `carried` ticks the `💬 Approved for Hugin:` line of the case it carried out |
| `<ravens>/log/<yyyy-mm>.md` | Hugin's and Munin's log, one line per thing either did: `- <time> · <project> · <repo>:<path> · <action> · <receipt>`, and the round's own line with its counts |

## An approved case

The glass's Approve writes `status: approved` and the answer as shown in the case, in one commit by the person (open-glass 3.29 AC5); that commit is the approval ([hugin-mandate](../../guardrails/hugin-mandate.md), *What counts as approval*). `carry` and `carried` go on only when all of this holds, and otherwise say which:

1. **The case is `approved`** and lies in a project the ravens follow.
2. **The approval is committed.** The case's history is read with git: the newest unbroken run of committed versions with `status: approved`; its oldest is the approval, whose author and time are written as its source. An approval only in the working folder is refused: Hugin acts on an approval he can show.
3. **The words are the approved ones.** The proposal now (its marker line left out) is the proposal of the approval's commit; a change after it needs a new approval.
4. **One act, read from the approved words:** `Like` (or `👍`) alone is a like; words beginning *No answer* carry nothing out; any other words are an answer, posted as they stand. Approving an answer approves no like.
5. **The account** is the case's `account:` (the round writes it from 0.3.0), else its post record's, else the one profile on that channel that lists the project.
6. **The platform** is the case's `platform:`, else its `channel:` (a platform, or a channel's name `<platform>-<account>`, whose first word is the platform).
7. **The way** is that profile's `way:` in the instructions: `api`, the platform's own interface, only for what it can do by [the research](../../../../../../ravens/research.md) (an answer on LinkedIn, Facebook, Instagram and YouTube; a like on LinkedIn and Facebook; nothing on TikTok); `browser`, the signed-in browser, only with `risk_accepted:` on the profile, since the research finds every platform's terms against it, and the mandate lets Hugin use it only on the owner's yes to that risk. A profile without `way:` carries out nothing.
8. **The target:** the post a comment is on (`**On:**`, with the comment's id from the file's name) or where a mention was made (`**Mentioned in:**`).

How each act is done on each platform is the platform's tool ([linkedin-browser](../linkedin-browser/tool.md), [meta-business-suite](../meta-business-suite/tool.md), [tiktok-studio](../tiktok-studio/tool.md), [youtube-studio](../youtube-studio/tool.md)) and Hugin's run (`.heimai/paperclip/hugin.md`, *An approved case*); the script never clicks.

## A reading

What a reader leaves in the readings folder, one file per profile per reading. The readers are what each platform allows (`heimdocs/04-projects/ravens/research.md`): an API where the Heim has an app, an export the person started, a reading by hand. None is built yet: which one each platform gets waits on the three questions at the end of the research.

```json
{
  "platform": "linkedin", "account": "Alex Example", "read_at": "2026-12-09T08:00",
  "posts": [{
    "address": "https://www.linkedin.com/feed/update/…", "published": "2026-12-08", "text": "…",
    "numbers": {"views": 120, "likes": 4, "shares": 1, "comments": 1},
    "comments": [{"id": "…", "from": {"name": "…", "handle": "…"}, "received": "2026-12-08T20:00", "text": "…"}]
  }],
  "mentions": [{"id": "…", "post": "<the own post's address, when on one>", "address": "<where>",
                "from": {"name": "…"}, "received": "…", "text": "…", "context": "…"}]
}
```

## Everything at one wake

`work` (issue [#124](https://github.com/whiteport-collective/HeimAI-Dev/issues/124); Mårten, 2026-12-20, translated: "the raven can do as many actions at once as it can when it starts up") lists everything Hugin may do now, read only: the ready steps of every started chain in the followed projects (those its Who gives Hugin or Munin, [chain](../chain/tool.md)), the due posts a Post click approved (`--mine`: this computer's) and the approved cases. Each is placed under the browser profile its account's profile names (`browser:`), so a wake opens each browser once and does all of it there. What cannot be done is under `left` with why: no `browser:` for the account, a step changed since its chain was started, a case `carry` would refuse. The work is planned in the files before the wake: a chain's step names its account, its act and what it follows, so nothing is decided at the wake but the order within a profile.

## Exit codes

0 done (also `run` when not due), 1 refused or a file that cannot be read: the reason on stderr.

## Tests

`python -m unittest test_round` in this folder (58): `work` grouping the ready steps by browser profile, leaving a step whose account has no `browser:`, one changed since the start and a person's own step, nothing from a chain not started; a floor plan in `.heimai/` read from the Heim's root (Coastwind's `.heimai/marketing/`, never `.heimai/.heimai/marketing/`, a bug found 2026-12-20); two Lighthouses, a claim hiding a record from the other computer for two hours, blocked here warning the owner once and leaving it to the other, blocked on both listed nowhere; the marketing folder `feature.yaml` names before the floor plan's and `marketing/`, and the round placing a case in it; placing by record, profile and words, a taken name numbered, only `posts/<yyyy>/<mm>/` read for posts and cases (not `campaigns/`, `channels/`, an action's document with its versions, a folder in `actions/`, or the layout before), a channel's name, the ask written once, numbers appended once, a case never rewritten, mentions on an own post and on someone else's post as a found post (two mentions of one post in one found post, a reading taken twice written once, one with no address written once), a record without an address, a project without a voice and its voice from `marketing/social.md` before the Communication folder, a handed case, proposals and their refusals, the pace; the new post format (discovery, a case under `<stem>/`, the CSV's header and quoting, a views row once, the record and its CSV renamed to the publishing date with the links in `actions/` rewritten in the same commit, a taken stem numbered, a legacy one-folder post not read); a Post click's records: listed and due, written at publish time once, watched by the next round, refused without the click or outside the projects, never asked about; and an approved case, in a scratch git repo: carried out with its approval's source, receipt, `done`, ticked queue line and log line, a like and *no answer* read from the words, a step committed in Hugin's name, refused when the words changed after the approval, when the approval is not committed or not made, before `carry`, without a receipt, without a way or the browser's `risk_accepted:`, and the case's `account:`.
