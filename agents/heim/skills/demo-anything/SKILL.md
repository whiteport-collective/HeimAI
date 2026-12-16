---
name: demo-anything
source: heim
owner: freya
description: Takes the person through what an agent has built, one step at a time, as a guided presentation, a tour in the glass when what was built shows there and a page in Claude's app when it does not, with one demo file as the record. Each step says what the person is looking at, how we got there and what to think about; the person responds, the agent writes their feedback into the same file, and goes on to the next step. When the demo is done, the file holds the feedback sorted for the development plan and is handed to Idun. Use when someone says "demo anything", "give me a demo" ("ge mig en demo"), "show me what you built" ("visa vad du byggt"), "take me through it" ("ta mig igenom det"), "how do we go through what is built" ("hur går vi igenom det som är byggt"), or when the person wakes a demo handover from Idun.
used_by: [mimir, freya, saga, idun, viska]
version: 0.4.4
tools: [heim/open-glass, heim/vscode-browser, heim/handover]
templates: [heim/demo]
---

# Demo Anything

After a build, the person has to understand what was made before they can judge it, and a report in the chat does not do that: it is a lot to read, and it describes screens instead of showing them. Demo Anything turns the build into a short presentation that the agent leads: one step at a time, each with its picture and a few plain sentences, then the person's turn. The person only looks, reacts and says "next" ("nästa").

**The demo is a tour in the glass** whenever what was built shows there (Mårten, 2026-12-03, translated: "but wait, the glass is supposed to have a fully defined tour function, use it"): the person walks it where the thing lives, with the ring on each part. Everything said is kept in **one demo file**: the steps, the person's feedback as it comes, and at the end the feedback sorted for the development plan. It is the record of what was shown and said, and what Idun receives. A page in Claude's app is the fallback, for what the glass cannot show.

It is [Feedback Anything](../feedback-anything/SKILL.md) turned around. In Feedback Anything the person drives and the agent listens; here the agent drives and the person listens and answers.

(Mårten, 2026-12-02, translated: "a Demo Anything skill where you take me through a presentation of what you built, step by step. You navigate and explain, I respond and give feedback, and then you go on to the next step." And: "in Claude's own app, so the skill needs a universal demo format where each step is presented with what I am looking at, how we arrived at exactly that and what I should think about; as I give my feedback you save it in the same file, and when the demo is done the feedback is in the same file, so it can be handed over to Idun to put into the development plan.")

## A demo handover from Idun

When Idun leads the work through Paperclip (decision 55 in HeimAI-Dev), there are no checkpoints for the person between their order and the demo: Idun checks, approves and merges each step herself. When a fair-sized group of changes is on main, she writes a **demo handover** (to Idun, `--handoff`): what was built, the tour to walk (always, written and checked before the handover is pushed, step 6) (Mårten, 2026-12-07), the open questions, and the production deploy to ask for. The person wakes it on their own computer when they have time (Mårten, 2026-12-05, translated: "when it is time to look at something, I get an Idun handover that I can wake on my own computer and record, and that agent sends the finished, documented changes back to you in the Lighthouse").

- **Ready to run on their computer:** pull main, start the glass's dev server against the real Heims, and walk the tour once before asking.
- **The tour comes with the handover** (Mårten, 2026-12-07, after a demo walked in the chat with no tour, translated: "In this demo I miss the tour", "I don't see what I should look at, what does the demo cover?"): the handover names the tour file and its link, one tour step per demo step (Setting up, step 6), checked with the ring in place. A demo handover with no tour is not ready: whoever writes it makes the tour first; whoever gives it from one that has none writes it before the first step, never walks it in the chat. The glass's own browser pane may lack a dictionary (every Swedish word red there): check the tour in the person's own browser.
- **Recorded:** the person records the demo with [Record Anything](../record-anything/SKILL.md); the recording stays on their computer.
- **Then Start, below,** as with any demo.

## Start

**Ask first, in one line:** "Are you ready to receive a demo?" ("Är du redo att ta emot en demo?"), with what it covers and about how long. Nothing is prepared before the yes; on a later time, the agent notes it in the session file's Next.

On the yes, the agent sets up the presentation (below) and opens the page; the first step follows in the same message as the link.

## Setting up the presentation

1. **What is shown.** Everything built since the person last looked, from the session file's Done and the story's acceptance criteria. What has nothing to see (a tool fix, a refactor) gets one line in the file's opening, not a step.
2. **Show the thing built, not the method's files** (Mårten, 2026-12-07, translated: "this presentation is messy … we are too deep in the meta discussions"): a demo of a design method shows the sketches and the glass drawing them, never the page's file, the scenario's file or the skill. **The steps, in the user's order.** Follow the scenario or the user's path, not the order it was built in. One step is one screen or one state. At most ten steps; a longer demo is split into parts the person can take on different days.
3. **Each step from [the template](../../templates/demo.md):**
   - **What you are looking at:** the screen and its parts, in plain words.
   - **How we got here:** where it comes from: the scenario, the spec, what the person said earlier, and every choice the agent made where the spec left it open, with the reason.
   - **Think about:** the two or three things the person is best placed to judge here.
   - **Status:** checked (seen working), not checked (built, not seen), or decided by the agent.
   - A screenshot, and the address where it can be seen live.
4. **Ready to run:** the dev server running, and on localhost the files origin (`127.0.0.1:8798`) beside the glass, or html previews stay white (Mårten, 2026-12-07), the test data in place and made up (never a real client's), each step opened with [vscode-browser](../../tools/vscode-browser/tool.md) and its screenshot taken and looked at. Never describe a screen not seen. A step that does not work is fixed first, or taken out and named in the opening.
5. **The file** goes in the project's `05-progress/demos/<YYYY-MM-DD>-<slug>.md`, its screenshots in `images/<YYYY-MM-DD>-<slug>/` beside it. Commit it before the first step.
6. **Show it as a tour in the glass:** write the tour in the person's own Heim, `tours/<YYYY-MM-DD>-demo-<slug>.md`, since the glass reads tours there and nowhere else, in the [open-glass tool's format](../../tools/open-glass/tool.md#a-tour), one tour step per demo step: `Go:` where it lives, `Show:` the part to look at, and **one sentence** of explanation, with at most one line of comment under it, such as the question to think about (Mårten, 2026-12-15, translated: "The explanation in the tour is to be one sentence and possibly a comment"). The rest of the step stays in the demo file. Mark it for this session only (`· session <session-id>`), check each step's ring with [vscode-browser](../../tools/vscode-browser/tool.md) as the tool says, and give the person the tour's link. Where `Show: ui` would find the wrong element (the smallest one with that text), the element needs a `data-tour` name in the glass's code: say so in the opening and point at it with `Show: text` or `region` meanwhile.
7. **The fallback, a page in Claude's app,** for what the glass cannot show (a script's output, a file outside any Heim): publish the demo file as a Markdown page with the Artifact tool, its screenshots passed with it. Without the Artifact tool, the person reads the file in the editor; the format does not change.

## Each step

**Or all at once:** the person may walk every step first and give all the feedback afterwards, in one go or in one recording ([Record Anything](../record-anything/SKILL.md)). The agent then writes it into the file step by step, in the person's words, and reads back where each point landed.

1. **Take the window to the step's place, then point to it** (Mårten, 2026-12-13, demo 8 step 4, translated: "I don't understand what can be moved … nothing happened"; story 5.23 AC7). When the step's place is in another folder or another Heim than the window shows, first take the person's window there with a `new` mark on that place in your session file's `## Marks` (a folder ends with `/`; the window follows it, open-glass 4.10 AC14), and only then point to the step. Never send the person to an address written in text. For a tour, the step's `Go:` is that place. When a demo crosses Heims, walk it once yourself before the person does and check that the window followed.
2. **Point to the step** in one short message: its number and name, and the question at its end ("Feedback, or next?"). The page carries the explanation; the chat does not repeat it.
3. **Take in the answer:**
   - **Feedback:** write it under the step's **Feedback**, in the person's own words, with a short note of what it concerns when that is not plain. Republish the page if there is one, and confirm in one line ("Noted on step 3"). Do not fix it during the demo, and do not defend the design: ask only what is needed to understand the point.
   - **A question:** answer it in the chat; if the answer belongs in the step, add it to **How we got here**.
   - **"Show me" or "try it":** do it live in the browser and show the result; add a screenshot to the step when it shows something new.
   - **"Next" ("nästa"):** mark the step done (its Feedback reads "No feedback" if none was given) and go on.
   - **"Stop" ("stopp"):** end the demo where it is; the file shows which steps are left, and the session file's Next says to go on.
4. **Something breaks during the demo:** say so plainly, write it as feedback on that step (a bug), and go on. Fix it during the demo only if it is a minute's work and the person says yes.

## After

1. **Sort the feedback** in the file's last section, **Feedback for the development plan**: every point from the steps once, each a bug (the spec is right, the code is wrong), a change (to the spec or the design) or an idea, with the step it came from, its weight by [business impact](../bugreport-anything/references/business-impact.md), and a proposed order.
2. **Read it back** to the person, who corrects, adds and picks the order. Set the file's status to `done` and commit it; close the tour (`closed` after the `·`), or republish the page.
3. **Document each change before it goes back** (Mårten: "de färdigt dokumenterade ändringarna", the finished, documented changes): write it into the documentation it changes (the story's acceptance criteria in the PRD, or the spec, with the person's words and the date, and a change log row), and write it as a point in its thread with what done means. What only the person can decide is asked during the demo, never left for Idun. What comes back is then ready to build ([document-before-development](../../guardrails/document-before-development.md)).
4. **Ask for the ok to production:** what was shown is already on main; ask in one line whether it may go out, and write the answer in the demo file.
5. **Hand it to Idun** with the [handover](../handover/SKILL.md#handoff-one-task-to-another-agent) skill's handoff (`--to idun`), the demo file and the points linked, the ok to production stated. When Idun leads the work through Paperclip, ring her with `paperclip.py ping --handover <it>` ([paperclip](../../tools/paperclip/tool.md)), as [Feedback Anything](../feedback-anything/SKILL.md) does: she sends the points to be built and deploys on the ok. Without Paperclip the handover alone is enough; she finds it at her next start.

The deck that stays in the folder after a demo is built as [folder-presentation](../folder-presentation/SKILL.md) says, never a PowerPoint unless the person asks for the file.

## Guardrails

- **Must not:** merge, push, deploy or send anything during the demo; show pages with private data (a mailbox, a bank, a real client's folder); change the person's words in **Feedback**.
- **Must:** ask before the demo starts; show as working only what was seen working, and say plainly what was not checked; use made-up test data; keep each step short enough to read at a glance; republish the page, when there is one, after every change to the file.

## Not yet

- A demo recorded as a video for someone not in the room: [Tutorial Anything](../tutorial-anything/SKILL.md) records a path that works, and could record a demo too.
- The feedback typed in the glass under each tour step (the glass's replies, `> <login>, <date>: <text>`) and collected into the demo file by the agent.
- The two scripts made for the first tour demo, `capture.py` (a screenshot per step with Playwright, without the sidebar) and `render.py` (the demo file as a page), beside its images in open-glass `05-progress/demos/images/2026-12-02-map-in-workshops/`, could become this skill's own tools.
