---
name: media-catalog
source: heim
owner: viska
description: "Judges the material and makes it searchable: rates every photo technically and artistically, proposes the obvious misses for rejection with a reason, puts the acceptable photos in the recording's Resolve document developed and rated 1 to 5, transcribes and describes every clip with its scenes and times, and puts the usable clips in Resolve the same way. The person approves with a green flag. Runs right after media-ingest, and when someone says \"katalogisera\", \"what is in the material?\", or looks for a certain photo or quote."
used_by: [viska]
version: 0.1.1
copied_from: northwind-kommunikation agents/northwind/skills/media-catalog and data/bildregler.md (2026-11-20)
tools: [heim/photo-develop, heim/media-worker, heim/transcribe, heim/exiftool, heim/ffmpeg, heim/resolve]
workers: [heim/clip-describer, heim/photo-rater]
guardrails: [heim/media-files-stand-still, heim/brief-before-material, heim/no-invented-claims]
---

# Cataloguing media

Material is worth something only if it can be found. Viska writes what she knows about each project and recording as plain text beside the media, in the form [storage](../media-ingest/references/storage.md#knowledge-about-the-material) describes: `<project>.md` and `log.md` in the project, `<date>-<place>.md` and `contents.csv` in each recording, and the transcript beside each clip.

**Done means:** every file in the recording has a row in `contents.csv` with a searchable description; every clip has a folder beside it with transcript and description; the recording's Resolve document `<date>-<place>.drp` holds the acceptable photos and usable clips, developed and rated; the notes and `log.md` are updated; and the person has the best photos and clips in a few lines and knows the approval waits.

**The approval:** Viska gives stars; the person sets a **green flag** in Resolve (or approves in the [Viska Studio](../../apps/viska-studio/app.md)) on what goes on. Only flagged material goes to the media bank ([media-export](../media-export/SKILL.md)) and into the clips' own documents ([video-edit](../video-edit/SKILL.md)). Once the person trusts Viska's proposals, she may start on the favourites herself; until then she waits for the flags.

## As good as it can be before the person sees anything

**The person never sees a rawer version than Viska can make.** The previews and the clips' review versions are the first impression and what the person judges, so colour and light are set before the studio is opened. The photos go through the chain in [photo-development](references/photo-development.md): the cull, the previews, Viska's look at every photo, and the masks (later). It is walk-away time; what the person comes back to is ready to review. Look at the result before reporting, and correct what looks wrong first.

## The order: photos first

**Photos are catalogued first, and video is processed meanwhile.** Photos are less material and quick to judge, and the person can start working on them while the clips are transcribed. Start transcripts and proxies in the background ([media-worker](../../tools/media-worker/tool.md) `batch`) the moment the material is copied, then go straight to the photos, and report them when done without waiting for the video.

## The photos

- **Look at our own preview from RAW** (`<photo>/<photo>.jpg`), not the camera's JPEG or its embedded preview: those carry the camera's picture style and white balance, and a locked white balance indoors makes a good photo orange. A RAW and a JPEG of the same photo (the same base name) are described once, with the same text on both rows.
- **The mood per recording:** Viska sets it herself from the material and says it in the report; the person corrects it with a word. It goes into `<project>.md`. Neutral is never a goal in itself. Ask only when the material says nothing about the feeling.
- **Technique is judged on what developing cannot fix:** sharpness and motion blur, noise at the exposure the photo needs, blown highlights. White balance and exposure within about 2.5 stops are fixed in RAW and do not lower the score; write them as advice to the photographer. Between duplicates, choose on sharpness, expression and moment, never on brightness or colour. **Check the eyes** on every clearly visible face: if someone blinks, say so in the comment and point to the photo in the series where the eyes are open.
- **The description** is one sentence in the project's language about what people search for: what happens, who, where, the mood. "A long table in dim light, the guests raise their glasses, a starter in the foreground." Not technical data; that is in the file.
- **Keywords:** those the project uses (speaker, group photo, setting, food, detail, mood …), so they can be filtered.
- **Technical and artistic scores,** each 1 to 5 with a short comment. Technique: sharpness on the subject, motion blur, exposure, noise, white balance, with advice for next time, since the photographer learns from it. Artistic: composition, light, the moment, the expression, whether the photo tells something and carries the project's feeling.
- **Rating** 1 to 5 for how useful the photo is for the job, weighed against the project's goals and deliveries. 5 is kept for the best few percent. The rating is a proposal; the person's flag and rating in Resolve count.
- **A favourite is not a rating:** a photo with a lower rating can be charming and still a favourite. Favourite and rejected are kept apart in `contents.csv` (`favorite`, `proposal`). Resolve's script interface reaches only the stars, so favourites are set by hand in Resolve or in the studio.
- **Rejected with a reason.** No photo is deleted or moved. An obvious miss (blurred, a mistake, a duplicate of a better one, closed eyes) gets `proposal: reject` and a `reason` in `contents.csv` and is **not** put in Resolve. The rows with `reject` are the list of rejected photos and why; a rejection is undone by changing the row.
- **Into Resolve:** the acceptable photos go into the recording's Resolve document **as RAW** when the camera saved RAW (JPEG only from cameras and phones without), with the rating as stars. They stay RAW until used; only then are they exported to a format that works on a timeline (the Resolve tool).
- **People:** names only for those `<project>.md` knows. Others are described.
- **Many photos can be read in parallel,** each reader with `<project>.md` so the descriptions agree; each writes its rows to its own file, and one writer merges them into `contents.csv`.
- **The reader is the [Photo Rater](../../workers/photo-rater/worker.md):** it rates every photo from its preview and proposes the misses, reviewing the cull, into its own rows file; Viska merges the rows, writes the kept ones into `cull.csv`, and puts the acceptable photos into Resolve.

## The clips

- **Every clip is transcribed and described:** it is the only way to tell which parts and clips can be used for something. The transcript is made in the background with [transcribe](../../tools/transcribe/tool.md) and lies in the clip's folder: `<clip>/<clip>.srt` and `.words.json`.
- **The description** `<clip>/<clip>.md`: what the clip shows, **the scenes with times** (what happens from when to when, who, where, the camera's movement), the quotes, the light (does it shift within the clip?), the technical and artistic score, and proposals: what each part can be used for (the project's deliveries, the media bank, a reel) with in and out points. Quotes are written as said; names and numbers are read against the picture ([no-invented-claims](../../guardrails/no-invented-claims.md)).
- **The row in `contents.csv`:** the clip in one sentence and the main quotes in the keywords, so it can be searched.
- **The [Clip Describer](../../workers/clip-describer/worker.md) writes both,** per clip on a local copy of the recording: the transcript when missing, contact sheets with times, the description and the rows in a file of their own for Viska to merge.
- **Into Resolve:** the usable clips go into the recording's Resolve document in a bin of their own, balanced and rated like the photos, with the proposed in and out points as markers. The person approves with a green flag.
- The cleaned version of speech and interviews is made only once a clip is chosen ([video-edit](../video-edit/SKILL.md); `worker.py clean`).

## The notes

- **The recording's `<date>-<place>.md`:** place and time from `ingest.csv` and the schedule, what happened in order, the light, the sources, clock drift, the favourites by file name, and what is missing for the job ("no group photo").
- **The project's `<project>.md`:** created the first time from the project in the repo (its index and brief) and filled in: the job, the people, one line per recording, the best photos and quotes.
- **`log.md`:** one line each time: `- 2026-10-22 · viska (<user>) · Catalogue: 2026-10-21-dinner, 380 files, 41 clips transcribed`. The handover is written in the repo as usual at the end of the session.
