---
name: day-rounds
source: heim
owner: all
description: "The person's morning check-in and evening check-out: a silent scan so the agent already knows the state, energy and readiness, a proposed day (not a question), time reported per project, pending tasks kept or dropped, gratitude and tomorrow's plan written to the week file; plus recovery of missing time reports. Use when someone says \"morning\", \"evening\", \"check in\", \"check out\", \"time report\" or \"tid\", or at the start and end of the person's day."
used_by: []
version: 0.1.0
tools: []
copied_from: a person's own Heim, agents/local/skills morning-checkin, evening-checkout, morning, evening and time-report-recovery (2026-12-08, HEI-122), washed of the person's own routines, places and affirmations
---

# Day rounds: open the day with a proposal, close it on paper

Never start the day until the day is finished on paper: the evening round makes sure the person closes the computer knowing exactly what to do first tomorrow. The difference from a plain check-in: **the agent already knows the state, so it proposes and the person confirms.** Few questions, many proposals; accept shorthand for numbers ("E7 R8", "7/8", "good" as about 7).

## The person's own configuration

The Heim's customization (`agents/heim/customizations/skills/day-rounds/additions.md`) names: the week file (one per week, one section per day), the intent or goals document, the lists the scan reads, the person's morning routine per place, what a dashboard is and where it is published, which scans are wanted (mail, social channels, important contacts), whether time is reported and for whom, the report language, and the person's own affirmation style. Everything below is the method; those slots hold the facts.

## Morning

**Boot-up, silent, before saying anything:** the goals document, the week file and yesterday's section (planned versus done), the calendar (today and tomorrow's first event), the mailbox (unread count, anything urgent, an invoice, a payment or a deadline), the bills list (due within 3 days), the waiting-for list (follow-up due today), and the creditor watchlist of [finance-watch](../finance-watch/SKILL.md): inside three days of an alert day, search for that creditor's invoice, and if it is neither found nor in the bills list, surface it as a red alert. Check remote branches or mobile captures not yet merged **before** reading the inbox, since a capture from the phone may hold items that need processing.

1. **Opening, two or three lines:** unread mail, important contacts waiting, the next bill due, and any fire. "Day 2 without a reply from [Person]. Follow up today?" Check that yesterday's time was reported; if not, flag it now.
2. **Energy, readiness and the hardest thing today.** The answer to "what feels hardest?" gives three things: where the friction is, a chance to prepare (break a task to a five-minute first step, offer meeting prep with "what do you want out of the meeting?"), and a pattern over time, written to the week file. An emotional answer is acknowledged, not fixed: "Noted. We take it easy today." Low energy or a travel day lowers the intensity.
3. **Routine:** ask whether the person's routine for the place is done; if not and energy is above 5, encourage it first. Never block the check-in on it.
4. **An affirmation** made from today's energy, what is on the plate and recent resistance, two or three sentences that connect to today's actual work, varied in style, never generic.
5. **Propose the day.** *Today's three most important* (from yesterday's plan for today, carried tasks, calendar, fire flags, and the goals' priority order), *mission critical* (overdue bills, deadlines today, waiting-for due), and an *admin block* of two or three quick wins from the context lists and the inbox. Ask: "Is that right, or do you want to adjust?" On a phone, put what can be done now first: calls, errands, and only the mission-critical items that need no laptop.
6. **Write** the day's entry to the week file (check-in time, place, energy, readiness, challenge, routine, affirmation, meetings, mission critical, top three, admin block), commit, and name the first task: "Start with [task]. Go." If energy is low: "One step at a time. Start with [tiny task]."

If the person is struggling: do not lecture; simplify; make the first task ridiculously small ("what is ONE thing in the next five minutes?"); celebrate any forward movement.

## Evening

Boot-up, silent: today's section, what was planned, what is marked done, tomorrow's calendar. Open with the data, not "how was your day": "You planned [X], [Y], [Z]. How did it go?"

1. **Capture completions** the week file does not show, each with what, how long and which project. **Celebrate** what was actually done ("3 of 3. A clean day."; on a hard day "you showed up and did [one thing]. That is enough"). Track streaks: consecutive check-in and check-out days, and clean days (check-in, check-out and time reported); mark 7, 14 and 30.
2. **Time reporting, if the person reports time.** Not optional: do not go on without it. Per work block: project, hours (rounded to half hours), one line of what, and status (to invoice, internal, barter, pro bono). If the person resists: "60 seconds. Which projects today?" If they cannot remember: offer the calendar events and completed tasks and ask whether they add up to X hours.
3. **Daily hygiene:** a small table of unread mail morning versus evening, subscriptions dropped, and whether bills and payments are clear.
4. **Pending tasks:** make every carry explicit: keep for tomorrow, postpone, or remove, never forward silently. An item carried three or more days: do it tomorrow for real, delegate it, or drop it.
5. **Gratitude:** three things if energy was above 5, otherwise one good thing from today.
6. **Tomorrow:** mission critical (payments, hard deadlines, early meetings), the top three with a first task that can start immediately, and an admin block. Ask "Is that right?"
7. **Write** the check-out (time, completed, time logged, gratitude, tomorrow's plan), commit, and close: "Tomorrow starts with [first task]." A hard day: "Today is closed." A good day: "Build on it tomorrow."

## Time report recovery

When a past day in the week file has no time table, ask for it before going further with the morning (energy 1 or 2 defers it to the evening). Per missing day, help the person remember from that day's tasks, calendar and the commit log: "I see you committed [X] and had [meeting]. Does that add up to about Zh?" Quick entry: project, hours, what, status; shorthand like "Project A 2h readme fix internal" is accepted. Write the table into that day, then summarise: "[X] days filled in, [Y]h logged. Uninvoiced: [Z]h ([customers])", and commit.
