---
name: usertest-anything
source: heim
owner: freya
description: Runs user tests with real people doing a real task (installing Heim, setting up an agent, using the Open Glass), records each session with Record Anything, and writes one research report across all sessions. The key insights come first, then every finding, ordered by severity and impact on the business goals in the impact map, each with what happens and the video evidence that proves it, and at the end recommendations for design, content and functionality. Participants are anonymized as User 1, User 2. Every recommendation becomes a point in a sub-process, ready for agentic development. Use when someone says "usertest anything", "usability test" ("användningstest"), "user test", "let's watch someone try it", or when a feature is ready for its first outside users.
used_by: [freya, saga, mimir, idun]
version: 0.3.2
tools: [heim/meeting-live, heim/screen-steps, heim/feedback-round]
workers: [heim/session-analyst]
templates: [heim/usertest-report]
references: [bugreport-anything/business-impact]
apps: [ffmpeg]
---

# Usertest Anything

**Open with the question** (Mårten, 2026-12-09, story 5.20 AC2b): unless the task already says, ask what this is for and how it is to be shown in the glass, with your own proposal ([never passive](../../templates/handover/session-lines.md), During).

The fastest way to find out what is hard is to watch people who have never done it. Usertest Anything turns one or more recorded sessions into a research report that the team believes, because every finding shows how many saw it and links to the moments in the video that prove it. It ends in recommendations that agents can start on the same day.

It shares the recording and the redaction with [Tutorial Anything](../tutorial-anything/SKILL.md). A tutorial records the path that works; a user test records where real people leave it. When a guide for the task exists, it is the expected path, and every deviation from it is a candidate finding.

## Before the first session

1. **The question the test answers.** One or two research questions, tied to what the business needs to know: "Can a new user install Heim and get an agent to answer, without help?" They decide what the report leads with.
2. **The tasks.** Written as the participant will hear them, a goal without instructions on how. Note the expected path for each: the guide if there is one, else the steps as the team would do them.
3. **The participants.** Five per round finds most of the problems that matter; more rounds of five after fixes find more than one large round. Note each participant's profile (experience, role, device), never their name in the report.
4. **One test plan for all sessions,** so they can be compared: the same tasks, in the same order, with the same words.

## Each session

1. **Consent first.** The participant hears, before anything is recorded: the screen and their voice are recorded, an AI transcribes it, the recording stays private with the team, and the report refers to them only as "User 1". Their yes is the first thing on the recording. Ask which pronoun the report should use (he, she, they; in Swedish han, hon, hen).
2. **Agree the rules:** think aloud; the facilitator does not help unless the participant asks or is stuck for more than three minutes, and then gives the smallest hint that moves them on. Every hint is itself evidence.
3. **Record** with [Record Anything](../record-anything/SKILL.md), setting Steps, on the participant's computer or their shared screen. Mark `struggle` when they hesitate, backtrack or sigh, `hint` when the facilitator helps, `step` at each milestone of the expected path, and `done` or `gave-up` at the end of each task. The agent does not help either.
4. **After each session,** a short set of questions: how hard each task felt (1–7), and what they would change. Same questions every time.

The key from name to "User n" is kept only in the airlock, next to the recordings. It never leaves the computer.

## After: one report across all sessions

A report can hold one session or many. Add a session to an existing report whenever a new one is recorded; the findings are synthesized again.

1. **Find the candidates in each session** with `screen-steps struggles <dir> [--expected <guide>]`. It combines the marks with signals in the recording:

   | Signal | What it looks like |
   |---|---|
   | Stalled | No screen change and no progress for 20 seconds or more |
   | Backtracking | The same screens back and forth, or undo after undo |
   | Repeated clicks | The same spot clicked again and again |
   | Errors | An error dialog or message on screen |
   | Searching | Help pages, a web search, scrolling up and down for something |
   | Words | "hmm", "where is" ("var är"), "I don't get it" ("jag fattar inte"), "what does … mean" ("vad betyder"), a sigh, a question to the facilitator |
   | Off path | A step the expected path does not have, or a step it needs that was skipped |
   | Slow | A step taking much longer than in the guide |

   Per session, the [Session Analyst](../../workers/session-analyst/worker.md) worker does this step, the next, and steps 4 and 5 for that one session: ordered with the recording's folder, the transcript, the participant as User n, their pronoun, the test plan and the guide, it writes `findings.md` in the airlock with proposed severities, the clips to cut and the frames to redact. The synthesis across users and everything after it stay yours, with the person who ran the test.
2. **Write observations, not conclusions,** one per candidate that holds up when you watch it: who, which task, the time, what happened. Successes count too.
3. **Synthesize across users.** Group the observations into findings: the same underlying problem, seen by one or more users. Fill the observation matrix (finding × user). A finding seen by one user is still reported, with that number.
4. **Write each finding as an insight:** the headline says what it means, not what happened. Under it: what happens, why it matters, how many saw it ("4 of 5 users"), where, the severity, and the evidence: a clip per user who showed it (`clip`, from a few seconds before to a few seconds after), one or two quotes, and a redacted picture.
5. **Rate the severity** on Nielsen's scale, after all findings are written, not while looking for them. Severity weighs how many it affects, how badly, and whether they get past it once learned:

   | Severity | Means |
   |---|---|
   | 4 Catastrophe | They could not continue, or gave up. Fix before anyone else uses it |
   | 3 Major | They got there, but lost a lot of time or confidence |
   | 2 Minor | A delay or an irritation they got past |
   | 1 Cosmetic | Noticed and commented on; fix when there is time |

   The agent proposes, the person who ran the test confirms: one rater alone is not reliable.
6. **Weigh each finding against the business** by [business impact](../bugreport-anything/references/business-impact.md): which goals and objectives in the impact map it stands in the way of, which persona it hits and which force it blocks or fear it confirms. Then its priority, from severity and business impact.
7. **Every finding goes in the report,** however small, ordered by priority. Nothing is left out to keep it short; a cosmetic finding with low impact comes last, but it comes.
8. **The key insights** open the report: the patterns behind the findings that answer the research questions and weigh most against the business goals. They summarize; they do not replace the findings.
9. **Write the recommendations,** grouped as design, content and functionality. Each says what to change, which findings it solves, which goal it serves, and its priority. Severity is the user's pain; priority adds the business impact and the cost of fixing. A finding that is a bug in the product goes through [Bugreport Anything](../bugreport-anything/SKILL.md) before it is fixed.
10. **Write the report** from the [user test report template](../../templates/usertest-report.md), and show it to the person who ran the test, with the list of what was redacted.
11. **On their yes,** every recommendation becomes a point in a sub-process under the process it concerns, written with `feedback-round` as in [Feedback Anything](../feedback-anything/SKILL.md#where-the-points-go), with a link to its place in the report:

   | Where the change is | Process | Who usually takes it |
   |---|---|---|
   | Design or functionality | The feature's development process | Freya when it needs design first, else Mimir |
   | Content, or the guide | The guide's or the content's process | Saga, with Tutorial Anything |
   | How an agent installs or guides | The process for that skill | Idun |

The report shown as a deck is built as [folder-presentation](../folder-presentation/SKILL.md) says, never a PowerPoint unless the person asks for the file.

## The video evidence

Every finding links to the moments that prove it, so nobody has to take the report on trust.

- **Clips are named by finding and user:** `f3-user2-04m12s.mp4`. The report lists them in the finding's evidence table and in the clip index at the end.
- **Clips stay in the airlock,** like all recordings. The report points to them by name, and the Open Glass plays them on the computer where they are. A clip anyone else is to see is washed and let out through `airlock release` first, the participant's face and voice included.

## Guardrails

Record Anything's guardrails apply. In addition:

- **Must not:** put a participant's name, face, voice or private details in any repo; keep or share anything a participant has not agreed to; test with someone who cannot freely say no without saying so in the report.
- **Must:** refer to participants only as User n, with the pronoun they chose; separate what happened from what it means; report how many users saw each finding; delete a participant's recording when they ask.
- **The participant is never the problem.** Findings describe what the product, guide or process did, not what the person did wrong.

## Not yet

- `struggles` and `clip` in screen-steps are specified, not built. Until then, candidates come from the marks and a read through the transcript and frames.
- Camera recording of the participant: not used. If it is added, faces are redacted like everything else.
