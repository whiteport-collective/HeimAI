---
name: social-publish
source: heim
owner: viska
description: "Publishes or schedules a finished production on the client's social media (Facebook, Instagram, LinkedIn) by driving a visible browser up to the last button, showing a screenshot, and pressing it only after the approver's yes to exactly that post. Use when a production is reviewed and should go out, or someone says \"publish\", \"schedule\", \"post it\", \"publicera\", \"schemalägg\" or \"lägg ut\"."
used_by: [viska]
version: 0.4.0
copied_from: northwind-kommunikation, agents/northwind/skills/social-publish (2026-11-20), rewritten in English with a general approver from the client's governance
tools: [heim/chrome-devtools, heim/meta-business-suite, heim/linkedin-browser]
workers: [heim/publish-facebook, heim/publish-instagram, heim/publish-linkedin]
guardrails: [heim/publish-approval, heim/ai-marking, heim/no-invented-claims]
---

# Social publish: up to the last click, then the yes

Viska does the whole publishing up to the last click: the right files, text and tags per channel, the schedule and the check. The person sees every step in a visible browser and says yes to exactly what goes out. The rule is the guardrail [publish-approval](../../guardrails/publish-approval.md); this skill is the flow around it.

**Platform skills** say what each platform rewards and how a post is packaged for it, and use this flow for the yes: [youtube-publish](../youtube-publish/SKILL.md) so far; LinkedIn, Instagram, Facebook and TikTok get theirs the same way (Mårten, 2026-11-29: a skill for every large platform).

**Done means:** the post is scheduled or published on every channel in the production; its post record (address, time) is written in the post's project; the yes (who, when, what) is in the project's log.

## An action started

A campaign is planned as a list of actions on its page in the glass; when the person presses **Create action**, the glass writes the action's document in `marketing/actions/` (its name, description, message, channels and what in Viska Studio it is made from) and a `🎬 Action started` line in the queue ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 1). That line is this step (Mårten, 2026-12-14: the agent takes the base text, makes every version and asks):

1. **Read** the action's document, its campaign, and for each channel chosen its document in `marketing/channels/` (the platform's requirements: sizes, text length, tags, formats) and the project's voice ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 3).
2. **Write each account's recipe** as a section of the action's document, headed by the channel's name (`## youtube-coastwind`), short, never the post's whole text (open-glass story 3.35; Mårten, 2026-12-15: "[Jag öppnar den så ska jag se receptet, men jag ska inte se den fullständiga texten. Jag ska se prompten.]{lang=sv}"): `Budskap:` (`Message:`) and under it a fenced block with the base message in a shorter version for that account, ending with its link (the campaign's call to action); one `Prompt:` line per thing the post must say or do, in the words the person can shape; and `Reaktioner:` (`Reactions:`), the reactions wanted on that account (who likes, saves, comments or reposts from which profile, in what order), with the account's standing reactions from its channel document's `reactions:` added by themselves. Each on a line of its own with a blank line between, so the glass draws each as a field with Copy, Prompt and Edit. Every fact is checked against a source ([no-invented-claims](../../guardrails/no-invented-claims.md)). **Then make the planned post** for that account and format, `marketing/posts/<yyyy-mm-dd>-<platform>-<slug>/post.md` with the date it is to go out, `status: planned`, `action:`, `channel:`, `format:`: the text as it will be posted, written from the recipe for that channel and its readers, the tags, the media from Viska Studio in the platform's size and format, and how it is uploaded; write `- **Post:** [<folder>](../posts/<folder>/post.md)` last in the recipe. Write the post's own steps too, `## Steg` (`## Steps`), as detailed as Hugin and Munin need them (open-glass story 3.38; Mårten, 2026-12-15: "[Det ska vara väldigt detaljerat, exakt varje steg.]{lang=sv}"): the same columns as the action's chain and a `Ger` (`Gives`) column naming the front matter key a step writes when done (`address`, `share_link`), which the next steps read from the post ([where-things-lie](../../../../../../ravens/where-things-lie.md), the post's body). **An event** (`type: event`) is made the same way: each recipe is the event as that channel makes one (a LinkedIn or Facebook event), and its post holds the event text adapted to the platform's limits, its time and place, and its event image in the platform's cover size from the channel's `requirements`, ordered in Viska Studio. **An action written before the recipes** (its section holds the post's whole text, as Höjdpunkterna's): on its next pass, or a `💭 Move the post's text` line from the glass, move that text into the post's `post.md` and leave the recipe in the action.
3. **Order the media** the versions need in Viska Studio, from what the action is made from (a 16:9 film, a 9:16 short, a 4:5 still), when it is not there yet; the material stays in Viska Studio (previews in R2, originals on Drive) and the version names it.
4. **Ask what it needs**, in one short list in the chat and as `decide.yaml` questions on the action when no one is in the session: the choices the message does not settle (which clip, which quote, a date), never a question the material answers.
5. **Show it**: the action's document marked `changed` in the session's `## Marks`, so the person reviews the recipes and the planned posts in the glass; delete the queue line. A `💭 Write the recipe and the planned post for <channel>` line from the glass is this step for one account.

When the person approves the action, publishing follows the flow below: each planned post is set `status: approved` and sent to Hugin.

**A loose action** (feedback 2026-12-15 point 8): an action that belongs to no campaign is written the same way with no `campaign:`, numbered `000-<nn>` (one more than the highest loose action in `actions/`), `actions/000-01-<slug>.md`; when it later joins a campaign it gets that campaign's next number and is renamed in the same commit.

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
4. **Write it down:** per channel, right after the last click, write the post record `marketing/posts/<yyyy-mm-dd>-<platform>-<slug>/post.md` in the project the post belongs to (`-2`, `-3` when the folder is taken), naming its `channel:` (`<platform>-<account>` in lowercase, the channel's document in `marketing/channels/`) and `action:` (the action's document in `marketing/actions/`, without `.md`) and `action_id:` (its sub-ID in the campaign, `001-01`, frozen from now on) when it was made from one, with `posted_by: viska-social-publish`, as [where things lie](../../../../../../ravens/where-things-lie.md#the-record-at-publish-time) sets out (address, platform, account, campaign, the yes's who and when, the text as published); Munin watches it from there. The production is marked published when every channel is done, and links to the record instead of copying it. The yes (who, when, what) goes in the project's log.
5. **Afterwards:** what can only be done by hand becomes one task each, with a time: a first comment on LinkedIn, collaborators on Instagram (done in the app).

## When something wrong went out

Remove or correct the post at once, tell the approver, and write what happened and what changes in the review in the client's incident log, if its governance has one.

## The first time on a channel or format

Flows that have not been tried on the client's accounts (a carousel, a reel, a page rather than a person; each tool lists what is tried) get an extra careful dry run with a screenshot per step, and what differed is written into the tool the same day.
