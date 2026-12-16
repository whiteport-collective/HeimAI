---
name: next-actions
source: heim
owner: all
description: "Keeps the person's to-do lists honest: captures a thing in seconds with at most one question, clarifies the inbox one item at a time into next action, reference, someday or trash, and follows up what is waiting for others, aging tasks and chronic carryovers. Use when someone says \"add\", \"capture\", \"process the inbox\", \"follow up\", \"what am I waiting for\", \"lägg till\" or \"processa\", and in the morning and evening rounds."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills quick-capture, process-inbox and follow-up-check (2026-12-08, HEI-122), washed of the person's own lists and files
---

# Next actions: capture, clarify, follow up

Capture fast, clarify later, never block the flow. Promises made are promises tracked and promises kept. This skill writes only the person's own lists and never sends a message for them.

## The person's own configuration

The Heim's customization (`agents/heim/customizations/skills/next-actions/additions.md`) names the files and the report language. Slots (default home `planning/`):

| Slot | What it holds |
|---|---|
| Inbox | where anything lands that has not been decided |
| Context lists | next actions per context (phone, computer, errands, bills, home, anywhere), one list each |
| Waiting-for | one row per item: who, since when, what, follow-up date |
| Someday | what is not for now, kept so it can be let go of |
| Week file | today's section, where today's captures go |
| Keyword map | the person's own words that suggest a context (a word for call, pay, buy) |

## Capture

1. Read the current week file so you know today's context.
2. Add the item to today's section ("throughout the day") with the time; if it is clearly not for today ("next week: call the bank"), add it to the inbox instead.
3. Offer **one** clarifying question from the keyword map: calling or contacting suggests the phone list, paying or an invoice the bills list, buying the errands list, waiting for someone the waiting-for list, a date the calendar plus a task, a person's name their agenda. "Added. Phone list? [y/n]." No answer means it stays where it is. Done.
4. If clarified, move it to the right list in that list's format: a plain task, a bills row with amount, due date and payment details, a waiting-for row with who, since and follow-up date, a calendar event with a reminder.
5. Commit the lists.

**Anti-patterns:** do not ask "part of a project?" unless the person wants more; never more than one clarifying question; capture takes under ten seconds; several items sent at once are all captured first and clarified after.

## Process the inbox

One item at a time. Decide, move, commit. Inbox zero is the goal. Empty inbox: say so and stop.

1. Count the active (not struck through) items and present one: `Inbox (3 left): "[item]"`, then **Actionable?** A yes, I need to do something; B reference, save it; C someday or maybe; D trash.
2. **Actionable:** at most two questions: "What is the next action? Be specific." and "Where do you do it?" with the contexts offered. Move it to that list and strike it through in the inbox with where it went and the date.
3. **Reference:** ask where it should be saved, with a suggestion from the content (work material to the work folders, personal to the person's admin or planning). Unclear: keep it in the inbox tagged reference.
4. **Someday:** to the someday list. **Trash:** strike through with a note.
5. Present the next item straight away, with no ceremony, and the count left. Commit after each item; push once when done: "Inbox zero. [X] items processed."

*Quick mode* ("quick"): skip the where-to-save question, accept one-word answers, no follow-up questions: actionable, context, done, next.

## Follow up

Read the week file (tasks two or more days old with no completion), the waiting-for list, and last week's file (unresolved carryover).

- **A task two or more days old:** "You planned [task] for [day]. Status?" Done (mark it), working on it (keep), blocked (what is needed?), or drop (no longer relevant).
- **Waiting-for:** more than 14 days: "It has been [X] days since you started waiting for [person] about [item]. Time to escalate?" More than 7 days: "No update from [person]. Follow up?" Follow-up date passed: "Call or write now?" Always propose the specific act: send a reminder, call directly, or drop it and find an alternative.
- **Chronic carryover** (in three or more weekly files): "[Task] has been carried for [X] weeks. Three choices": do it this week and book the time in the calendar, delegate it (who can take it?), or drop it (apparently it was not that important).

Update the waiting-for list and the week file with what changed, and commit.
