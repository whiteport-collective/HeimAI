---
name: social-publish
source: heim
owner: viska
description: "Publishes or schedules a finished production on the client's social media (Facebook, Instagram, LinkedIn) by driving a visible browser up to the last button, showing a screenshot, and pressing it only after the approver's yes to exactly that post. Use when a production is reviewed and should go out, or someone says \"publish\", \"schedule\", \"post it\", \"publicera\", \"schemalägg\" or \"lägg ut\"."
used_by: [viska]
version: 0.7.0
copied_from: northwind-kommunikation, agents/northwind/skills/social-publish (2026-11-20), rewritten in English with a general approver from the client's governance
tools: [heim/chrome-devtools, heim/meta-business-suite, heim/linkedin-browser, heim/chain]
workers: [heim/publish-facebook, heim/publish-instagram, heim/publish-linkedin]
guardrails: [heim/publish-approval, heim/ai-marking, heim/no-invented-claims]
---

# Social publish: up to the last click, then the yes

Viska does the whole publishing up to the last click: the right files, text and tags per channel, the schedule and the check. The person sees every step in a visible browser and says yes to exactly what goes out. The rule is the guardrail [publish-approval](../../guardrails/publish-approval.md); this skill is the flow around it.

**Platform skills** say what each platform rewards and how a post is packaged for it, and use this flow for the yes: [youtube-publish](../youtube-publish/SKILL.md) so far; LinkedIn, Instagram, Facebook and TikTok get theirs the same way (Mårten, 2026-11-29: a skill for every large platform).

**Done means:** the post is scheduled or published on every channel in the production; its post record (address, time) is written in the post's project; the yes (who, when, what) is in the project's log.


**A planned action runs as issues** (Mårten, 2026-12-20, issue #127): when the whole action is planned in SoMe Studio, its owner starts its chain with [chain](../../tools/chain/tool.md) `start`, which approves every step as written then and makes one GitHub issue per step; the ravens then take one step at a time, and each issue shows its status and, when it stops, why. Nothing is approved post by post then.

## Before publishing: making it

Making a campaign, an action or a post (which object the request is, every field proposed, the recipes, the planned posts, the media, and the action started in the glass) is [social-create](../social-create/SKILL.md). This skill takes over when the person approves the action: each planned post is set `status: approved` and sent to Hugin.

## The publishing routine: the chain, everyone's turns

Publishing an action is a conversation, not one click: the agent uploads and publishes, and the people like, save, comment and repost from their own profiles, in the order each network rewards (Mårten, 2026-12-14: "[Agenten ska ju så klart kunna läras upp i den ädla konsten att lägga upp hela publiceringsrutinen.]{lang=sv}"). The glass draws the action's `## Kedjan` as that conversation, *Publishing*, where each person presses *Done* on their turn ([open-glass](../../../../../../open-glass/prd/prd.md) story 3.33).

- **The order lives in the platform skill.** Each network's order of turns (who does what, after which step, within how long) is written in its platform skill, [youtube-publish](../youtube-publish/SKILL.md) for YouTube, the others' as they come; this skill holds none of its own.
- **Write each new action's `## Kedjan` from it** when the versions are made: one row per step, `| # | Konto | Vad | Vem | Efter | Tid | Status |` (`| # | Account | What | Who | After | Time | Status |` in English), the agent's steps and the people's turns alike: like, save, comment and repost from their own profiles (`type: profile`, each with its own version in the person's voice), share to a group. `Konto` names the account, the network and, for a format other than the default, the format (`Coastwind, YouTube, short`); `Vem` the agent or the person by name; `Efter` the step it follows; `Tid` how soon after it (`inom 1h`); `Status` `öppen` until done, then `klar <date>`. A person gets a turn only when they have a Heim the glass knows; anyone else is not in the round.
- **A correction is learned.** When a person corrects the order or a step ("comment before the likes on LinkedIn"), write it into that network's platform skill the same day, with the person's words, translated, and the date, so the next action's chain starts from it; change the action at hand too.
- **The agent's own steps** it marks done itself, `klar <date>` in the row, when the step is done; a person's turn is theirs to mark with *Done* in the glass. A 👋 line for a person in the queue is their turn sent from the thread: do nothing with it but leave it for them.

## Before

- **The production is reviewed:** the files for each channel are ready (in the production's record, or in `<project>/posts/<post>/<channel>/` on the client's drive).
- **The text per channel** is in the client's voice (`brand/tone-of-voice.md`) and follows the channel's document in `marketing/channels/` (its requirements: length, sizes, tags, and house rules such as whether hashtags are used). Every fact in it is checked against a source ([no-invented-claims](../../guardrails/no-invented-claims.md)).
- **Tagged accounts** are checked: the right account, and that it exists.
- **AI material is marked:** an image, sound or video made or altered with AI ([ai-marking](../../guardrails/ai-marking.md)).
- **The approver** comes from the client's governance: who may approve what is published in the client's name. Without one named, ask who approves before the first post.
- **Access:** the person running the session has their own access to the channel. Viska uses only that person's logged-in session and never types a password or a code.

## The yes

Viska shows, per channel:

1. the channel and the account
2. the exact text, tags and place
3. the files in order (a screenshot of the composer is enough)
4. the date and time
5. what is uncertain

The yes covers exactly what was shown. If anything changes afterwards (the text, a picture, the time, a channel), a new yes is needed. *Approve* on a production approves the content; publishing needs its own yes with time and channels. The last click (*Schedule*, *Publish*) is the person's, or Viska's when the person has said "schedule" or "publish" about that very post.

## The flow

1. **The browser:** start [chrome-devtools](../../tools/chrome-devtools/tool.md) visibly. If its profile is not logged in to the channel, say so in one line ("Log in to Business Suite in the window") and wait.
2. **The dry run:** for each channel, fill in everything in the composer, with [meta-business-suite](../../tools/meta-business-suite/tool.md) for Facebook and Instagram and [linkedin-browser](../../tools/linkedin-browser/tool.md) for LinkedIn, and stop before the last button. Take a screenshot per channel and show it with the points of the yes.
3. **Yes and click:** after the yes, the person makes the last click, or Viska on an explicit word. Take a screenshot of the confirmation.
4. **Write it down:** per channel, right after the last click, write the post record `marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md` and its `<stem>.csv` in the project the post belongs to (the day it went out; `-2`, `-3` on the slug when the stem is taken; a planned post's files are renamed to that day in the same commit, and the content's `Post:` link rewritten), naming its `channel:` (`<platform>-<account>` in lowercase, the channel's document in `marketing/channels/`) and `action:` (the action's document in `marketing/actions/`, without `.md`) and `action_id:` (its sub-ID in the campaign, `001-01`, frozen from now on) when it was made from one, with `posted_by: viska-social-publish`, as [where things lie](../../../../../../ravens/where-things-lie.md#the-record-at-publish-time) sets out (address, platform, account, campaign, the yes's who and when, the text as published); Munin watches it from there. The production is marked published when every channel is done, and links to the record instead of copying it. The yes (who, when, what) goes in the project's log.
5. **Afterwards:** what can only be done by hand becomes one task each, with a time: a first comment on LinkedIn, collaborators on Instagram (done in the app).

## When something wrong went out

Remove or correct the post at once, tell the approver, and write what happened and what changes in the review in the client's incident log, if its governance has one.

## The first time on a channel or format

Flows that have not been tried on the client's accounts (a carousel, a reel, a page rather than a person; each tool lists what is tried) get an extra careful dry run with a screenshot per step, and what differed is written into the tool the same day.
