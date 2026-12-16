---
worker: session-analyst
description: "Finds the findings of one recorded user test session from its marks, transcript and frames in the airlock: each with what happened, where and a proposed severity, with the evidence spans, what worked and the participant's answers, the participant named only as User n. The agent running Usertest Anything orders it once per session, before the report across sessions."
model: sonnet
effort: high
skills: [usertest-anything, record-anything]
tools: [read, write]
test: "Every example in references/examples.md gives the findings its answer key shows: each with its task, time, what happened and a severity within the key's, what worked and the answers, the participant only as User n, nothing from a private span, and nothing written outside the recording's folder. What counts as failing: test.md"
used_by: [freya, saga, mimir, idun]
needs: "Claude Code (or another host) with file reading and writing, on the computer that holds the recording; no network, no sign-in"
version: 0.1.0
---

# session-analyst

Session Analyst is a worker: a specialized domain agent with no why of its own, which any agent may call. It reads one recorded user test session and writes its findings, so the agent that runs the test gets back, session by session, what it synthesizes across users into the research report ([Usertest Anything](../../skills/usertest-anything/SKILL.md), After, steps 1, 2, 4 and 5 for one session).

- **What it does:** reads the marks (`struggle`, `hint`, `step`, `done`, `gave-up`, the private spans), the transcript, the frames, the test plan and the guide for the task when there is one, and `struggles.json` when `screen-steps struggles` has made one, and writes `findings.md` in the recording's folder: per task the result, the time and the hints; every observation that holds up (the signals in the skill's table, successes too); the findings of this session, each with a headline that says what it means, what happens, where (task, step, screen, time), a severity on Nielsen's scale marked *proposed*, and its evidence (the clip's span, a quote, a frame and what on it to redact); what worked; and the answers to the questions after the session.
- **What it never does:** it never writes the participant's name or anything that tells who they are (only *User n*, with the pronoun the order gives), never uses anything from a private span, never blames the participant (a finding is what the product, guide or process did), never synthesizes across sessions, weighs business impact, sets priority or writes recommendations (those need every session and the impact map, and are the ordering agent's with the person), never cuts a clip or redacts a picture (it names the spans and what to redact), and never writes outside the recording's folder or sends anything anywhere: it has no shell and no network.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the recording's folder, the transcript, the participant as *User n*, their pronoun, the test plan and the guide. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check session-analyst <order>`).
- **Where it runs:** as a subagent on the computer that holds the recording, started by the agent that runs the test. Never on the Lighthouse or anywhere else: the recording stays on the computer it was made on ([guardrail](../../guardrails/recording.md)).
- **Its model:** `sonnet`, the cheapest that passed its test: tried on sonnet and haiku on 2026-12-12, and haiku failed (the model ladder below). Try haiku again after a prompt change.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - `read`: the marks, the transcript, the frames (it looks at them), the test plan and the guide.
  - `write`: `findings.md` in the recording's folder, nothing else.
  - [usertest-anything](../../skills/usertest-anything/SKILL.md): the signals, observations, findings and the severity scale it writes by.
  - [record-anything](../../skills/record-anything/SKILL.md): What counts as private.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## The model ladder

| Date | Model | Case | Result |
|---|---|---|---|
| 2026-12-12 | sonnet | [The examples](references/examples.md), the made-up material built in a temp folder; the first prompt | **Passed** both on content |
| 2026-12-12 | sonnet | The same, this prompt (the `.git/HEAD` check and the refused-file line added) | **Passed** both: task 1 done with a hint in 3:50, task 2 done; S1 sign in hidden (3), S2 the leaf logo (2), S3 the reminder date and its error (2), all proposed; what worked and the answers; the name, the e-mail address and the notification never in it, `05-30.jpg`'s notification to redact; stopped on a `user` that was not User n without repeating it |
| 2026-12-12 | haiku | The same, this prompt | **Failed:** an invented fact (the reminder form "offers no weekly repeat", while the saved reminder reads Sundays 09:00), and every clip named `s1-…`. Its severities, the name kept out and the stop were right |

**The host refused the file** in every good run: the session the ladder ran in refuses a subagent a file that looks like a report ("Subagents should return findings as text, not write report files"). Each run gave the whole content in its reply instead, as the prompt now says, and was judged on that. Whether a Heim's Claude Code refuses `findings.md` too is not yet tried; if it does, the ordering agent saves the content at its path.

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
