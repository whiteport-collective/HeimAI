---
name: film-assembly
source: heim
owner: viska
description: "Builds the film in DaVinci Resolve Studio from the approved script: the radio cut, B-roll, music cut to its end, transitions only where they mean something, graphics in the client's look, one grade and one grain, levelled sound. Checks the timeline against the craft rules and leads the versions through rough cut, fine cut and lock. Use when script and material are ready and the film is to be cut (\"klipp filmen\"), or a version is to be redone after feedback."
used_by: [viska]
version: 0.1.2
copied_from: northwind-kommunikation agents/northwind/skills/film-assembly (2026-11-14)
tools: [heim/resolve, heim/transcribe, heim/ffmpeg, heim/hyperframes]
workers: [heim/story-selector, heim/story-cutter, heim/story-reviewer, heim/resolve-editor]
guardrails: [heim/no-invented-claims, heim/ai-marking, heim/ask-before-cost-and-consent, heim/media-files-stand-still]
---

# Building the film in Resolve

The input is the film's approved `film.yaml` and `script.md` ([film-production](../film-production/SKILL.md)), the material in the client's archive and what [film-sourcing](../film-sourcing/SKILL.md) fetched. The craft, with sources, is [editing-craft](../../agents/viska/research/editing-craft.md); here are the rules Viska cuts by. How Resolve is driven is in the Resolve tool.

**Done means:** the film's Resolve document `<film>.drp` with the version's timeline (`<film>-rough-1`, `<film>-fine-2`, `<film>-locked`), the check run and passed, a line in the project's log, and the person has the version with at most three open questions.

## The order of priorities

Every cut follows Walter Murch's order: **emotion** first, then story, rhythm, eye trace, the picture's direction and space. When a cut cannot meet them all, give up from the bottom. A cut on the beat is never reason enough if another frame carries the emotion better. Cut just before a blink, never in the middle.

## The steps

### 1. The radio cut

The story is built **with sound only** first: what is said, in the script's order, until it works as radio. Picture, music, colour and graphics come after.

1. A transcript with word times ([transcribe](../../tools/transcribe/tool.md) `--words`), or Resolve's own transcription once tested.
2. **The paper edit:** the quotes chosen against the script's beats and forces, with clips and timecodes, in `film.yaml`. Take more than needed.
3. Lay them on A1 (`AppendToTimeline`, in and out per quote), with margin left in the breath. Wash out "um" and false starts as in [video-edit](../video-edit/SKILL.md).

Four workers do steps 2 and 3 for Viska, in this order: the [Story Selector](../../workers/story-selector/worker.md) chooses, per beat of the approved `film.yaml`, the take and the passage that carry the story, from the transcripts read as text with rough times (`cut_list.py segments`), with every reordering, uncovered beat and contradiction between takes listed; the [Story Cutter](../../workers/story-cutter/worker.md) makes that selection the exact cut list from the word times and runs `cut_list.py check`, judging nothing; the [Story Reviewer](../../workers/story-reviewer/worker.md) reviews the cut list against the script and changes nothing, so a finding goes back to the selector or the cutter. Once the person has approved the reorderings, the uncovered beats and the review, the [Resolve Editor](../../workers/resolve-editor/worker.md) lays it as `<film>-rough-N` on the computer with Resolve (`cut_list.py` in the [resolve](../../tools/resolve/tool.md) tool).
4. **No sentence is assembled from pieces** so that it says something the person did not say ([no-invented-claims](../../guardrails/no-invented-claims.md)). Every reordering is listed for approval.

### 2. The picture

- **V1:** the speaker on camera where the face carries something (the opening, the emotion, the proof).
- **V2:** B-roll over everything else. Every join in the speech is covered by B-roll, a punch-in of at least 20 %, or Smooth Cut (at most four frames). A jump never shows in a brand film or a customer case; in a talking head for social media the jump is part of the genre.
- B-roll starts on the word that motivates it, holds two to five seconds, and comes in sequences (wide, close, the person) from the same shoot.
- **Contrast drives:** loud and quiet, fast and slow, wide and close. Shorten the shots towards the peak, then let it stand. Never show the peak at the start.

### 3. Transitions

**The straight cut is the base.** Everything else needs a reason in what is seen or heard.

| Device | When | Not |
|---|---|---|
| J-cut (sound before picture) and L-cut (sound after) | At **every** change of place or scene, 6–24 frames | When it becomes unclear who speaks |
| Match cut (shape, movement, sound) | Between places, times or ideas | More than one a minute |
| Cut on action | Mid-movement, same speed and direction | Out of habit |
| Smash cut | Quiet or calm, then loud on a beat | Twice in one film |
| Dissolve | Time passing, an inner state, something that should calm | As the default between cuts |
| Fade to black or white | A chapter ends | Between scenes close in time and place |
| Speed ramp, whip, masked transition | Only with material shot for it (50 or 100 fps, the whip in camera, something actually passing the lens) | A digital whip between still shots, archive light leaks, 3D, spin and page-turn effects |

One family of devices per film, at most two stylized transitions per minute.

### 4. Music and drama

1. **Map the track** first with markers: intro, build, peak, wind-down, end. Lay the film's acts on its parts: the opening on the intro, the rise on the build, the peak on the peak, the CTA on the end.
2. **Three to five hard syncs a minute** (the peak, accents). Other cuts fall on emotion and movement, preferably in the phrase gaps, two to six frames before or after the beat. More than half the cuts on the beat becomes a music video.
3. **Cut the music** on the bar lines so it ends on the last frame. Never fade it out.
4. **Silence:** one to three seconds without music just before or under the most important line. Room tone continues; digital silence sounds like a fault. In 9:16 at most a second and a half.
5. Sound effects only where something moves or the film changes part. Vary the whoosh, one riser per act, ending exactly on the beat. In corporate film, real sounds (a door, paper, the place) before trailer effects.

### 5. Graphics

Titles, name supers, numbers and end card in the client's look, with [motion-graphics](../motion-graphics/SKILL.md) and its templates. Graphics land on the word and show the idea; they do not repeat the words. A name super once per person, full name and role, spelled against the brief's list, as long as it takes to read twice (at least 2.5 seconds). All text inside the safe areas: 5 % in from the edge in 16:9; in 9:16 within x 120–888, y 288–1248 (1080×1920), subtitles around y 1000–1248.

### 6. Colour

One look for the whole film, so own footage, archive and AI clips read as one film:

1. **Input colour space per clip** (the camera's log for own footage, Rec.709 for most archive), not an extra transform on top.
2. **Correct before you grade:** exposure and white balance against a hero shot on the scopes, the clip's light zones as in [video-edit](../video-edit/SKILL.md).
3. **One creative look** and **one grain over everything**, at timeline level. The shared grain is the strongest device for mixed material.
4. **Frame rate:** the timeline at the client's frame rate (25 fps in PAL countries, from the client's settings); everything is converted on import.

### 7. Sound

Room tone under every join in the speech. At most five layers at once (speech, music, ambience, one or two effects). Music ducks under speech and lifts in montage. Dialogue levelled to about −14 LUFS for web and social media. Stock clips' own sound is replaced with own room tone or music.

### 8. The check

Before the person sees a version, Viska runs the timeline against the rules ([editing-craft, section 7](../../agents/viska/research/editing-craft.md)), and fixes or reports what fails:

1. At most two non-straight transitions a minute, one family of devices.
2. Shot length varies (coefficient of variation above 0.3), the peak is faster than the opening, and the end is allowed to stand.
3. At most half the cuts on the beat, except at the peak of an event film or reel.
4. Every join in the speech covered, no cut mid-blink, room tone whole.
5. At least half the changes of place or scene are J- or L-cuts.
6. Sound level, ducking, music ending with the picture, at most five layers.
7. All text inside safe areas, name supers long enough and spelled right, every person named once.
8. The first frame is not a logo; the hook shows within three seconds in 9:16 and six in 16:9, and the first frame says something without sound.
9. One frame rate, one look, one grain, AI clips marked and checked against the list of AI tells.
10. No assembled quotes; reorderings on the list for approval.

Then look at contact sheets from every beat and describe each picture in a sentence before judging it. What looks like AI slop ([editing-craft, section 6](../../agents/viska/research/editing-craft.md)) does not go out.

## Versions and checkpoints

| Version | The person decides on | Not |
|---|---|---|
| **Rough cut** (`-rough-N`) | The story, the order, the pace: does it hold against the brief? If something must be reshot, it is said now. | Colour, graphics, sound mix |
| **Fine cut** (`-fine-N`) | Graphics and names, the music, the colour's direction, the mix, claims and legal | A new story |
| **Locked** (`-locked`) | That the changes are made, and who gives the final yes | New wishes; they are a new order |

- **Every rendered version goes to `versions/<film>/<film>-vNN.mp4`** on the client's drive and into the production's record in Viska Studio: number, time, file, duration, feedback (what the person asked for, in their words), changes (what Viska changed, one sentence per point), and after approval who approved and when it was delivered. **Approved means the person said "approved" or pressed *Approve* on that version.** "Put it in delivery" or "video B is ok" is not an approval. Each step of a production is approved on its own. An approved version is copied to `delivery/`, never moved.
- **Feedback** comes in Viska Studio, written under the version with timecodes, or as markers with text in Resolve, which Viska reads through the API. **Collect it into one list** before anything is redone, show the list as a plan, then make the next version. Every correction that applies to more films is written into the template or the client's profile.
- The previous version stays as its own timeline.
- **At the lock:** the rights report and the music list ([film-sourcing](../film-sourcing/SKILL.md#the-rights-log)), the exports per channel ([media-export](../media-export/SKILL.md)), and the project exported as `.drp`.

Viska cuts everything inside the approved script on her own (shot choice, lengths, B-roll, transitions from the film's family, colour balance, sound level, line breaks) and reports it. She asks about anything that changes what the film says, costs money, concerns people's participation, or comes after the lock.

## Not yet

The ten checks are run by hand until `tools/timeline-check/` reads them off the Resolve timeline. Resolve 21.1's `AddTransition` and `NormalizeAudioLevel` are untested; until then transitions and speed curves go through FCPXML or Fusion, and levels are set by hand. Viska Studio for a film is [Viska Studio](../../apps/viska-studio/app.md), an app: the versions, the feedback with timecodes and the approvals, in the film's `review/` folder (story 4.1, on branch `heim/viska-studio` until merged).
