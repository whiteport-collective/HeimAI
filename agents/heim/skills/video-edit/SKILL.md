---
name: video-edit
source: heim
owner: viska
description: "Finishes the approved video clips one at a time: every clip gets its layers in the project's one Resolve project (raw, clean, a landscape timeline per chosen moment with colour in light zones, and an upright 9:16 with the landscape one nested and followed). Talks and interviews get a cleaned version without pauses and filler words. Use when clips are approved (green flag), when someone wants an upright version, a cleaned version of a talk, or highlights (\"gör klart klippen\", \"en stående version\")."
used_by: [viska]
version: 0.1.2
copied_from: northwind-kommunikation agents/northwind/skills/video-edit (2026-11-20); in English, the reel section left for the event-reel template, the cut's craft linked to film-assembly
tools: [heim/resolve, heim/ffmpeg, heim/transcribe, heim/video-reframe, heim/media-worker]
workers: [heim/story-selector, heim/story-cutter, heim/story-reviewer, heim/resolve-editor]
guardrails: [heim/media-files-stand-still, heim/brief-before-material, heim/no-invented-claims]
---

# Video edit

The third step of the media flow, after [media-ingest](../media-ingest/SKILL.md) and [media-catalog](../media-catalog/SKILL.md). The clips the person approved (a green flag in the project's Resolve project) are finished **one at a time**, then go to the media bank with [media-export](../media-export/SKILL.md). How a cut is made well (the order of priorities, transitions, sound) is in [film-assembly](../film-assembly/SKILL.md) and not repeated here; how Resolve is driven is in the [resolve](../../tools/resolve/tool.md) tool.

**Done means:** every approved clip has its layers in the project's Resolve project, the clips going to the media bank have their `.drt` archive in their clip folder, and the person has a line per clip in the chat and in the project's `log.md`.

## The plan decides what is cut

Choosing parts of clips and grading them costs more than photos, so the selection starts from a plan: the project's storyboard and gap list from [film-production](../film-production/SKILL.md) when there is one, otherwise a proposal the person approves first, from the media brief: a highlights reel, a carousel per place, and clips for the media bank (B-roll that can carry a subject of its own later). Only clips with a place in the plan are cut and graded ([brief-before-material](../../guardrails/brief-before-material.md)).

A talk's highlights in the plan are cut from what is said, by the workers of [film-assembly](../film-assembly/SKILL.md)'s radio cut in the same order: the [Story Selector](../../workers/story-selector/worker.md) chooses the passages from the talk's transcript and the plan's `film.yaml`, the [Story Cutter](../../workers/story-cutter/worker.md) makes them the exact cut list, the [Story Reviewer](../../workers/story-reviewer/worker.md) reviews it against the plan, and once the person has approved its reorderings and the review, the [Resolve Editor](../../workers/resolve-editor/worker.md) lays it as `<stem>-highlights-N`, nested from the clip's raw layer so its colour follows.

## One Resolve project per project, the clips in layers

**Every photo and clip in a project lives in the same Resolve project**, named as the project folder, with a bin per recording and clip, so anything can be used anywhere without copying between projects. Nested timelines work only within one project. `import_project.py` builds it.

Each clip is built in layers, as an editor does by hand. Each layer is a timeline of its own with the layer below **nested** in it, so a change further down follows upwards without anything being rendered again:

| Timeline | Layer | What |
|---|---|---|
| `<stem>-1-raw` | raw clip | the whole clip untouched; colour (light zones) and sound are done here, once. Several cameras: a multicam timeline instead of one clip |
| `<stem>-2-clean` | clean clip | layer 1 nested; filler sounds are cut away (from the transcript's word times) and the interesting parts taken out. Colour is not touched |
| `<stem>-01`, `<stem>-01-9x16` | moment | layer 2 nested: the chosen moment in the whole frame, and the upright 1440x2560 with the landscape one followed |
| reel, carousel, media bank | production | the finished moments, never raw clips |

`clip_layers.py` builds the layers from `resolve/clip-selection.json`; set the project's frame rate to the clips' (the client's settings) before the first timeline.

1. **The moment:** in and out from the clip's description in the catalog. Start when it happens, end when it is done.
2. **The colour:** balanced with the light's character. The clip is measured over time; where the light shifts (a fluorescent kitchen, an incandescent hall, a dark doorway) it is split into zones with a correction each and a dissolve between, so the colour glides without a jump. Dark stretches are lifted.
3. **The upright version** is set up first: a 9:16 timeline with the landscape moment, centred. The frame is always filled, **never black** anywhere. Then the tracking: keyframes that keep what matters (the person, the thing they hold) in frame and glide softly between each other; the frame never leaves the picture. Where the subject turns small it zooms in a little. Keyframed tracking goes through FCPXML (`media_bank.py`) or is set by hand in Resolve; a reframe outside Resolve is [video-reframe](../../tools/video-reframe/tool.md).
4. **Check** frames through the whole clip, in both versions, before handing it over: a filled frame, the subject in frame, the colour even across the zones. Describe each frame in a sentence before judging it.
5. **Save** the project, and export the archive `<stem>-01.drt` to the clip folder when the clip goes to the media bank; the file holds the nested layers and the colour, not the media, so the clip can be opened again in another project. Feedback is corrected in the project's Resolve project.

What Resolve can adjust (rotation, a fixed zoom, position, colour) is done in Resolve and never rendered again; only what Resolve cannot do from a script is rendered with [ffmpeg](../../tools/ffmpeg/tool.md).

## The cleaned version

Chosen clips where someone talks, presents or is interviewed get a version without "um", "uh", filler words, false starts and long pauses. It is made **with ffmpeg on the computer only**, without Resolve, by [media-worker](../../tools/media-worker/tool.md) (`worker.py clean`), in the folder beside the clip (the layout is in [storage](../media-ingest/references/storage.md)); the original is never touched.

- `<stem>-cleaned.mp4` and `.srt`, and **the cut map** `<stem>-cleaned.csv`: columns `kind, start_raw, end_raw, start_cleaned, end_cleaned, word, reason`, a row per removed piece (with the `word` and the `reason`) and a row per kept piece (with its times in the cleaned version). It maps the original's timecodes to the cleaned version's, both ways, so the transcript exists for both.
- Cut with margin (a bit of the breath left) so the joins do not sound choppy, cut in measured pauses (`measure.py level` in the resolve tool), check the result with `worker.py check` and that no word is clipped (`measure.py hear`), and say in the report how much was removed (count and seconds).
- **No sentence is assembled** so that it says something the person did not say ([no-invented-claims](../../guardrails/no-invented-claims.md)).

## Reels, later

A reel for social media (the moments of an event in 9:16, music under, the clips' sound off) is cut from the finished clips in the media bank, never from raw material. What makes it good, its pace and order, and its build script come with the **event-reel template**, *later*, in a story of its own. Until then, build it in Resolve by [film-assembly](../film-assembly/SKILL.md)'s rules: a new timeline `reel-9x16-vN` per version, the previous one kept, a line in the log, and the person reviews in Resolve.

## Feedback

The person watches in Resolve or in Viska Studio and talks, preferably with [record-anything](../record-anything/SKILL.md) on screen and sound. Every point is written down at once, and the list is shown as a plan before the next version is made. Every correction that applies to more clips is written into the template or the client's profile.
