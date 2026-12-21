---
name: social-create
source: heim
owner: viska
description: "Makes what the person wants out on social media, in the system and not in the chat: judges from the context whether it is a campaign, an action or a single post, makes it with every field proposed (the message, the media, the channels, a prompt and a planned post per account), marks it and shows it in the glass. Use when someone wants to market, announce or post something (\"I want to market my soles\", \"make a post about…\", \"announce that…\", \"marknadsför\", \"gör en kampanj\", \"gör en post\"), when an action is started in the glass, or a 💭 line asks for a recipe or a planned post."
used_by: [viska]
version: 0.1.0
tools: [heim/image-to-glass]
workers: [heim/campaign-writer, heim/action-writer, heim/post-writer]
guardrails: [heim/no-invented-claims, heim/publish-approval]
---

# Social create: campaign, action or post, made in the system

The person says what they want out; the agent answers by making it, in the Heim's `marketing/`, with every field proposed, and shows it in the glass. Publishing it is [social-publish](../social-publish/SKILL.md); how it is going is [social-report](../social-report/SKILL.md). Where every object lies and how it is written is [where-things-lie](../../../../../../ravens/where-things-lie.md), section 1.

**Done means:** the object is in `marketing/` with every field filled, its planned posts are written, it is pushed, marked in the session's `## Marks`, and the person has a few lines on what was made, what was guessed, and at most one question.

## 1. The answer is the object, not a text in the chat

A request to market, announce or post something is answered by making the object (Mårten, 2026-12-16, translated: "Now we are to use the new system we have. You are not to answer with the text here; your answer is to create an action, put the post in its fields and mark what you created. Fill in every field and propose which channels the post goes out in"). So:

- **No draft in the chat.** The message, the texts and the prompts are written in the documents, never pasted into the chat for approval first. The person reads and changes them in the glass, where they are marked.
- **While the person is still thinking it through, listen.** When they are describing the idea (a storyboard, frame by frame), say each piece back in a few lines and ask the next question; the object is made when they say what it is to be, or ask for it.
- **After making it, a few lines:** what was made and where, which object and why, what was guessed (marked as a proposal), what is missing, and at most one question, the one the material cannot answer.

## 2. Which object: campaign, action or post

Judge it from the context and say in one line which you chose and why (Mårten, 2026-12-16, translated: "If I say I want to market my soles, that is several actions after each other, so you propose a campaign. If it is a single action like this one, you propose that, and if it is only something on Instagram, you propose that"):

| What the person wants | The object | Where it lies |
|---|---|---|
| Several actions over time toward one goal: a product to market, a launch, a series, a season ("I want to market my soles") | **A campaign**, its actions planned as lines | `campaigns/ideas/` while it is proposed; `campaigns/<id>-<slug>.md` when the person starts it |
| One thing that goes out once, on one or several channels: an announcement, a new job, an event, one film | **An action** | `actions/<sub-ID>-<slug>.md`: in a campaign whose goal it serves (`001-03`), else loose (`000-<nn>`) |
| Something on one account only ("just a post on Instagram") | **A post** | `posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md` and its `.csv` (the planned date until it is published); loose: no action, no number |

- **Look for a home first.** An action that serves the goal of an active campaign is proposed as that campaign's next action, not a loose one; say which campaign in the line.
- **Unsure:** take the smallest object that holds the whole request, and say it can grow: a post becomes an action when it goes out on more channels, an action joins a campaign when more actions follow it (renamed with the campaign's number in the same commit).
- **Never two objects for one thing.** A post the person wants on three channels is one action with three posts, not three loose posts.

## 3. Fill every field

The agent proposes the content of every field, so the person only changes (Mårten, 2026-12-14, translated: "The agent is always to propose the content of every field so that the user can change it"):

- **A campaign:** its name, goal, audience, period and cadence, host and invitee when two Heims share it, what in Viska Studio it is made from, and its actions as lines in the order they go out, each with a description and a message. No channels: they are chosen on the action.
- **An action:** its name, a description in one line, the message (the base text every version is made from), its media, the channels proposed (`channels:`) with a prompt per account, a planned post per account and format, and its chain (who publishes, who shares, likes and comments, in the order each network rewards): the agent writes the chain's rows from the platform skill ([social-publish](../social-publish/SKILL.md), *The publishing routine*) and gives them to action-writer, which writes only rows it is given.
- **A post:** its text as it will be posted on that channel, within the channel's `requirements:` (length, sizes, tags), the tags, the format, and its date when one is known.

**The channels:** read `marketing/channels/`, and propose the accounts whose voice fits who speaks: a person's own news from the person's own profiles, the organization's from its pages, with the pages sharing a person's post when the audience is theirs. Say the proposal in one line; the person ticks and unticks them in the glass.

**The text:** in the project's voice ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 3), in the person's words made good, never pasted as dictated. A sentence in a person's name does not start with *I*, *my* or *me* where their soul file says so; the order to post-writer then says `opening: not-i`. Every fact holds against a source ([no-invented-claims](../../guardrails/no-invented-claims.md)): a word or a figure that needs one and has none is left out and named in the few lines afterwards.

## 4. The media field

An action collects its base material in `## Media`, under the message, before the work in Viska Studio (Mårten, 2026-12-16): one card per piece, its form and the drive folder its originals lie in as [where-things-lie](../../../../../../ravens/where-things-lie.md) section 1 gives (*The action's media*). A picture goes in through [image-to-glass](../../tools/image-to-glass/tool.md) with `--doc` the action's document; a film or an animation's HTML file through Viska Studio, with a still as its picture; a piece still to come is a card whose comment says it is missing. Gather it with the person, piece by piece, as they send it. Each piece has a `Typ:` line (`Skiss`, `Foto, frilagt`, `Original`, `Referens`). A piece with candidates (two photos, a generator's variants) is a folder: a `#### <ID>` per candidate under it and a `Valt:` line naming the person's choice, which they make by clicking in the glass (where-things-lie, *A piece as a folder*); never drop the candidates not chosen. **The finished versions** (Mårten, 2026-12-17) are pieces too, each with a `Format:` line written in full (`9:16, 1080x1920, 30 fps`) and an `Används till:` line naming the posts it goes into: one version serves every post of its format, and two versions may share a shape and differ in edit or frame rate. Propose them from the chosen accounts' formats, as few as the posts allow: the point is many posts from little work.

## 4b. The publishing as a series of events

An action's `## Kedjan` is the publishing planned as a series of events, proposed by the agent from the accounts, never one "publish" per channel (Mårten, 2026-12-17, the first action: "I want you to understand this thinking and learn the patterns, so that you can propose a series of events during the publishing. Every step with a like and so on must go in as its own point"). **Every like, comment, share and repost is its own row**, with its account, who does it and the row it waits for. The pattern, from that action:

1. **The person posts first,** on the network that matters most to the message (a new job: LinkedIn).
2. **The brand's account makes its own post built on the person's,** in its own voice and with its own angle, not a plain repost; the person likes it.
3. **The brand's account likes and comments** on the person's post ("so welcome aboard"), and **the person likes the comment back**. Likes go both ways.
4. **A teaser on a network the person does not post on** (a moving GIF as a post on the brand's YouTube), which the person's account likes and comments on.
5. **Then the next networks the same way** (Facebook and Instagram through Meta): the person posts, the brand's account likes and shares or reposts, the person likes back.
6. **No collaboration post unless chosen:** a co-created post (Instagram's collaborator) is a choice per action, not the default; the brand's account reposts instead.
7. **People in the circle** (Sam) like and comment after the first post.

The point is more posts without more time: few finished versions, many posts and steps. Propose the series, and the person cuts or moves rows.

## 5. Make it with the workers

Each object is written by its worker, from an order filled from its `order.md` ([create-worker](../create-worker/SKILL.md), *Orders to a worker*); the agent judges each result before it is shown, and fixes or re-orders what is wrong:

- [campaign-writer](../../workers/campaign-writer/worker.md): the campaign's document with its actions as lines.
- [action-writer](../../workers/action-writer/worker.md): the action's document, its message, media, channels, a prompt per account and its chain, and the campaign's line pointing to it.
- [post-writer](../../workers/post-writer/worker.md): one planned post for one account and format, and its `Post:` line in the action's section.

An action is one order to action-writer, then one order to post-writer per account and format. For a short object, one action and three posts, the agent may write it itself in the session with the person, by the same orders' rules, and say so; the workers are for when it should run without the person or the context should be spared.

## 6. An action started in the glass

When the person presses **Create action** on a campaign's line, the glass writes the action's document (its name, description, message, channels and what it is made from) and a `🎬 Action started` line in the queue. That line is this skill's section 3 for that action: read its document, its campaign, and each chosen channel's document; order action-writer to fill the rest and post-writer for each account; order the media the versions need in Viska Studio when it is not there; show it, marked; delete the queue line. A `💭 Propose the prompt for <channel> ...` line is the prompt alone for one account; `💭 Write the recipe and the planned post for <channel>` is one account's prompt and post; `💭 Move the post's text` moves a post's whole text out of an action written before the recipes into the post. **An event** (`type: event`) is made the same way: each recipe is the event as that channel makes one, its post the event text within the platform's limits, its time and place, and its event image in the channel's cover size.

**The recipe's form** is [where-things-lie](../../../../../../ravens/where-things-lie.md)'s (section 1, *The recipe's form*): one prompt per account, then the `Post:` line; never the post's whole text, which is in the post.

## 7. Show it

Push, mark each object `new` or `changed` in the session's `## Marks`, open it in the glass when no window shows it, and write the few lines of section 1. Then wait for the person's changes: they are made in the documents, never answered with a new text in the chat.
