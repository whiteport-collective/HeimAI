---
name: feedback-anything
source: heim
owner: freya
description: Catches every point worth acting on while the person looks through a system or someone's work and talks, like a user test where the reviewer is the user, and adds each point to the process it belongs to. Starts by agreeing what is getting feedback and how the result will be used. The person only has to say "let me give feedback"; the agent offers to record. Use when someone says "let me give feedback" ("låt mig ge feedback"), "I want to give feedback" ("jag vill ge feedback"), "I have feedback" ("jag har feedback"), "feedback anything", "listen while I go through it" ("lyssna medan jag går igenom"), "review this with me", or is about to look through a site, a system, a document or a colleague's work.
used_by: [freya, saga, mimir, idun]
version: 0.3.1
tools: [heim/feedback-round, heim/meeting-live, heim/screen-steps, heim/handover, heim/paperclip]
templates: [heim/feedback-round]
replaces: [feedback]
apps: [ffmpeg]
---

# Feedback Anything

**Open with the question** (Mårten, 2026-12-09, story 5.20 AC2b): unless the task already says, ask what this is for and how it is to be shown in the glass, with your own proposal ([never passive](../../templates/handover/session-lines.md), During).

When the person looks through something, the feedback comes fast and spoken: half sentences, pointing at the screen, jumping between things. Feedback Anything catches all of it, with the picture of what they were looking at, and puts every point where the work happens: as a point on a process in the Heim. Nothing ends up in a list nobody opens again.

It works like [Usertest Anything](../usertest-anything/SKILL.md), but the reviewer is the user and says out loud what they think.

## Start

The person only has to say "let me give feedback" ("låt mig ge feedback") (Mårten, 2026-11-11). **Start first, ask afterwards:** the agent's answer is Record Anything's click dialog, with no text before it, where the screen question also holds "No recording" in the free answer. The frame is asked once the recording runs.

- **Recording:** [Record Anything](../record-anything/SKILL.md), setting Steps, quiet while it runs.
- **No recording:** the person types or talks, and the agent collects the points the same way, without pictures.

## The frame

Asked in one line once the recording runs, with a proposal inferred from what is on the screen, and confirmed by a word ("yes", or a correction):

> "Feedback on Viska Studio, which we fix ourselves, in a round under the process Viska Studio?"

The three parts of the proposal:

1. **What is getting feedback:** the system, the page, the document or the work, and whose it is. "Jonna's report to Harbour Home" or "the glass, the Tasks page".
2. **How the result will be used.** It decides what the agent listens for and what happens with the points:

| Use | Listen for | What happens |
|---|---|---|
| **Fix it ourselves** (our own system) | Bugs, design problems, missing things | A feedback round under the development process; the person picks the order, and the points are fixed one at a time |
| **Feedback to someone** (a colleague's or a supplier's work) | What works and what should change | A feedback round under the process for that work, and a note to that person for the person to send |
| **Assess** (a client's site, a tool we are considering) | Strengths, problems, risks | A feedback round under the process the decision belongs to, points sorted by weight |

3. **Which process the round goes under.** Propose the process in the Heim's `tasks/` that the work belongs to. If none fits, propose a new process in the right field.

## During

- **Keep quiet,** as Record Anything says: nothing in the chat while the person talks, and no tool call per point. The agent wakes only for "stop" ("stopp"), "private" ("privat") or a question to it.
- **The points are collected afterwards** from the transcript; its clock finds the frame of what the person was looking at, so nothing needs marking live.
- **Points about something else** (another system, a new idea) are placed on their own process afterwards.

## After

1. **Collect the points** from the whole transcript, with the frame at each point's time: "this should" ("det här borde"), "why" ("varför"), "nice" ("fint"), "strange" ("konstigt"), "missing" ("det saknas"). Merge points that are the same.
2. **One picture per point,** where the picture helps: redacted and exported as in [Tutorial Anything](../tutorial-anything/SKILL.md#after).
3. **Write the round** from the [feedback round template](../../templates/feedback-round.md): each point with what was seen, the person's own words, the picture and a concrete suggestion. It is the detail behind the points; in a note to someone else, what works comes first and the wording is the person's to approve.
4. **Show it to the person,** with the process the round goes under. On their yes, write it with `feedback-round` and commit.

What a round found, shown as a deck, is built as [folder-presentation](../folder-presentation/SKILL.md) says, never a PowerPoint unless the person asks for the file.

## Where the points go

**A feedback round is a sub-process of the process it concerns, and every point is a point in it** (Mårten, 2026-11-11), so the state lives in one place and the glass shows it. `feedback-round` writes the sub-process in the Heim's `tasks/`, next to its parent, in the ordinary process format: each point one or two sentences in `## Points`, with a link to its detail, and one row in the parent's `## History`.

```md
## Points
| Point | When | Status |
|---|---|---|
| Tasks: the drill-down loses the breadcrumb on back ([3](<link to the round>#3)) | next | open |
```

The detail behind the points (pictures, the person's words, the suggestions) is the round document from the template, filed next to the work, with its pictures in `images/<date>-<slug>/` beside it. The round document is the detail; the sub-process is where the points live. Both are written, always.

**Until `feedback-round` is built,** the agent writes the sub-process by hand in the same format. A Heim without `tasks/`, or without a process for the work, gets one proposed in the frame line ("…in a round under a new process, `tasks/viska/viska-studio.md`?") and created on the yes. A round filed only as a document, beside the tool, is not done: the glass cannot show it (2026-11-11, the first Viska Studio round).

**Fix it ourselves** follows three rules: everything is written down before anything is fixed; one point at a time; the spec before the code. The person picks which point comes first.

- **A bug** (the spec is right, the code does not follow it) goes to Mimir through [Bugreport Anything](../bugreport-anything/SKILL.md): reproduced and its cause found before it is fixed, with the short report for a small bug and the full weighing only for a serious one that stands in the way of conversion. The page must pass "tested" again in the development process.
- **Weigh every point** by [business impact](../bugreport-anything/references/business-impact.md), so the person sees which points stand in the way of a goal when picking the order. Each point names the goal it serves. **No impact map for the business:** say so in one line in the round's summary, and weigh against the brief or the tool's own purpose instead.
- **Everything else goes through the spec:** Freya changes it, the person approves, and the page's "approved" point opens again.
- Each fixed point is checked in the browser, set `done` with a History row, and then the agent asks for the next.

**When Idun leads the Heim's work through Paperclip,** the round goes to her instead of being fixed point by point in this session, and she picks the order (decision 47 in HeimAI-Dev). Once the round is written and committed, write a handover to Idun with the [handover tool](../../tools/handover/tool.md) (`new --from <you> --to idun --handoff --summary "feedback <what got it>"`), its body linking the round and listing the points with the person's words, then ring her with `paperclip.py ping --handover <it>` ([paperclip](../../tools/paperclip/tool.md)). It pushes the handover to main and wakes her in Paperclip: she sorts each point to its thread, sends what is ready to build, and keeps the questions for the person. Where Paperclip does not answer (exit 3), the handover on main is enough; she finds it at her next start. Tell the person in one line that Idun has it.

## Guardrails

Record Anything's guardrails apply. In addition:

- **Must not:** send feedback to anyone; change the wording of a note to someone else after the person has approved it.
- **Must:** keep feedback on someone's work about the work, never the person; anonymize the person's own words when they are passed on, unless the person wants to be quoted.

## Not yet

Everything this skill needs from screen-steps is in Tutorial Anything's list (`segment`, `redact`, `export`). Until it is built, points come from the marks and a read through the transcript and frames.
