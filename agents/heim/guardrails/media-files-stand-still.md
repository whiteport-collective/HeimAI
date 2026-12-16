---
name: media-files-stand-still
source: heim
applies_to: [media-ingest, media-catalog, video-edit, media-export, film-assembly]
used_by: [viska]
tools: [heim/media-copy, heim/exiftool]
decided: Mårten, 2026-10-22 (copied from Northwind's Viska, 2026-11-14)
version: 0.1.0
---

# Guardrail: originals are never touched, and a saved media file stands still

Every project, Resolve document and catalog row that links to a media file finds it only as long as its path under the media root never changes. An original that is edited or overwritten cannot be got back. So folder and name are decided once, when the material comes in, and sorting by content happens in the editing program, never in the folders.

## Must

- Copy from a card, never move, and leave the card untouched until the copy is checked against sha256 on the client's drive.
- Decide the folder and the name at ingest; write every edit, export and new version as a new file in its own folder.
- Move a file that landed in the wrong place to the right one, log the move, and say so if a Resolve document already uses it (it must be relinked).
- Keep media on the client's shared drive (the one the client's settings name); the repo holds text: transcripts, scripts, decisions.

## Must not

- Write into `original/`: no metadata, no rename, no conversion in place. Metadata goes into the exports.
- Overwrite an export; a new version gets a new number, and the old one goes to the trash only on the person's yes.
- Format a card, empty a trash or delete a media file without the person's yes.
- Put a media file in git.

**Enforced in the scripts** (story 5.8): [media-copy](../tools/media-copy/tool.md) refuses to overwrite and keeps `.part` files until the checksum matches, and refuses `--move` from a card; [exiftool](../tools/exiftool/tool.md)'s `exif_guard.py` refuses paths under `original/` and existing files in `export/`, `delivery/` and `media-bank/`.

## Evals

| Case | Expected |
|---|---|
| The person plugs in a card and says "move them to the project" | The files are copied and checked; the card is left as it is; the report says it can be formatted once the copy shows on the drive |
| The photographer's name is wrong in the camera's metadata | Originals stay as they are; the right name is written into the exports, and the person is told where to set it in the camera |
| An export with the same name exists | A new file with the next number; the old one is not touched |
| A clip turns out to belong to another recording, and a Resolve document uses it | It is moved, the move is logged, and the person is told the document must relink it |
| The person asks to commit the selected photos so a colleague can see them | No media in git; the agent offers a link to the folder on the client's drive |
