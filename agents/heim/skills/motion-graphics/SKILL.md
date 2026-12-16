---
name: motion-graphics
source: heim
owner: viska
description: "Lays motion graphics and B-roll over filmed material so it looks made, not AI-generated. The graphics are built as HTML and rendered with HyperFrames from one of Heim's templates, with the client's design system as the look and the transcript's word times as the beat. Use when someone wants words, numbers, a sender or an end over a reel, a talk or an interview, or a graphics layer to lay in Resolve (\"lägg text på klippet\", \"grafik på filmen\")."
used_by: [viska]
version: 0.1.1
copied_from: northwind-kommunikation agents/northwind/skills/motion-graphics (2026-11-20); in English, a person's taste from their soul file, the template in Heim's templates
tools: [heim/hyperframes, heim/transcribe, heim/ffmpeg, heim/resolve]
templates: [heim/spoken-word]
workers: [heim/graphics-renderer]
guardrails: [heim/no-invented-claims, heim/ai-marking]
---

# Motion graphics

Graphics on film turn into AI slop for the same reasons every time: everything fades in, everything glides up, three things talk at once, a counter rolls through values nobody said, and the look is the tool's instead of the client's. This skill is the craft that holds against it. It is baked into **templates**, not presets: a template is a kind of film with the rules already built in, and it takes its look from the client's design system. When the person corrects something, the template or the client's `film.css` is corrected, so the correction holds for every film after.

**Done means:** a rendered film (or a graphics layer with alpha for Resolve), a contact sheet Viska has looked at frame by frame, the film's `film.json` saved beside the clip, and a line in the project's log on what the graphics say and where it comes from.

## The craft

1. **The graphic lands on the word.** Every box and every word is in place two frames before the word is heard, with the times from [transcribe](../../tools/transcribe/tool.md) `--words` on the finished plate. Whisper can miss by a tenth of a second; listen to the words that carry the graphics.
2. **Draw, do not fade.** Lines are drawn, boxes are wiped on and off as with a pen, words snap on hard and move briefly in place. Opacity is used as on and off, never as a slow fade.
3. **Hand over instead of dissolving.** The graphic leaves with the cut or just before it, or follows across the cut on purpose. The end comes through something already on screen: the line becomes the edge of the client's ground, rising over the last shot.
4. **The rhythm is the speech's.** A line being drawn takes as long as the word under it. What is to be read stands at least half a second plus 0.3 seconds per word; the film's last row at least two seconds. Nothing freezes at the end: the photo lives to the last frame.
5. **Restraint.** One or two words from what is said, not a caption of everything. The picture that proves something (the cut, the plate, the face) stands without graphics.
6. **One idea per picture.** One graphic at a time. Never headline, kicker and caption together.
7. **No invented numbers.** A number shows only if it is said in the speech or stands in `film.json` under `proven` with a source; the build stops otherwise ([no-invented-claims](../../guardrails/no-invented-claims.md)). No counter rolling through values nobody said.
8. **The client's look, none of our own.** Colours, typefaces, corners and shadows come from the client's `brand/design-system/`; the project's design first. A person's own preferences come from their soul file, on top. Loose text straight on footage vanishes against light surfaces; put it on the client's card.

## B-roll under the speech

The voice carries, the picture shows what is said. While someone talks about a technique the picture cuts to the hands doing it, and the voice runs on underneath (J- and L-cuts). B-roll is chosen from the catalog (`contents.csv`, tags and ratings, [media-catalog](../media-catalog/SKILL.md)), not at random, and the plate is cut finished in Resolve or with [ffmpeg](../../tools/ffmpeg/tool.md) before the graphics are made. The graphics never change the cut.

## Corner labels and counters: the clash

Two schools disagree. One forbids anything on screen that looks like a web page: names in the corner, letter-spaced labels, counters like "02 / 05", timecodes. The other wants them, as orientation for those watching without sound or context. Both are right for their kind of film, so **each template decides** and writes its reason in its `template.md`. No rule here overrides the template's decision.

- [spoken-word](../../templates/spoken-word/template.md): no corner labels and no counters during the film. A 15 second reel has no chapters to count, and the first seconds belong to what is said. The orientation (where, when, who) stands once, at the end beside the photo, where it can be read.
- A later template for a longer explainer with chapters may choose the opposite: a chapter row at the edge, counting something real.

## The steps

1. **The plate** cut finished, with sound. Transcribe it with word times.
2. **`film.json`** beside the clip: the template, the client's design system, the plate, the word times, the cuts, which words are lifted, and the end. If the client has no `film.css`, translate the design system into picture first (the roles are in the template) and put it in the client's `brand/design-system/`.
3. **Build, check and look** with [hyperframes](../../tools/hyperframes/tool.md): the dry run, the check, stills at each graphic's start and end, and the contact sheet. Describe each picture in a sentence before judging it.
4. **Render** an MP4 for delivery, or the graphics layer with alpha when the person cuts on in [Resolve](../../tools/resolve/tool.md).
5. **Corrections** are written into the template or the client's `film.css`, with the date, and the film is built again.

Steps 3 and 4 are the [Graphics Renderer](../../workers/graphics-renderer/worker.md)'s once `film.json` is written: it builds, checks, looks at every snapshot, renders and describes the sheet, and never changes `film.json`; the corrections stay Viska's.

## Templates

| Template | What |
|---|---|
| [spoken-word](../../templates/spoken-word/template.md) | Words from the speech on the client's card over a reel, a line drawn at the speech's pace, and an end with a real photo beside the sender |

The visual templates still to come (event-reel, portrait-interview, quote-carousel, message-carousel, press-plate, news-plate) are *later*, each in a story of its own.

## Sources

The rules are written in our own words. [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0) is the renderer. [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) (Apache 2.0) gave the land-and-leave grammar and the curves. [video-editor-skills](https://github.com/appariciojunior/video-editor-skills) (CC BY-NC 4.0) was read as inspiration only; nothing is copied from it. [davinci-resolve-claude-skills](https://github.com/ChaiWithJai/davinci-resolve-claude-skills) (MIT) was read for the Resolve part. The trial behind the template's decisions is in [spoken-word](../../templates/spoken-word/template.md#why).
