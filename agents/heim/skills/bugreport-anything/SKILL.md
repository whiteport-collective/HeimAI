---
name: bugreport-anything
source: heim
owner: mimir
description: Takes a reported problem (a feedback point, a user test finding, something the person shows or says, a warning from the Watchdog), reproduces it itself, splits it into subsystems to find the cause, and writes a bug report with cause and effect, in the agreed format or in the system the Heim uses. Weighs the bug against the impact map (which business goals it stands in the way of) with an estimate of what it costs per month to leave it. Use when someone says "bugreport anything", "this is a bug" ("det här är en bugg"), "something is broken" ("något är trasigt"), "check why" ("kolla varför"), or when Feedback Anything or Usertest Anything finds a bug.
used_by: [mimir, freya, saga, idun]
version: 0.1.1
tools: [heim/meeting-live, heim/screen-steps, heim/browser-check, heim/feedback-round]
workers: [heim/bug-reproducer]
templates: [heim/bug-report]
references: [business-impact]
apps: [ffmpeg]
---

# Bugreport Anything

A bug report is worth something when the person who fixes it can see the bug happen, knows where it comes from, and knows why it matters now. Bugreport Anything does the work between "something is wrong here" and a fix: it reproduces the problem itself, narrows it to the subsystem where it starts, separates cause from effect, and weighs it against the business goals with an estimate of what it costs to wait.

It comes after the other Anything skills: a bug found in [Feedback Anything](../feedback-anything/SKILL.md) or [Usertest Anything](../usertest-anything/SKILL.md) comes here before it reaches the code.

## Start

Take in what is known: the person's words, the feedback point or finding with its clip and picture, an error message. If the person wants to show it, record with [Record Anything](../record-anything/SKILL.md), setting Steps, and mark `problem` when it happens. Ask nothing that the material or a first try answers.

## Reproduce

The agent makes the bug happen itself before anything else is written.

1. **Same conditions:** the same page, data, browser or device, user role and version (commit or release) as when it was seen.
2. **The shortest path:** strip the steps down to the fewest that still make it happen. That path is the report's "Steps to reproduce".
3. **How often:** every time, or n of m tries. An intermittent bug gets its tries counted, and what differed between them.
4. **Where:** locally or in a test environment first. In production only by reading, never by an action that sends mail, takes money, changes or deletes real data, without the person's yes.
5. **Cannot reproduce:** say so, with what was tried, and keep the report open as "not reproduced" with the original evidence. Never guess a cause that was not seen.

## Find the cause

Split the system into its subsystems and check each one against the bug, from where the user sees it inwards:

| Subsystem | Look at |
|---|---|
| Interface | What renders, the console, the states in the spec (`browser-check`) |
| Content and configuration | Texts, settings, feature flags, environment variables (names only, never values) |
| Network and API | Requests and responses, status codes, timing |
| Logic and data | The code path, the data it reads and writes, recent commits touching it (`git log`, and `git bisect` when a version that worked is known) |
| Integrations | Third-party services, keys and their limits, webhooks |
| Hosting and infrastructure | Deploys, DNS, certificates, server logs, resources |

For each subsystem: affected or not, and the evidence. Then write the chain from **cause** (where it starts) through **effect** (what breaks downstream) to **what the user sees**. Mark the cause **confirmed** when the bug disappears when the cause is removed or bypassed, else **hypothesis**, with what would confirm it.

**One report per cause.** Several symptoms with one cause are one bug; one reported problem with two causes becomes two bugs, linked to each other.

## Weigh it

**The report scales with the bug** (Mårten, 2026-11-11). Every bug gets its severity for the user: 4 blocks the task, 3 major, 2 minor, 1 cosmetic.

- **A small bug** (severity 1–2, or one that does not stand in the way of conversion) gets a short report: reproduced, the cause, the fix and how to verify it. No impact-map weighing, no cost estimate. A home button that does nothing is this kind.
- **A serious bug that stands in the way of conversion** (severity 3–4, and it blocks something the business needs to happen: a sale, a sign-up, an assignment, an objective in the impact map) gets the full weighing by [business impact](references/business-impact.md):
  1. **Which goals it hinders:** the goals and objectives in the impact map, the personas it hits and the force it blocks or the fear it confirms, in one sentence.
  2. **Priority** from severity and business impact, with the reason when the order is not obvious.
  3. **Cost of leaving it:** per month, as a range, with the assumptions in a table.

## Write and file

1. **Write the report** from the [bug report template](../../templates/bug-report.md), leaving out the business impact section for a small bug: the summary, the business impact, the steps to reproduce, expected and actual, the evidence (redacted pictures, clip names, console and log excerpts with secrets removed), the subsystems, cause and effect, a proposed fix, and how to verify it, which becomes the test.
2. **Show it to the person.** On their yes, file it:
   - **Always** as a point in the development process it concerns, written with `feedback-round`, so the glass shows it; the page must pass "tested" again after the fix.
   - **Where the Heim keeps bugs,** if its floor plan or `AGENTS.md` names a system: a GitHub issue in the repo (`gh issue create`, labelled with severity and subsystem), or the client's own system in its format. Otherwise the report is a markdown file next to the work: `bugs/<date>-<slug>.md`.
3. **The fix is not part of the report.** Mimir takes it in the build when the person picks it, unless the person says to fix it now.

## Guardrails

Record Anything's guardrails apply. In addition:

- **Must not:** reproduce by an action in production that sends, charges, changes or deletes without a yes; put secrets, tokens or personal data from logs into a report; present a hypothesis as a confirmed cause; present the cost estimate as a fact.
- **Must:** reproduce before writing a cause; show the cost estimate's assumptions; write the verification so the fix can be tested.

## Not yet

- `browser-check` is planned for Mimir's build skill, not built. Until it is, reproduce in the browser by hand with the same rules.
- A ready connection to systems other than GitHub issues: added the first time a Heim uses one.
