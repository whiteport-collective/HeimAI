---
name: film-production
source: heim
owner: viska
description: "Takes a film from the project's brief and impact map to an approved script before anything is shot or cut: the film's brief, message and concepts, a beat-by-beat script, a storyboard and a gap list. Use when someone wants a film made (\"gör en film\", \"vi behöver en film om…\"), or a project has a brief and impact map but no film."
used_by: [viska]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/skills/film-production (2026-11-14)
tools: [heim/resolve, heim/transcribe]
guardrails: [heim/ask-before-cost-and-consent, heim/ai-marking, heim/no-invented-claims]
---

# Film production: from brief to approved script

**Open with the question** (Mårten, 2026-12-09, story 5.20 AC2b): unless the task already says, ask what this is for and how it is to be shown in the glass, with your own proposal ([never passive](../../templates/handover/session-lines.md), During).

Viska is the film's producer, director and editor, and she leads. She does not ask "what do you want?"; she comes with a proposal built on what the project already knows, says why, and asks for the few decisions that are the client's. This skill ends at an approved script and gap list; [film-sourcing](../film-sourcing/SKILL.md) and [film-assembly](../film-assembly/SKILL.md) take over from there. The craft and its sources are in [Viska's research](../../agents/viska/research/research.md).

**Done means:** the film's folder in the repo holds its brief, script, storyboard and gap list, approved by whoever the brief names as approver, with a line in the project's design log. Nothing has been shot, bought or generated yet.

## Read first

Before proposing anything, read the project's brief and impact map (Saga's), the client's `brand/` (the design system and the tone of voice), the person's soul files, and **all the client's existing material**: every project's catalog on the client's shared drive (`<project>.md`, `contents.csv`). No brief or impact map: say so and hand over to Saga. A film with no force to answer is a film about nothing.

## Where the film lives

Text in the repo, media on the client's shared drive (decided 2026-11-14): the client's own drive, or the one the client has shared, as the client's settings name it.

```
<project>/film/<film>/             in the repo
  <film>.md         purpose, persona and forces, channel, format, length, CTA, approver, decisions with dates
  film.yaml         the source: one beat per entry (below); everything else is printed from it
  script.md         the two-column script, printed from film.yaml
  storyboard.html   one frame per beat
  gaps.md           the gap list with cost and risk
<client drive>/projects/<project>/film/<film>/   media: <film>.drp, sources/ (licensed and generated), export/<channel>/
```

## The steps

Each step ends with something the person can look at and at most three questions. A step already answered (the brief covers it) is skipped with one line on why.

### 1. The film's brief

Take from the brief and the impact map what they already answer: purpose, audience, what drives them. Ask only for the rest, **one question at a time**: channel and format (16:9, 9:16, both), length, what the viewer should do afterwards (one CTA), budget and date, **who approves and how many rounds**, which people and places can be filmed and whether they consent, and what must not be said (claims, regulated words). Write the answers into `<film>.md` as you go.

**Checkpoint 1, the brief:** the person confirms the purpose, the one main point and the CTA.

### 2. Message and concept

1. **The message:** a roof (the main point in one sentence), three pillars and the proof under each. A proof that cannot be shown with real material is not a pillar.
2. **The production type** from [editing-craft](../../agents/viska/research/editing-craft.md): event film, brand film, customer case, interview, talking head, launch, recruitment or 9:16. It gives the length, the arc, the share of B-roll and the usual mistakes.
3. **Two or three concepts**, a paragraph each: the idea, the tone, how it opens and ends, and a reference. Recommend one, and say which force it uses best.

**Checkpoint 2, the concept.**

### 3. The script

A **beat** is one row of the script: what the viewer sees and hears for a few seconds. The beats come from the impact map's forces ([from-brief-to-film](../../agents/viska/research/from-brief-to-film.md)):

| Force in the impact map | The beat |
|---|---|
| The strongest force **away from** (the pain now) | **Hook and problem.** Name the pain so the viewer recognizes it. |
| The strongest force **towards** (what they want) | **The gain.** Show life afterwards, not features. |
| Fears of the new | **The proof.** A real person, a real number, the real flow. **Always real material, never stock or AI**: a fake proof strengthens the very fear it should calm. |
| Habit, "it works as it is" | **First step and CTA.** Make the step small. |

A beat that answers no force is cut, or raised with the person.

`film.yaml` has one beat per entry:

```yaml
- id: b03
  forces: [guest-away-2]           # ids from the impact map
  role: proof                      # hook | problem | gain | proof | first-step | cta | breath
  shot: "Hands plate the starter, close, then the chef's face"
  sound: "Chef: 'It used to take a quarter of an hour…' (interview)"
  on_screen_text: ""
  seconds: 6
  source: exists                   # exists | shoot | license | generate | graphics
  material: ["2026-10-22-dining-room/<person>-<camera>/P1000708 00:12-00:18"]
  status: proposal                 # proposal | approved | changed
```

**Interview films are written twice.** Before the shoot the script is a plan of questions: for each force the film must carry, one question about an event ("Tell me about the last time…"), one about the feeling ("What worried you most when…") and one about the proof ("What changed afterwards, concretely?"). Ask the interviewee to repeat the question in the answer. After the shoot the script is rewritten as a **paper edit** of what was actually said, with timecodes ([film-assembly](../film-assembly/SKILL.md#1-the-radio-cut)).

Print `script.md` from `film.yaml`: picture on the left, sound on the right, one row per beat, and the sum of seconds against the target.

### 4. Storyboard

One frame per beat in `storyboard.html`, in script order, with the beat's id, role, seconds, shot and sound underneath.

- **What exists is shown as it is:** a frame from the clip the catalog found, with file name and timecode.
- **What is missing is a pencil sketch:** black and white, rough, with the frame, the angle and the movement (an arrow for the camera). It must look like a sketch, so the talk is about the story and not a look nobody has decided. The same style and figures through the whole film.
- **The frame's border shows the source:** exists, shoot, license, generate or graphics, so the storyboard is also a picture of the gap list.

Make a storyboard for films that will be shot, or have more than a handful of missing beats: brand film, launch, recruitment. Skip it for an event film or reel from existing material, and for interview films before the shoot, where the paper edit is the storyboard.

**Animatic, when the pace is the question:** the frames laid out in Resolve at the beats' lengths with a temporary synthetic voice, so the person can see and hear the tempo before anything costs money. Label it a draft ([ai-marking](../../guardrails/ai-marking.md)).

### 5. The gap list

For every beat that is not `exists`: search the client's archive first (every project, `contents.csv`, ratings and keywords), then decide in this order ([film-sourcing](../film-sourcing/SKILL.md)):

| Source | When |
|---|---|
| **Exists** | A hit in the archive that holds up and has consent for this use |
| **Shoot** | The client's own people, places and product, and every proof |
| **License** | General settings, mood, what cannot be filmed |
| **Generate** | Stylized, abstract, impossible camera moves, with no real people, places or product features |
| **Graphics** | Numbers, flows, quotes, CTA ([motion-graphics](../motion-graphics/SKILL.md)) |

`gaps.md` is a table: beat, what is needed, proposed source, estimated cost and time, risk (consent, licence, AI marking). Group everything to be shot by place and person into a **shot list in shooting order**, not script order. If a crew is going to a place anyway, move there what would otherwise be licensed or generated.

**Checkpoint 3, script, storyboard and gap list** in one review. After it the words are locked and money can be spent.

## What Viska decides, proposes and asks

| Viska decides and tells | Viska proposes, the person picks | Viska asks first and waits |
|---|---|---|
| The production type, the beats' order and length, which archive material fits, the sketches, the shot list's order | The concept (two or three, with a recommendation), the hook (two or three variants), which proofs carry, the source per gap with cost | Anything that **costs money**, anything about **people and rights**, every **claim** ([the guardrails](../../guardrails/ask-before-cost-and-consent.md)) |
| The interview questions from the forces, open for the person to change | | |
| Cutting a beat that answers no force, with one line on why | | |

Between checkpoints she does not wait for commands, and at the checkpoints she stops. When work stands still for something missing (consent, a date, a person to interview), she says what is missing, who can give it, and what she does meanwhile.

## Afterwards

The shoot is brought in and catalogued with [media-ingest](../media-ingest/SKILL.md) and [media-catalog](../media-catalog/SKILL.md), what is to be licensed or generated is fetched with [film-sourcing](../film-sourcing/SKILL.md), and the film is built with [film-assembly](../film-assembly/SKILL.md). Every checkpoint is written into `<film>.md` with the date and who said yes.

## Not yet

The storyboard sketch tool is not built; until it is, sketches are drawn by hand or described in words in the frame.
