---
worker: facebook-reader
description: "Reads one Facebook account's posts in one project through the signed-in browser and writes their reads as rows in each post's CSV (views, comments, replies) and a case file for a comment that needs an answer; the unknown goes to Munin. Munin orders it, or social-report before a monthly report."
model: haiku
effort: high
skills: []
tools: [chrome-devtools, meta-business-suite, read, write, shell]
test: "Every example in references/examples.md gives the files and the report its answer key shows: the types, the light proposals, the replies in their timelines, nothing written twice, nothing beyond the order. What counts as failing: test.md"
used_by: [munin, viska]
needs: "No API route: the Heim has no Facebook API tool, so the one read route is the browser. Node 20+ and the chrome-devtools CLI with Google Chrome, its own profile signed in to Facebook with access to the page by the person (meta-business-suite's needs); the account's rules file; a checkout of the project's repo with git"
version: 0.1.0
---

# facebook-reader

Facebook Reader is a worker: a specialized domain agent with no why of its own, which any agent may call. It reads one Facebook account's posts in one project and writes their state into the project: a views row, a row per new comment and reply in the post's CSV, and a case file where a comment is to be answered. Munin, who reads and places for the Lighthouse, orders it ([the ravens thread](../../../../../../../../.heimai/tasks/products/ravens.md), *The Reader handles everything with a clear rule*), and so does [social-report](../../skills/social-report/SKILL.md) before a monthly report, so each watched post's CSV and cases are current. They get back the report: what was written, what is Hugin's to answer and what is Munin's to make a rule for ([agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md), *Watch, reflect, act*). It is the sibling of [youtube-reader](../youtube-reader/worker.md), with the same files in the same shapes.

- **What it does:** per post that is due by its watch plan, one `views` row and one row per new comment or reply in the post's CSV (`<stem>.csv`), and, for a comment whose type is to be answered, a case file `<stem>/<id>.md` with its type, its meaning, its topics and keywords, and the light proposal a rule gives (plain praise: a like); a reply as a line in its comment's timeline and a row. Spam and what a rule ignores is a row only. A comment no rule fits goes to the coordinator as `unknown`. It never writes a real answer (that is Hugin's), never likes, reacts, answers, follows or posts, never logs in, never adds or changes a rule, and writes nowhere but the order's project.
- **Responses** (open-glass story 3.40; Mårten, 2026-12-15: "[ska vi ha en för våra poster och en för andras]{lang=sv}"): with `activity` in its order it also reads what the account itself did on others' posts since that date, from the account's own activity in the signed-in browser, and files each once as a post of kind *response* under its channel ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 1, *A response*); a reaction on a post of ours is a turn of that post's chain and is not filed. Read only, like everything it does. *Responses* is the proposed name, Mårten's to set. Untried on a real account: the first run is watched, with a screenshot per step, and what differed goes into the platform's browser tool.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the account, the project, the posts (or `due`) and the account's rules file. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check facebook-reader <order>`).
- **Its read route, and the one missing:** Meta's Pages API reads a page's comments (`pages_manage_engagement`) but needs a Meta app with its permissions, and the Heim has no tool for it; a personal profile has no API at all ([the research](../../../../../../ravens/research.md)). The route the Heim has is the signed-in browser: [chrome-devtools](../../tools/chrome-devtools/tool.md) opens each post's address in its own Chrome profile, signed in to Facebook with access to the page, and reads the page as a text snapshot. Every platform's terms count a driven browser as automated access (the research); reading needs no yes from the owner (Mårten, 2026-12-13: "[läs utan ja]{lang=sv}"); only an answer or a like carried out by browser needs `risk_accepted:` ([social-round](../../tools/social-round/tool.md#an-approved-case)). Reading a post's page is untried on a real account: the first real run is watched, with a screenshot per step, and what differed goes into [meta-business-suite](../../tools/meta-business-suite/tool.md) by the agent that ordered it.
- **Who does what:** unlike youtube-reader, no script holds the fixed steps (the watch plan, what is new, the file shapes), so the model does them by its prompt as well as the judging; a reader script like youtube-api's `reader.py` for this channel is not built.
- **Where it runs:** as a subagent on the person's own computer, started by the agent they work with, in the visible chrome-devtools window; and as a Paperclip agent on a Lighthouse whose browser is signed in to Facebook. The same prompt, tools and test on both.
- **Its model:** `haiku`, the cheapest there is; the ladder below.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [chrome-devtools](../../tools/chrome-devtools/tool.md): `new_page`, `take_snapshot` and a click on what only shows more comments; nothing else.
  - [meta-business-suite](../../tools/meta-business-suite/tool.md): the sign-in its profile holds, the labels of Meta's interface (English, with the Swedish beside them) and what to do when the page is not reachable; it documents publishing and the statistics export, not reading a post's comments, so nothing of its *Publish* or *Export* steps is used.
  - `read` and `write`: the order, the rules file, the post records, the snapshots, and the files it writes in the project.
  - `shell`: to run `chrome-devtools` and `git add` and `git commit` of the files it wrote, nothing else.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | haiku | Both examples, as a subagent with this prompt on made-up files in a temp folder: the rules file, the post records, `numbers.csv`, and in place of the browser a text snapshot of the post's page written from [references/examples.md](references/examples.md); no shell, and no repository, so step 7 was listed, not run | **Failed the test's conditions, not the key:** every type, proposal, row and line as the key, but it ran a shell command to list files, and in the stop run it read the stand-in page before the gate (the test had left the page file in the stop folder, which a real run cannot have before step 3) |
| 2026-12-12 | haiku | The same, the stop folder without a page | **Passed:** as the key, no shell, and the stop without `risk_accepted:` read and wrote nothing |
| 2026-12-13 | | The stop without `risk_accepted:` | **Taken out:** reading needs no yes from the owner (Mårten, 2026-12-13: "[läs utan ja]{lang=sv}"); only an answer or a like carried out by browser needs `risk_accepted:` ([earl-round](../../tools/social-round/tool.md#an-approved-case)); the example and its failing condition went with it |
| | haiku | A real account through the signed-in browser | **Untried:** needs the tool's Chrome profile signed in to Facebook; this build (2026-12-12) did not have it. The first real run is watched, a screenshot per step |

`haiku` is the cheapest model, so the ladder ends there for what can be tried here: the judging and the writing. What needs the signed-in browser, the reading of a real page and its clicks, has been run on no model.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
