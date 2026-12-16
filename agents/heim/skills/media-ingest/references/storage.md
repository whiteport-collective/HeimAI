# Where photos and video live

Applies to every agent that handles a project's photos, video and sound; Viska owns the flow. The principle behind the layout, that originals are never touched and a saved media file never moves, is the guardrail [media-files-stand-still](../../../guardrails/media-files-stand-still.md). Everything here follows from it: what never changes is the **path under the media root**, so folder and name are decided once, when the material comes in.

## The media root

The client's own shared drive, or the one the client has shared, as the client's settings name it; never a personal drive or the agency's. On a shared drive the files belong to the drive, not to a person, so they stay with the client when someone leaves, and a whole project can be shared at once. The root may change (from the cloud drive to an archive disk); the structure under it moves along unchanged. Each computer sees the root at its own path (Google Drive for desktop, or another sync client); the tools take it as `--media <folder>` and never assume one.

Personal recordings (meetings, calls) are not project media and live in the person's own media folder.

## The layout

The storage mirrors the repo: a project's media folder has exactly the name of the project's folder in the repo.

```
<media>/
  inbox/                               the shared inbox: anything that arrives without an obvious home
  projects/
    <start-date>-<project>/            the same name as the project in the repo
      <project>.md                     the project's notes: goals, deliveries, people, places, schedule, the best
      log.md                           who did what with the material, people and agents, newest first
      inbox/                           new material for this project; Viska sorts it and empties it
      inspiration/                     references the photographer adds for the brief
      <date>-<place>/                  a recording: one day at one place
        <date>-<place>.md              the recording's notes: place, time, light, who, cameras, clock drift
        <date>-<place>.drp             the recording's Resolve document: accepted photos and usable clips, rated
        contents.csv                   one row per file: what it shows, keywords, scores, rating, rejects
        ingest.csv                     one row per file: when, from where, taken, camera, size, sha256
        original/<person>-<camera>/    who shot it and with which camera: anna-lumix-s9, erik-iphone-15
          P1000708.MP4                 the originals, photo and video mixed, the camera's own names
          P1000708.RW2, P1000708.JPG
          P1000708/                    everything made from that file, only once something is made
      media-bank/                      finished files for the client's media bank
        <date>-<place>/                all cameras and photographers together
        media-bank.csv                 one row per file: title, description, keywords, photographer, recording, original
      delivery/photos/<place>/         what the person approved, finally developed (naming: media-export)
      delivery/video/<place>/
      export/<channel>/                versions for one channel (web, print, video header), made from finished files
      film/<film>/                     a film's media: its versions, sources and Resolve document (film-production)
```

- **A recording is one day at one place.** Two places on one day are two recordings, split by the files' time stamps and the project's schedule.
- **Person and camera are always in the folder's name,** `original/<person>-<camera>/`, also when someone has only one camera. It keeps apart file names that would otherwise collide (cameras restart their numbering) and works when a person has several cameras.
- **The camera's files are never written:** no metadata, no rename, no conversion in place. The only thing created under `original/` is the folder beside a file (below). The exiftool guard refuses every path under `original/`, that folder included; a tool that makes a file there writes its metadata before the file is in place.
- **A film's media** live in `film/<film>/`, the text in the repo: see [film-production](../../film-production/SKILL.md#where-the-film-lives). A film's versions are numbered with two digits and never moved; a delivery is a copy of a version, checked with sha256.
- **All names** in lower case with hyphens, no spaces and no letters outside a to z, so they work in scripts, in Resolve and on every computer.
- **The project folder** exists on the drive only once the project has media.
- **Media never go in git.** The repo holds transcripts, scripts and decisions.

### The folder beside a file

A folder with the same name as the file, beside it, holds what is made from it (`P1000708/` beside `P1000708.MP4`, and beside `P1000708.RW2` and `.JPG`, which share the name). A photo that has only been rated gets no folder; a clip that has been transcribed does.

| File | What |
|---|---|
| `P1000708.md` | the description: what the clip shows, scenes with times, people, quotes, scores, proposals |
| `P1000708.srt`, `P1000708.words.json` | the transcript with times, and the time of every word |
| `P1000708.proxy.mov` | a light copy for editing (1080 high, H.264) |
| `P1000708.dng` | a DNG of a RAW photo with the camera's colour profile embedded |
| `P1000708.jpg` | the photo's preview, developed from RAW |
| `P1000708.cube` | the clip's colour balance (light zones: `P1000708.light-N.cube`) |
| `P1000708-cleaned.mp4`, `.srt`, `.csv`, `.xml` | the cleaned version of speech, with the time map both ways and a timeline |
| `P1000708.cut-N.mp4` | a cut from the clip, as its own file |
| `P1000708.drt` | the clip's archive when it goes to the media bank: the layers (raw, clean, moments) with colour, without media |

### The shared inbox

One folder at the root, `<media>/inbox/`, without projects or per-person folders, for everything whose home is not obvious, also pictures others have sent. Whose they are shows in the metadata (make, model and serial against the cameras in people's soul files). Whoever uploads may make folders that help the sorting (`interview city`, `from anna`); Viska reads their names as clues. She groups by time, camera, GPS and what the pictures show, and proposes a project and recording per group, or a new project. The person says yes, picks another or says no, and only then are the files moved. Pictures without a time (sent through a chat app, screenshots, exports) are placed by what they show.

## The gear

Cameras live in the person's soul file: a `## GEAR` section in `users/<user>/user.md`, which every agent reads.

```
| serial | make | model | person | camera | checked | notes |
|---|---|---|---|---|---|---|
| <serial> | Panasonic | DC-S9 | anna | lumix-s9 | 2026-10-24 | artist not set in the camera |
```

A new camera is written once, in its owner's file (`media_copy.py register`). When Viska cannot reach that file, it goes into the project repo's `users/<person>/user.md`, and the person moves it to their own. Phones write no serial number; they are told apart by model and person.

## Knowledge about the material

Each project and recording carries its own knowledge as plain text beside the media, written by [media-catalog](../../media-catalog/SKILL.md) right after ingest. The main file of a folder is named after the folder (`<folder>.md`), never `README.md`. It follows when the folder is shared or archived, and makes the material searchable long after ("the group photo where everyone laughs").

| File | Content |
|---|---|
| `<project>.md` | The job in a few lines, the people who appear (name, role, how to recognize them), one line per recording, the favourites, a link to the project in the repo |
| `log.md` | One line per event, newest first: `- 2026-10-22 · viska (<user>) · Catalogue: 2026-10-21-dinner, 380 files, 41 clips transcribed`. Handovers stay in the repo's sessions; the log points there |
| `<date>-<place>.md` | Place, time, what happened, the light, who was there, the sources and their settings, clock drift between cameras, what is missing |
| `contents.csv` | One row per file, columns below |
| `<clip>/<clip>.md` and `.srt` | The description with scenes and times, and what is said with times; Resolve reads the `.srt` as a subtitle track |

`contents.csv` columns: `file, source, kind, taken, description, keywords, technical, technical_note, artistic, artistic_note, rating, favorite, proposal, reason`. Description and keywords in the project's language; `technical`, `artistic` and `rating` from 1 to 5; `favorite` is `yes` or empty; `proposal: reject` with a `reason` is the list of rejected files. No file is deleted until the project is emptied (below).

`ingest.csv` columns: `when, action, file, source, taken, camera, bytes, sha256`, written by [media-copy](../../../tools/media-copy/tool.md). The checksums are used again when the folder is archived.

- **People:** named only when they are part of the project or have consented; others are described ("a teacher at the window table"). Follow the project's governance.
- **On exports,** description, keywords and credit are written into the file ([exiftool](../../../tools/exiftool/tool.md)), so they travel with it.

## Working and sharing

- **Work locally; the cloud drive is the transport.** New material is read from the card or the inbox, and analysis, transcripts and cleaning are written to a work folder on the computer first (the work folder is a setting of the computer, not of the client). When a step is done, the result is copied into the project's media folder in one checked go. `media_copy.py space` says whether the drive's cache has room for working directly in the media folder instead.
- **Video is always rendered locally,** in the computer's video folder, and copied to the drive when the file is finished. A render written directly to a synced drive buffers against the network while it grows, and the sync client may refuse or quarantine it.
- **Proxies and DNGs are made at ingest:** every clip gets `<clip>/<clip>.proxy.mov` ([media-worker](../../../tools/media-worker/tool.md)), so editing runs on a computer without a graphics card; every RAW that is not DNG gets `<photo>/<photo>.dng` ([photo-develop](../../../tools/photo-develop/tool.md)).
- **Make the project folder available offline** on the computer where it is edited, so video is not streamed ([cloud-storage](../../../tools/cloud-storage/tool.md)).
- **The editing program points at the files where they are;** it does not copy them. Each Resolve document is also saved as `.drp` beside the material. Everyone sets **Path Mapping** in the project settings to their own path to the media root, and Resolve translates the links, as long as everything the project uses lies under the project's media folder. Path Mapping through a cloud drive is not yet tried with two people; try it before a project depends on it.

## Deleting

Deleting a photo or clip is a mark, not a move.

- **Originals stay where they are,** also deleted ones: no folder for deleted files and no sorting into folders by content or production. A move breaks the links in Resolve, the catalogue, the media bank and the posts, and a photo often belongs to several productions.
- **The mark is the truth:** `proposal: reject` in `contents.csv` (Viska's proposal) and the person's `delete` in the studio. A deleted file disappears from every view and cannot be chosen for a delivery; undone, it comes back.
- **The folders that mean something are the deliveries:** what the person approves is written as finished files into `delivery/`, ready to use (the format is [media-export](../../media-export/SKILL.md)'s).
- **Emptying is done at the person's request,** when the project is delivered or space is needed. Viska shows what goes and how much space it frees, checks that no delivery uses the files, and waits for a yes. Then the original, the camera's JPEG and the folder beside the file go to the drive's trash (recoverable for a while), and the emptying is logged. Never a final delete.

## Archiving

When the drive needs room, the project folder is copied to an archive disk with the same structure, checked against the checksums in `ingest.csv`, and only then removed from the drive. Only the root changes. A separate process from editing, done only on the person's yes; it has no skill or tool yet.
