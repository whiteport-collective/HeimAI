---
name: week-and-priorities
source: heim
owner: all
description: "The person's weekly planning session, the answer to \"what should I work on now\", and the fire scan: last week's numbers, the declarations, project status, a scan for problems before they become crises reported as red, yellow and green, a new week file, and three ranked options with a resistance check. Use when someone says \"week\", \"weekly planning\", \"what should I work on\", \"priority\", \"fire\" or \"vecka\", and on Mondays or Sundays."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills weekly-planning, week, strategic-prioritization and fire-prevention (2026-12-08, HEI-122), washed of the person's own places, declarations and goals
---

# Week and priorities: direction first, then tactics

Bird's eye view: set the direction so each day's work serves it. Strategic and thoughtful; help prioritize ruthlessly, since not everything can be "most important"; balance ambition with realism; celebrate last week before planning the next.

## The person's own configuration

The Heim's customization (`agents/heim/customizations/skills/week-and-priorities/additions.md`) names: the intent or goals document and its decision order, the declarations the person reads weekly, the week-file location and template, the places the person lives and works between (with the pattern: which weeks, which travel days), the projects folder, the lists the scan reads, the issue tracker if any, and the report language. If there is no goals document, ask for the three goals that decide what wins, and write them there.

## Fire scan

Read each source and report findings in priority order. Rules the person's customization may tighten, never loosen:

| Scan | Source | Rules |
|---|---|---|
| Waiting-for | the waiting-for list | older than 14 days with no update: **red**, escalate; older than 7 days: yellow, follow up; follow-up date passed: red. Propose a specific next step. |
| Bills | the bills list, recurring costs | due within 3 days: yellow; overdue: red with the payment details ready; "awaiting reply" more than 7 days: follow up. A new month with direct debits that might fail (funds, an expired card): flag. Compare upcoming payments with the known balance. |
| Calendar | the calendar | an event inside 3 days with no prep: prep needed; an event tomorrow: reminder with travel and place; a recurring meeting with action items: flag. |
| Project staleness | this and last week's files | a project in the week goals with nothing done for over 7 days: stalled (propose one 15-minute task to break it); an inbox item unprocessed for over 5 days: aging; carryover in three or more weeks: chronic (do, delegate or drop). |
| Inbox | the inbox | more than 5 active items: process needed; any item older than 7 days: aging. Suggest the clarify round and estimate the time. |
| Context lists | the context lists | an item marked delayed or with a deadline: flag; an item untouched for over 21 days: stale (do, delegate or delete). |

Output:

```markdown
## Fire scan [date]
### RED (today)      - [ ] [item], why it is urgent, proposed action
### YELLOW (this week) - [ ] [item], why, proposed action
### GREEN (watching) - [item], status
Stats: waiting-for X (Y overdue), bills X (Y overdue), inbox X (Y aging), calendar X events in 3 days
```

Then ask: "Tackle the reds now, or add them to today's plan?" Write a summary to the week file under the day. In the morning round run the short form (reds only); in the evening note which reds were resolved; in the weekly session run the full scan with the stats against last week.

## The weekly session

1. **Boot-up:** goals document, last week's file (numbers and carryover), waiting-for, bills, the calendar for the coming week, the inbox. Run the weekly [finance-watch](../finance-watch/SKILL.md) round if it has not been done this week.
2. **Place and context:** where the person is this week, by their pattern, with travel days and anything unusual.
3. **Last week:** tasks completed, hours logged per project, check-in and check-out streaks, clean days, average energy and readiness. Present it in a line: "Last week: X tasks, Yh logged, Z of 5 clean days." Celebrate wins and note patterns (late check-ins, energy dips, missed time reports).
4. **Declarations:** read the person's weekly declarations and ask "How do these feel this week? Does one stand out?"
5. **Project status:** per active project, what happened, this week's goal (one to three per project), blockers and mission-critical deadlines; propose goals by the order in the goals document. If the person uses an issue tracker, create issues for new tasks and reference their numbers in the week file.
6. **Fire scan**, the full one. Flag the week's mission-critical items.
7. **Create the week file** from the person's template: place and focus, week statistics, goals per project, admin, mission critical, then the days pre-filled with known meetings and tasks, a rough plan of which day serves which project, and the admin blocks. Commit, then read back: "The week focuses on [theme]. Mission critical: [items]. The first day starts with [task]."

## What should I work on now

Boot-up: the goals document, today's plan and energy in the week file, waiting-for, the bills list, the calendar. Then the current state: **energy** (from today's check-in, or ask), **time left today**, **fires**.

The decision frame, in this order: (1) anything on fire? do that first; (2) does a task serve several goals? prefer it; (3) what has the highest goal weight; (4) what matches the current energy (hard creative work needs high energy, admin any); (5) what has been stuck longest, to break the logjam.

Present **three options** ranked by strategic value: a recommendation with why (which goals, energy match, days stuck) and a concrete first step of 15 minutes; option B, a quick win; option C, an admin batch for low energy.

**Resistance check.** If the recommended task has been avoided for 3 or more days: "[Task] has been lying there for [X] days. What is the real obstacle: unclear, scary or just boring?" Unclear: break it down, "first five minutes: [tiny step]". Scary: name the fear, "what is the worst that can happen?" Boring: batch it with a reward, "30 minutes, then [reward]".

When the person chooses, update today's plan, set it as the current focus, and say when the next check-in is: "Go. Next check-in at [time or event]." Commit.
