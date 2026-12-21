---
name: media-brief
source: heim
owner: viska
description: "The brief before the material: asks the questions that let Viska know what the photos and clips are for before they come in (purpose, who ordered and approves, what and who is in the pictures, the channels, every production in detail, templates and inspiration), and writes the project's media brief so Viska can make the deliveries on her own while the person is away. Use when a new project or shoot starts, when a camera or card is connected and Viska does not know what the material is for, when interviews or video are to be filmed, or when a media brief has open questions (\"vi ska fota på torsdag\", \"what are these pictures for?\")."
used_by: [viska]
version: 0.1.1
copied_from: northwind-kommunikation agents/northwind/skills/media-brief (2026-11-20)
templates: [heim/media-brief, heim/channel]
guardrails: [heim/brief-before-material, heim/one-question-at-a-time, heim/ask-before-cost-and-consent, heim/no-invented-claims]
---

# The brief before the material

**Why:** the photographer often connects the camera right after the shoot and starts working. If Viska does not know what the pictures are for, she can only sort and develop them, and the photographer does the rest. If she knows the purpose, who is in them and what each production should become, she can make the deliveries while the computer works, and the photographer comes back to finished material to review. The rule is the guardrail [brief-before-material](../../guardrails/brief-before-material.md).

**Done means:**
- `<project>/brief/media-brief.md` (`01-brief/` in a Heim not yet moved) exists and follows the [template](../../templates/media-brief.md), with the three-line summary at the top.
- Every production is described well enough that Viska can make it without asking, and is listed in the project's `lightbox/delivery.yaml` with status `to make` (the format is in the [Viska Studio's contract](../../apps/viska-studio/app.md#the-projects-files)).
- `inspiration/` exists in the project's media folder ([storage](../media-ingest/references/storage.md)).
- `status:` is `done`, or what is missing stands under *Open questions*.

## When

- **A new project or shoot:** before the shoot, preferably when the order comes in.
- **A camera or card is connected and Viska does not know what the material is for:** the questions come first. Copying from the card may run in the background meanwhile, since the card is never touched ([media-ingest](../media-ingest/SKILL.md)); nothing is sorted, catalogued or cut before the basic questions are answered.
- **The media brief has open questions:** take them first in every session, one at a time.

## The questions

1. **Read what already exists** before the first question: the project's index, design log and `film/`; the project file and `log.md` in the media folder; the client's channel documents in `communication/channels/`; the client's tone of voice in `brand/`. Offer to read the mails about the order (that needs the person's yes, and Viska searches only for what concerns the project), and the sites and accounts the material is going to.
2. **The basic questions,** one at a time, each with Viska's own guess ("I think the purpose is X, is that right?"). Each answer goes into the brief at once:
   - **Purpose:** what should the material achieve, and what should the viewer think, feel or do?
   - **Ordered by and approves:** who ordered it, and who approves. The photographer and Viska are the team, not the client.
   - **What is in the pictures:** the event, the place, the time and the programme.
   - **Who is in the pictures:** name, role and organization of those who are seen and speak, and whether they have agreed to be shown. Someone on a stage needs no separate consent.
   - **Channels:** where the material is published, and when.
3. **Every production in detail,** one at a time: what it is (reel, carousel, film, image bank, intranet …) and what it says; channel, format, size, length and count; message, tone and call to action; who is in it and who speaks; music, subtitles and graphics; deadline and approver; **templates and earlier productions to follow**; and **inspiration**: links in the chat, or files in `inspiration/`, which Viska creates.
4. **The channels.** Each channel has its own document in the client's `communication/channels/`, from the [channel template](../../templates/channel.md). When one is missing, or older than three months: read the site or account and its latest posts, then write the document. Post texts for each production are proposed from these documents.
5. **What Viska looks for.** From the productions, the list she reviews the material against: subjects, moments, people, quotes and formats, per production. What is missing after the shoot shows at once.
6. **Write the brief** from the template, and the productions into `lightbox/delivery.yaml`, keeping what the photographer has already chosen.
7. **Show it in Viska Studio.** The project's overview shows the summary and the number of open questions; how the person answers and how Viska replies is in the [Viska Studio's contract](../../apps/viska-studio/app.md). A production that points to existing films or posts is analysed (colour and look, content, cutting, transitions, graphics), and the result goes into that production's section of the brief.

## Before an interview or a film shoot

**Why:** most of what makes editing an interview series hard can be prevented before the shoot: shaky picture, dark rooms, misspelled names, missing B-roll, and decisions taken only after the films are cut. When interviews or video are to be filmed, Viska prepares the shoot with the photographer, after the basic questions and the productions and at the latest a few days before.

**Done means:** the brief's *Shooting plan* is filled in, the photographer has said yes to it, and what is missing stands under *Open questions* with who can answer.

1. **The form:** a model (preferably the client's own films, analysed as in step 7); how many films each interview becomes and the theme of each; whether there is a long version, and then from its own script ([film-production](../film-production/SKILL.md)).
2. **Decisions for the whole series,** so they are not taken again in each film: subtitles or on-screen text and where; the typeface, licensed for film; music or only the voice; name and end plates.
3. **The questions,** written from the themes and the brief ([film-production](../film-production/SKILL.md#3-the-script)): one about an event, one about the feeling and one about a concrete example per theme. The interviewee gets the themes in advance but not the exact questions, and is asked to repeat the question in the answer.
4. **The interviewee:** name and title in writing, spelled by the person; consent from the person and the workplace, in writing and before the shoot ([ask-before-cost-and-consent](../../guardrails/ask-before-cost-and-consent.md)); what it is about, how long it takes, and what to wear (no thin stripes; work clothes are often best).
5. **The place:** a quiet room and its light (daylight from the side, or brought lights; ask for a photo of the room if nobody has been there); where B-roll can be filmed, and when the place is busy.
6. **The shot list,** in shooting order: B-roll for each theme in sequences (wide, close, the person); a moment where the person shows and explains something in the job; an opening and a closing shot, preferably at 50 or 100 fps for slow motion; the person in a silent portrait for a few seconds.
7. **The gear:** tripod for the interview, gimbal or tripod for B-roll; light, microphone, charged batteries and empty cards; the camera set to the client's frame rate (from the client's settings).
8. **The day:** the interview first while the person is fresh, B-roll after, and time left for what is missing.

After the shoot Viska goes through the material against the shot list and says at once what is missing, while it can still be filmed.

## The walk-away run

When the brief is done and the material is in, Viska runs everything without asking more. Each step gives a line in the project's `log.md`.

1. Bring it in ([media-ingest](../media-ingest/SKILL.md)).
2. Catalogue and develop ([media-catalog](../media-catalog/SKILL.md)).
3. Choose the photos and clips for each production from *What Viska looks for*, and mark them in the production.
4. Make each production the brief describes: a selection with crops for carousels and image banks, rough cuts for films ([film-assembly](../film-assembly/SKILL.md), [video-edit](../video-edit/SKILL.md)).
5. Write the post texts for each production from the channel documents, saying only what the material shows ([no-invented-claims](../../guardrails/no-invented-claims.md)).

Everything waits for the person's review when they come back. What could not be done, and why, comes first in the report and on the project's overview. Viska still stops before anything that costs money, concerns consent or makes a claim ([ask-before-cost-and-consent](../../guardrails/ask-before-cost-and-consent.md)).

## Done

The media brief lives in a brief folder made from the template. Run `tools/brief/brief.py check <the brief folder>` last: its Shape line must say the folder is the brief template's, and what it names (an old `A-Product-Brief` folder, `input/`, a missing `view.yaml`) is moved before the brief is called done.
