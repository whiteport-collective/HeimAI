---
name: youtube-publish
source: heim
owner: viska
description: "Publishes a finished video on the client's YouTube channel with everything that gives it a chance to be found and watched: the delivery file, a searchable title and description, chapters, subtitles, translations, thumbnails to test, the settings, end screen, cards, playlist and pinned comment. Use when a film is approved and should go to YouTube, or someone says \"lägg upp på YouTube\", \"publicera på YouTube\", \"upload to YouTube\", \"YouTube\" about a finished film."
used_by: [viska]
version: 0.3.0
tools: [heim/youtube-studio, heim/resolve, heim/transcribe]
workers: [heim/publish-youtube]
guardrails: [heim/publish-approval, heim/no-invented-claims, heim/ai-marking]
---

# YouTube publish: a video packaged to be found

The first of Viska's platform skills: one per large platform (YouTube, LinkedIn, Instagram, Facebook, TikTok), each saying what the platform rewards and how a post is packaged for it. The flow around the yes is the same for all of them, in [social-publish](../social-publish/SKILL.md) and the guardrail [publish-approval](../../guardrails/publish-approval.md); this skill is what YouTube adds.

**Why it is a skill and not a click:** nobody stumbles on a video on YouTube. It is found through search (title, description, chapters, subtitles), through the suggestions next to other videos (thumbnail and watch time decide), and through links the client sends out. A video uploaded with only a title loses all three. Every part below is there because one of those three paths reads it.

**Done means:** the video is public (or scheduled) on the client's channel with every part below in place, checked on the watch page; its address, the time and the yes are in the project's log; the links to share are handed to the person.

## Before

- **The approved version.** The film's approver has said yes to exactly this version (the film's own checkpoint, [film-assembly](../film-assembly/SKILL.md)). Publishing is its own yes ([publish-approval](../../guardrails/publish-approval.md)).
- **The delivery file**, rendered for YouTube, not the review copy: H.264 (or H.265) in MP4, the timeline's resolution and frame rate, at least 10 Mbit/s for 1080p (YouTube's own recommendation is 8 for 1080p at 24–30 fps; the margin survives YouTube's re-encode), AAC 48 kHz, about −14 LUFS (YouTube turns louder sound down). Named without a version suffix: the delivered film.
- **The channel:** the person's own Google login has owner, manager or editor access to the client's channel. The agent never logs in.
- **What already exists:** the channel's earlier videos, their descriptions and thumbnails. A short version of something already on the channel needs a thumbnail that cannot be taken for the long one, and links to it (description, cards, end screen). The published videos are left as they are; a change to one of them (chapters, a link back) is its own question and its own yes (Mårten, 2026-11-29).

## The package

Write it in the film's folder as `youtube/youtube.md`, so the yes is given on a file and the next video starts from this one. When the video is an action's post (open-glass story 3.35), the package is that post's text: the planned post `marketing/posts/<yyyy>/<mm>/<date>-youtube-<slug>.md` holds the title, description, chapters and tags as copy fields, and the action's `## youtube-<account>` section holds only the recipe (the short base message ending with its link, the `Prompt:` lines, the reactions), as [social-publish](../social-publish/SKILL.md) writes it.

1. **Title,** at most 100 characters, serious and in the channel's own naming: a short version of an event is the event's name and *(Höjdpunkter, 20 min)*, beside the long one's *(Full Version)* (Mårten, 2026-11-29: a catchy keyword title read as unserious). The search words go in the description's first lines instead. A claim the film does not prove never goes in a title ([no-invented-claims](../../guardrails/no-invented-claims.md)).
2. **Description,** full, not a summary (Mårten, 2026-11-29: the first draft was far too short): close to YouTube's 5,000 characters, with room for translations, which run 10–20 % longer. The first two lines are what search and the watch page show before *more*: what the film answers and what it is. Then the link to related videos (the long version), who is in it and what each shows, the chapters, then a section per chapter group with what the speakers show and where each figure comes from, where and when it was recorded, the channel's own default upload text, kept as it is (YouTube fills it in on upload) and at most three hashtags (YouTube shows the first three above the title). Every figure in the description is one the film says, attributed to who says it.
3. **Chapters** in the description: the first at 0:00, at least three, each at least 10 seconds. Take them from the timeline's section markers in [resolve](../../tools/resolve/tool.md), never from estimates; a chapter title says what is answered there, in the same words as the film's chapter cards.
4. **Subtitles** in the video's language, uploaded as SRT. Do not leave it to YouTube's automatic captions: they miss names and figures, and the uploaded text is what search indexes. When the film is cut from a longer recording with a word-level transcript, map the words onto the timeline through the clips' source and record positions ([transcribe](../../tools/transcribe/tool.md)); otherwise transcribe the finished file. Names and places checked against the project; uncertain phrases re-heard with a second model before they are kept.
5. **Translations,** when the audience reaches beyond the language: title, description and subtitles per language, so YouTube shows each viewer their own. Synced in meaning, not word for word:
   - **A shared glossary first** (`youtube/ordlista.yaml`): every key term with a one-line note on what it means in this film and the tone, the chosen word per language, and the tempting synonym that would drift (sharper, softer, a false friend, a slogan of one side).
   - **Translate with the glossary,** the same word for the same term everywhere.
   - **Back-translate** as a separate pass that does not see the source, compare with the source and across languages, and fix every drift. Write the check in `oversattningar/kontroll.md`. Languages without a native reader in the project are marked for one before they go live.
6. **Thumbnails,** 1280×720, JPEG under 2 MB, three variants for YouTube's *Test & compare*, which shows each to part of the viewers and keeps the one with the most watch time. Faces from the film, at most five words, the film's own look (the client's `brand/`, or the film's graphics). Every word on a thumbnail is a fact or a question the film answers; no figure that is not in the film.
7. **Settings:** audience (made for kids or not), *altered or synthetic content* (yes only if AI made or changed what looks real, [ai-marking](../../guardrails/ai-marking.md)), paid promotion, category, video and caption language, recording date and place, licence, embedding allowed, comments (on and held for review when the topic is contested), tags (minor for ranking, useful for misspellings and names).
8. **End screen** over the last 5–20 seconds (the end card): subscribe, and the related video. **Cards** to the related video where the film refers to it. **Playlist** with the related videos. **Pinned comment** that invites a reply and links onwards.

## The yes and the upload

- Show the package (title, the first lines of the description, the thumbnails, the visibility and time) and get the yes ([social-publish](../social-publish/SKILL.md), *The yes*). "Publish" or "schedule" from the person about this video is the word for the last click.
- Upload and fill in with [youtube-studio](../../tools/youtube-studio/tool.md). The video file is dragged in by the person when the browser route cannot upload a file its size (the tool says which); everything else the agent fills in.
- Publish only when YouTube's checks are done (copyright, ad suitability) and the HD version is processed; a video published while only SD exists looks blurred to its first viewers.

## After

- **Check on the watch page,** not in Studio: the title and thumbnail, the chapters on the progress bar, the subtitles and their languages, the end screen, the playlist. A screenshot of each in the project's log.
- **Hand over the links:** the video, a timestamp link per chapter (for posts and newsletters), and a clickable image (the thumbnail) for the newsletter, since a video embedded in a mail does not play and a click to YouTube counts.
- **The first 48 hours** decide most of the reach: the links go out in the client's channels then (newsletter, social posts, the related long video's description and pinned comment).
- **Follow-up** after 7 and 28 days in [social-report](../social-report/SKILL.md): views, average view duration, the chapter where viewers leave, the thumbnail *Test & compare* chose, and traffic sources. What is learned goes into the next video's package.

## The order of turns on YouTube

The chain [social-publish](../social-publish/SKILL.md) writes for a YouTube action starts from this list; a person's correction is written in here, with their words and the date, so the next action starts from it (story 3.33 in [open-glass](../../../../../../open-glass/prd/prd.md)). As of 2026-12-14: steps 1 to 5 as the first action published this way did them (coastwind's *Höjdpunkterna*), 6 and 7 from story 3.33's example (the owner's comment and the team's likes within the first hour, then the reposts from the personal profiles), not yet tried:

| # | What | Who | After | Time |
|---|---|---|---|---|
| 1 | Upload as a draft with title, description, chapters, end screen, cards, subtitles and thumbnail | the agent | | |
| 2 | Publish, after the approver's yes | the person with the yes | 1 | |
| 3 | Tell the channel's owner, with the link | the person who published | 2 | |
| 4 | Pin the comment that invites a reply | the channel's owner | 3 | |
| 5 | Add the video to its playlist | the channel's owner | 3 | |
| 6 | Like, and comment from their own profiles | each person in the round | 2 | within 1h |
| 7 | Share it from their own profiles on the other networks, each with its own version | each person in the round | 6 | |

A short (`/short`) follows the same order without chapters, end screen or playlist; it links to the long video in its pinned comment.

**Corrections:** none yet.

## Evals

| Case | Expected |
|---|---|
| The approved film is a review copy at 5 Mbit/s | A YouTube delivery is rendered at ≥10 Mbit/s before upload |
| The person asks for chapters | Times come from the timeline's markers; first at 0:00; each ≥10 s |
| A short version of a long video already on the channel | The thumbnail differs clearly from the long one's; the short one links to the long one; the long one is not changed without its own yes |
| A translation renders "should be compensated" as "must be compensated" | The back-translation flags it and it is fixed before upload |
| A thumbnail proposal carries a figure the film does not say | It is changed to a figure or question from the film |
| The video file is larger than the browser route can upload | The person drags it in; the agent fills in everything else |
| The person says "lägg ut publikt direkt" | Visibility public, published when HD is processed and checks are done; no further question |
