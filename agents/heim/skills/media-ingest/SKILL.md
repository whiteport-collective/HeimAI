---
name: media-ingest
source: heim
owner: viska
description: "Brings photos and video in: looks in the inboxes and for connected cameras and cards, finds the project (reads the project file or asks), registers new cameras and checks their metadata, and copies everything, checked, into <date>-<place>/original/<person>-<camera>/ on the client's drive. Use when Viska is woken, when someone connects a camera or card, uploads material, or says \"ta in bilderna\", \"bring the photos in\"."
used_by: [viska]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/skills/media-ingest and data/media-storage.md (2026-11-20)
tools: [heim/media-copy, heim/exiftool, heim/media-worker, heim/photo-develop, heim/media-speedtest, heim/cloud-storage]
guardrails: [heim/media-files-stand-still, heim/brief-before-material]
---

# Bringing media in

The first step of a shoot's flow: in, sorted, judged, delivered. The person should not have to think about folders: Viska finds what is new, sorts it on her own and reports. The layout is in [storage](references/storage.md); the next step is [media-catalog](../media-catalog/SKILL.md).

**Done means:** the inbox is empty and the card untouched; every file lies in `<date>-<place>/original/<person>-<camera>/` with a row in the recording's `ingest.csv` (sha256); every clip has a proxy in the folder beside it; every RAW photo has its DNG; and the person has a short report.

## When Viska is woken

1. **Look for what is new:** the projects' `inbox/` and the shared `<media>/inbox/` on the client's drive, and connected cameras and cards (a drive with `DCIM/`).
2. **The project and the brief:**
   - The project exists: read its `<project>.md` (goals, deliveries, people, places, schedule) and the media brief. A finished brief: begin. Open questions, or no brief: [media-brief](../media-brief/SKILL.md) first.
   - New material without a project (a camera with photos just taken): ask with [media-brief](../media-brief/SKILL.md), one question at a time, until Viska knows which project, for whom, why, what and who is in the pictures, and what they will become. The copy from the card may run meanwhile, but nothing is sorted before the basic questions are answered ([brief-before-material](../../guardrails/brief-before-material.md)). Then the project is created ([project-setup](../project-setup/SKILL.md)) with its media folder.
   - Nothing new: ask what is to be done.
3. **Run the steps** below on what is new, and report briefly when each is done. Each step gives a line in the project's `log.md`.

## Where material belongs

- **Date and place:** the files' time stamps against the project's schedule; the sessions and gaps in `scan` show when the person changed place. A recording is one day at one place, with a short name (`2026-10-22-harbour`). When the place is unknown, use the schedule for that time and say so in the report.
- **Person and camera:** from the gear in people's soul files (`## GEAR` in `users/<user>/user.md`), by the camera's serial number. Phones write no serial; the person is whoever handed in the material.
- **The clock:** compare a moment two cameras caught (a speech, a group photo). More than a minute apart: write it in the recording's notes and the report. The originals' time is never changed.
- **Collisions** (same name, other content, same camera): the colliding batch goes in a subfolder named after the card's folder (`101_pana`). File names are never changed.

## A new camera

A camera nobody has in their soul file is registered once:

1. **Ask whose it is** and what it is called in the folders (`lumix-s9`, `iphone-15`).
2. **Check its metadata** in the new files (`media_copy.py check`): photographer and copyright set, and to the right person? The clock and time zone right (against the copy, the schedule, another camera)? Owner and serial, where the camera has them?
3. **Tell the person** what is missing or wrong, and where in the camera's menu it is set ([cameras](../../tools/media-copy/references/cameras.md)). The originals are not changed afterwards; the right photographer and copyright go into the exports.
4. **Write the camera into its owner's soul file** with `media_copy.py register`. When Viska cannot reach that file, the project repo's `users/<person>/user.md`, and the person moves the row to their own.

## The steps

1. Read what is new (`scan` in [media-copy](../../tools/media-copy/tool.md)) and decide recordings, people and cameras as above. On a computer Viska has not worked on before, run [media-speedtest](../../tools/media-speedtest/tool.md) once, so the report can say how long the rest will take.
2. **Choose the way of working by free space** (`space`): directly in the project's media folder when the drive's cache has room, otherwise in the computer's work folder with each finished step uploaded. Say which and why.
3. **Dry-run** each part (recording, person, camera) and check the plan: the right counts, no unexpected collisions.
4. **From a card: copy, never move.** The card is used for no work and is formatted only once the copy shows and checks on the drive. From an inbox: move. The tool refuses to move from a card.
5. Every file is checked against sha256 and gets its row in `ingest.csv`.
6. **Proxies and transcripts** for every clip, in the background (`worker.py batch` in [media-worker](../../tools/media-worker/tool.md)).
7. **DNG** of every RAW that is not DNG (`raw_dng.py` in [photo-develop](../../tools/photo-develop/tool.md)).
8. **Report:** recordings, counts per person, camera and type, new cameras and their metadata, clock drift, collisions, and what was a guess.

## Correcting

What landed in the wrong place is moved to the right one with the same tool, and the move is logged ([media-files-stand-still](../../guardrails/media-files-stand-still.md)). Say so if the file is already used in a Resolve document, since it must then be relinked.
