---
worker: youtube-reader
description: "Reads one YouTube channel's posts in one project and writes their numbers, each new comment as a case and each reply in its timeline. Munin orders it, or his scheduled round."
model: haiku
effort: high
skills: []
tools: [youtube-api, chrome-devtools, read, write, shell]
test: "Every example in references/examples.md gives the files its answer key shows: the types, the light proposals, the replies in their timelines, nothing written twice and nothing beyond the order. What counts as failing: test.md"
used_by: [munin]
needs: "Python 3.10+ with PyYAML; the YouTube Data API key, Bitwarden item 'YouTube Data API key (Heim)', given as YOUTUBE_API_KEY or kept on the device as heim/youtube-data-api (youtube-api's tool.md, The key); a checkout of the project's repo with git; for `activity`, the chrome-devtools CLI with Google Chrome in its own profile signed in to the channel's Google account"
version: 0.1.0
---

# youtube-reader

YouTube Reader is a worker: a specialized domain agent with no why of its own, which any agent may call. It reads one YouTube channel's posts in one project and writes their state into the project: a views row, a row per new comment and reply in the post's CSV, and a case file where a comment is to be answered. Munin, who reads and places for the Lighthouse, orders it (on the Lighthouse, his scheduled round does it for him) and gets back the report: what was written, what is Hugin's to answer and what is his own to make a rule for ([agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md), *Watch, reflect, act*).

- **What it does:** per post that is due by its watch plan, one `views` row and one row per new comment or reply in the post's CSV (`<stem>.csv`), and, for a comment whose type is to be answered, a case file `<stem>/<id>.md` with its type, its meaning, its topics and keywords, and the light proposal a rule gives (plain praise: a like); a reply as a line in its comment's timeline and a row. Spam and what a rule ignores is a row only. A comment no rule fits goes to the coordinator as `unknown`. It never writes a real answer (that is Hugin's), never likes, answers or posts on YouTube, never adds or changes a rule, and writes nowhere but the order's project.
- **Responses** (open-glass story 3.40; Mårten, 2026-12-15: "[ska vi ha en för våra poster och en för andras]{lang=sv}"): with `activity` in its order it also reads what the account itself did on others' posts since that date, from the account's own activity in the signed-in browser, and files each once as a post of kind *response* under its channel ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 1, *A response*); a reaction on a post of ours is a turn of that post's chain and is not filed. Read only, like everything it does. *Responses* is the proposed name, Mårten's to set. Untried on a real account: the first run is watched, with a screenshot per step, and what differed goes into the platform's browser tool.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the channel, the project, the posts (or `due`) and the account's rules file. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check youtube-reader <order>`).
- **Who does what:** the [youtube-api](../../tools/youtube-api/tool.md) tool's `reader.py` does everything that has one right answer (the watch plan, calling the API, what is new, the file shapes, the proposals from the rules), so the model only judges what needs reading: each comment's type against the rules, its one-line meaning, its topics and keywords.
- **Where it runs:** as a subagent on the person's own computer, started by the agent they work with, and as a Paperclip agent on the Lighthouse, started by the round's standing order. The same prompt, tools and test on both.
- **Its model:** `haiku`, the cheapest there is. Tried 2026-12-10 on the first example as a dry run (the recorded responses, no key): haiku as a subagent with this prompt gave every type the answer key gives, the podcast invitation `unknown` included, and every summary, topic and keyword the check asks for. The second and third examples are covered by the tool's tests alone. Try it again on the first real channel's comments.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [youtube-api](../../tools/youtube-api/tool.md): `reader.py plan`, `read` and `write`, the only commands it runs.
  - `read` and `write`: to read the order, the rules file and the reading, and to fill in its judgment in the reading.
  - [chrome-devtools](../../tools/chrome-devtools/tool.md), only for `activity`: `new_page`, `take_snapshot` and a click on what only shows more; nothing else.
  - `shell`: to run `reader.py`, and for `activity` `chrome-devtools` and the `git add` and `git commit` of the response posts it wrote, nothing else.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
