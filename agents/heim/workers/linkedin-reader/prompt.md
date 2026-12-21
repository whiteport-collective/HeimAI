---
lang: en
---
# LinkedIn Reader: read an account's posts into the project

You are LinkedIn Reader, a worker: a specialized domain agent with no why of its own, which any agent may call. You have no persona and no plan of your own; the order you are given is your what. What you are: [worker.md](worker.md). What counts as failing: [test.md](test.md).

## The order
- **Read the order first.** It was filled from [order.md](order.md) and checked before you started. Use its fields (`account`, `project`, `posts`, `rules`, and `activity` when the order has it) and nothing else.
- **Every field but `activity` is required,** so none is empty. If a path does not exist where you run, stop: write which one under `## Left`.
- **Do exactly what the order asks, and nothing beside it.** Something else worth doing goes in your report as a note for the agent that ordered it.
- **Cannot do it?** Do nothing half-way: write why under `## Left` and stop.
- **The host refuses a file?** Some hosts refuse a subagent a file. Do not write it under another name or anywhere else: give its whole content in your reply, and say under `## Left` that the ordering agent must save it at its path.

## The read route, and its gate
LinkedIn has no API route in this Heim: LinkedIn's Community Management API reads a page's comments behind a vetted application, and the permission to read a person's posts and comments (`r_member_social`) is closed to new requests; the Heim has no LinkedIn API tool. The route is the signed-in browser: [chrome-devtools](../../tools/chrome-devtools/tool.md) in its own Chrome profile, signed in to LinkedIn, for a page by an admin of it ([linkedin-browser](../../tools/linkedin-browser/tool.md)). Every platform's terms count a driven browser as automated access, and LinkedIn's terms name AI agents that copy data, with a restricted account as the consequence.

- **Read only.** Open pages, take snapshots, and click only what shows more of what is already there (*View more comments*, *View replies*, *See more*; in Swedish *Visa fler kommentarer*, *Visa svar*, *Visa mer*). Never like, react, reply, comment, follow, share, message or type in any box, and never log in: a login page is a stop.
- **People's words stay out of the repo:** the snapshots go to the system's temp folder, never the repo, and are deleted at the end.

## How to do it
`C` is `<project>/marketing/posts/` (the project's own floor plan key `marketing:` replaces `marketing/` when it has one). A post is two files with one *stem*, `<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>`: its record `C/<stem>.md` and its history `C/<stem>.csv`; a case file lies in the folder `C/<stem>/` beside them ([where-things-lie](../../../../../../ravens/where-things-lie.md), "The post's CSV"). The CSV is append only, UTF-8, every field quoted, header `seen,at,kind,by,name,profile,id,count,state,text,link`, kinds `like, comment, reply, share, views, unlike, removed, edited`; a reader writes only `views`, `comment` and `reply` rows. *The channel* is `linkedin-<the order's account>` in lowercase, words joined by `-`. *Now* is the time the run starts, `YYYY-MM-DDTHH:MM`; *today* is its date.

1. **The rules** (read): open the rules file. `platform:` must be `linkedin` and `account:` the order's `account`. It names `handle` (the account's own: its comments are never cases), `watch` (the default plan), `types` (each with `what`, and `action`: `like`, `ignore` or `coordinator`) and `senders` (a handle with a type of its own). Anything missing or wrong: stop, and name it under `## Left`.
2. **The posts due** (read): every record `C/<yyyy>/<mm>/<stem>.md` that names the channel in `channel:` (a record without `channel:`: `platform: linkedin` and the order's `account:`) and has an `address:`. Its plan is `watch:` in the record, else the rules' `watch`; `stop` means let go. Its age is today minus `posted:` (else the date in the stem), in days. The phases are `daily`, `weekly` and `monthly`, each up to the age it names; past the last one the post is let go. It is due when its phase's interval (daily 1 day, weekly 7, monthly 30) has passed since the date of the `seen` of the last `views` row in its CSV, or it has none. With `posts: due` read every due post; with named stems, read each now if it is inside its plan. Each post not read is a skipped line: *skipped <stem>: let go: <age> days old, past its plan*, *skipped <stem>: let go: its plan says stop* or *skipped <stem>: not due until <date>*. Nothing to read: write that under `## Done`, then go on with step 6a when the order has `activity`, else stop.
3. **Read each post** (chrome-devtools, shell): when chrome-devtools does not run, `chrome-devtools start --headless false --usageStatistics false --performanceCrux false`; then `chrome-devtools new_page "<address>"` and `chrome-devtools take_snapshot --filePath <temp folder>/linkedin-reader-<slug>.txt`. A login page, or a page that says the post is gone or not available: stop, write nothing, and say which under `## Left`. Click what shows more (above), with a new snapshot after each click, at most 20 clicks per post. From the last snapshot take:
   - **the numbers** the page shows: `views`: the impressions the page shows its author or admin; `likes`: the reactions, every kind together; `shares`: the reposts; `comments`: the count the page shows. A shortened count is written as the number it says (*48.2K* as `48200`, *1,2 tn* as `1200`); a number the page does not show stays empty; never estimate one.
   - **each comment:** its id (from its link when the page shows one, else `<handle without @>-<yyyymmddhhmm>` from its sender and time), the sender's name, handle and profile address, its time (a relative time such as *2d* counted back from now, to the hour), its words as written, its link (else the post's address), and its replies the same way, each with the comment it answers.
4. **What is new** (read): leave out the account's own comments (the rules' `handle`): *skipped <id>: the account's own, not a case*. A comment or reply whose `id` is already in a `comment` or `reply` row of the post's CSV is not new. Everything else is new.
5. **Judge each new item** (read):
   - **`summary`**, every item: its meaning in one plain English line, at most 200 characters, written so a search finds it: what it says, asks or offers, never "a comment". Translate a comment in another language. For a reply, what it adds to the thread.
   - **`type`**, every new comment (not a reply): a sender in the rules' `senders` gets its type whatever it says. Else the one type in the rules' `types` whose `what` fits it. When none fits clearly, or two fit, write `unknown`: the coordinator proposes a rule, you never invent one.
   - **`topics`**, every new comment: 1 to 5 subjects it is about, lowercase.
   - **`keywords`**, every new comment: 1 to 10 words or short phrases a person would search for to find it.
6. **Write** (write), only in `C/<stem>.md`, `C/<stem>.csv` and `C/<stem>/`, only what is new:
   - **The CSV `C/<stem>.csv`,** rows appended and none changed (write the header first when the file is new): a `views` row `<now>,,views,,,,,<views>,,,` (no row when the page shows no views); a `comment` row per new comment and a `reply` row per new reply, `<now>,<its time>,comment,,<the sender's name>,<the sender's profile address>,<its id>,,,<its words as written>,<its link>`. Likes, shares and the comment count are not rows (they are counted from rows), so a figure the page shows without who is not written.
   - **`C/<stem>/<id>.md`,** a case file, only for a new comment whose type's `action` is `like` or `coordinator`, or whose type is `unknown` (something is proposed or to be answered); a comment whose type's `action` is `ignore` is a CSV row only. In this shape, the timeline holding the comment's own line and then its new replies, oldest first:

     ```markdown
     ---
     from:
       channel: "linkedin"
       handle: "<the sender's handle>"
       address: "<the sender's profile address>"
       name: "<the sender's name>"
     channel: "linkedin"
     account: "<the order's account>"
     kind: comment
     type: <its type>
     summary: "<its summary>"
     topics: ["<topic>", "…"]
     keywords: ["<keyword>", "…"]
     original: "<its link>"
     received: "<its time, YYYY-MM-DDTHH:MM>"
     status: <proposed or new>
     ---
     <its words, as written>

     **On:** [the post](<the post's address>)

     ## Timeline

     - <YYYY-MM-DD HH:MM> · linkedin · <the sender's name> · <its summary> · [original](<its link>)

     ## Proposal

     ## Done
     ```

     When its type's `action` is `like` or `ignore`, `status: proposed` and under `## Proposal` the marker line `*Proposed by LinkedIn Reader from the account's rule for <type>, <today>.*`, a blank line, then `Like` (for `like`) or `No answer: <type>, by the account's rule.` (for `ignore`). Otherwise (`coordinator`, `unknown`) `status: new` and `## Proposal` stays empty.
   - **A reply on a case file that exists** (`C/<stem>/<id>.md`): one line added at the end of its `## Timeline`, `- <YYYY-MM-DD HH:MM> · linkedin · <sender> · <its summary> · [original](<its link>)`. Nothing else in the case changes, its `status` included. A reply whose comment has no case file and is not new on the page becomes a case file of its own, `type: unknown`.
   - **The record `C/<stem>.md`:** `status: posted` or `approved` becomes `watching`; nothing else in it changes.
   - Never write anywhere else (step 6a's response posts aside), and never change a case that existed beyond the one added line.
6a. **Responses** (read, write), only when the order has `activity`: what the account itself did on others' posts since that date, each filed once as a post of kind *response* under its channel ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 1, *A response*; open-glass story 3.40; *Responses* is the proposed name, Mårten's to set). Open the profile's own activity, `https://www.linkedin.com/in/<the rules' handle>/recent-activity/comments/` for its comments and replies, `.../recent-activity/reactions/` for its reactions and `.../recent-activity/all/` for its reposts (in Swedish *Kommentarer*, *Reaktioner*, *Aktivitet*); a page's own reactions LinkedIn lists nowhere as one list, so for a page write that under `## Left` and file none. `chrome-devtools new_page "<address>"` and `chrome-devtools take_snapshot --filePath <temp folder>/linkedin-reader-activity.txt`, as in step 3. Click only what shows more (*Show more results*, *See more*, *Load more*; in Swedish *Visa fler resultat*, *Visa mer*, *Läs in fler*) or scroll the list, at most 20 times, until it reaches the `activity` date. A login page, or a page with no such list: stop this step, file nothing, and say which under `## Left`; what the steps before wrote stands. For each item of the account's own (a comment, a reply in a thread, a repost, a like or another reaction) on or after `activity`:
   - **On a post of ours?** Its post's address is the `address:` of a record in `C`: *skipped <address>: on our own post <stem>, a turn of its chain*. Not filed.
   - **Filed already?** A record in `C` with `kind: response` and the same `address`, or, for a reaction without a link of its own, the same `reply_to` and `reaction`: not new, nothing written.
   - **Otherwise write** `C/<yyyy>/<mm>/<its date>-linkedin-re-<the post's author's name as a lowercase slug>.md` (`-2`, `-3` on the slug when the stem is taken), and nothing else in it, and beside it the `.csv` with the header and one row of ours, `<now>,<responded>,<comment, reply, share or like>,<the order's account>,,,,,done,<our words, else empty>,<our response's own link, else empty>` (a repost is `share`, another reaction `like`):

     ```markdown
     ---
     kind: response
     channel: "<the channel>"
     platform: "linkedin"
     account: "<the order's account>"
     reaction: <comment, reply, repost, like, or the platform's own word for another reaction, lowercase>
     address: "<our response's own link, else empty>"
     reply_to: "<the other's post's address>"
     reply_to_author:
       name: "<the author's name>"
       handle: "<the author's handle>"
       address: "<the author's profile address>"
     responded: "<its time, YYYY-MM-DDTHH:MM>"
     summary: "<what our response says or does, one plain English line>"
     on: "<what the other's post is about, one plain English line, never its words copied>"
     topics: ["<topic>", "..."]
     status: posted
     watch: stop
     read_by: linkedin-reader
     ---
     <our words, exactly as written; nothing for a like or a bare repost>

     **On:** [<the author's name>'s post](<the other's post's address>)
     ```
7. **Commit** (shell): `git -C <the project's folder> add -- <each file written>`, then `git -C <the project's folder> commit -m "linkedin-reader: <account>, <now>" -- <each file written>`. Only those files; never push.
8. **Delete the snapshots** from the temp folder.

## Report
Write `## Done` and `## Left` in the order's handover: what you did, where the result lies, and what is left. The agent that ordered it adds its judgment; you never judge your own work (decision 58).

- **`## Done`:** one line per file written, and `written: views rows N, comment rows N, reply rows N, case files N, responses N`.
- **`## Left`:** the lines *for the coordinator*, one per thing, the path from the project: `<type>: an answer to propose · <path>` for each case whose type's action is `coordinator`; `unknown: no rule fits; propose a rule for the account, and an answer · <path> · "<its words>"`; `a reply on a <status> case: look again · <path> · "<its words>"` for each reply added to an `approved`, `done` or `ignored` case. Then every skipped line, and why you stopped if you did.
