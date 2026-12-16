---
name: notebooklm-podcast
source: heim
owner: viska
description: "Makes a podcast with NotebookLM from a brief and a script, and takes it all the way to delivery: a script NotebookLM cannot bend, several generated versions analysed against the brief, the best parts merged at the pauses, and the podcast illustrated as a calm video from NotebookLM's own stills. Use when a person wants a podcast or an illustrated podcast from NotebookLM, wants a NotebookLM version analysed or improved, or wants two versions merged."
used_by: [viska]
version: 0.1.1
tools: [heim/transcribe, heim/podcast-merge, heim/upscale, heim/still-video, heim/ffmpeg]
workers: [heim/podcast-analyst]
guardrails: [heim/no-invented-claims, heim/brief-before-material, heim/ai-marking, heim/media-files-stand-still]
---

# A NotebookLM podcast, all the way home

Learned on a first project (2026-11-28): a 25-minute podcast from NotebookLM, analysed, rewritten, generated again, merged from two versions and illustrated, in one day. The person on NotebookLM (Mårten, 2026-11-28: "It adds such good things. They really make it come alive.") The method keeps that and steers it.

**Done means:** a podcast the person calls finished, named without a version number in the project's delivery folder (and its Drive mirror), every version before it logged with the person's feedback, and, if asked for, the illustrated video beside it.

## The brief comes first

The brief says why the podcast exists and what it should lead to, not only what it covers (for "Steady Ground": influence without conflict, so the listener reaches the conclusion alone). Everything below is judged against it. The script holds only the text NotebookLM reads; checks, sources and open questions stay in the brief.

## Writing a script NotebookLM cannot bend

NotebookLM makes vivid whatever it is given and improvises the rest. So:

- **Give every carrying part a concrete, true picture.** Abstract parts are skipped or filled with invention (version 01 dropped the thesis and invented hormones and a manager's bonus). A packer in week three whose best day is 420 and whose own goal tomorrow is 430 came through word for word.
- **Mark the heart.** "This is the heart of the episode, so let's take it slowly." Parts that are easy to skip are said to be easy to skip.
- **Say a charged line once, with its context, then give it a name.** A quote repeated three times became a recurring threat; said once and then called "the standard answer", it stayed fair.
- **Set the tone early and plainly.** "This is not a story about villains. Everyone in it means well." (Mårten: "Everyone actually means well.") NotebookLM repeats it and judges no one.
- **Announce the form and keep count.** If it should end with questions, say so in the opening, say "five of them", and say they will not be answered. Otherwise it ends with a plan.
- **No caveat that can be turned around.** A named counter-study became support for the opposite. Say a counter-finding without the name: "so this is a question, not a promise".
- **Keep side examples short.** A vivid case on one side of a debate became 40 one-sided seconds; one sentence for the debate is enough.
- **Quote the source exactly.** A loose paraphrase of the culture book became a factual error.
- **Every named researcher comes with how the study was done**, or is not named.
- **Length:** about 4,500 to 4,800 words gave 21 to 25 minutes.
- **A steering text** goes in NotebookLM's customisation with the script: the sections to include, the form of the ending, the tone, and "use only the numbers and studies in the script". Keep it in the analysis so the next version uses it.

## Versions, analysis and merging

Generate more than one version; each is different. Log every version in the delivery folder's versions file, the newest first, with the person's feedback under it in their own words.

**Analyse a version against the brief, not against taste.** Transcribe it with word times (transcribe). Map it against the script's sections: what came through, what is missing, what was added. Cut candidates get exact times and a reason. Before calling something invented, look it up in the script; a claim that sounded made up was in it.

**Merge versions at the pauses.** NotebookLM's generations share the same two voices and the same sound, so a join in the pause between two lines is not heard (Mårten: "the join at 0:46 can't be heard"). Take the frame from the best version and borrow its vivid passages from the others: an opening, a story the frame tells only abstractly, a last line. Check every join by transcribing a few seconds around it before the person listens (podcast-merge).

## The illustrated podcast

NotebookLM's video version is the source of the images: its stills, taken at each scene change and upscaled to 4K (upscale), so a 1080p film can move slowly and stay sharp. A second, weaker video may lend stills for clear gaps; a different style is used sparingly.

**Leave out** stills with invented numbers, photos that look like real people, examples cut from the script, images that cast someone as the villain, images close to a person's private figures, and end cards.

**The pace, as the first user approved it:** 20 to 30 seconds per still; about half of them standing still; the rest a slow zoom (about 6 % over the shot, easing in and out), no pans by default; half-second crossfades; a still reused with another crop rather than a new still for every sentence. No sudden diagram or anatomy among the scenes from the floor ("it gets strange when you suddenly show a picture of the brain"). Render a two-minute preview for the person before the whole film (still-video).

## Delivery

The version that can be sent is named as the delivery, without a number (`<name>-podcast.m4a`, `<name>-podcast-video.mp4`); the numbered ones stay beside it. The Drive mirror uses the repo's folder names. Mark the podcast as made with NotebookLM where it is shared (ai-marking).
