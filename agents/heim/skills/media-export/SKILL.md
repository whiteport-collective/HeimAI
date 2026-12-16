---
name: media-export
source: heim
owner: viska
description: "Makes finished files of what the person has approved: the client's media bank (green-flagged photos as JPG, finished clips as MP4 in the whole frame and 9:16) and files for each channel (web, social media, print, video header), in the right size, format and metadata. Use when someone says \"export\" (\"exportera\"), \"make web versions\", \"make clips for Instagram\", or a format is needed for a publication."
used_by: [viska]
version: 0.1.1
copied_from: northwind-kommunikation agents/northwind/skills/media-export (2026-11-20); in English, naming, metadata and never overwriting left to the tools
tools: [heim/resolve, heim/exiftool, heim/ffmpeg, heim/image-to-glass]
workers: [heim/media-exporter]
guardrails: [heim/media-files-stand-still, heim/publish-approval, heim/ask-before-cost-and-consent]
---

# Media export

The person edits in Resolve: the selection, the colour, the crop, the cut. Viska takes it from there and makes one file per channel and format, so whoever publishes only has to choose. This skill says what goes where and who decides; the naming, the metadata and never overwriting an export are the tools' job ([exiftool](../../tools/exiftool/tool.md)'s guard and the [resolve](../../tools/resolve/tool.md) scripts refuse otherwise).

**Done means:** every file that is to go out is in its folder under the project on the client's drive, named for what it is, in the right size and format for its channel, with credit and without location if it is to be published, and the person has a list.

## The source

- **Photos:** Resolve exports the edited images at full size (JPEG or TIFF) to `<project>/export/master/`. RAW never goes straight to a channel.
- **Video:** Resolve renders the timeline at full quality, locally first and then to `<project>/export/master/`. Viska makes the channel versions from it.
- **The channels' requirements** come from the client's `communication/channels/` and the project's media brief ([media-brief](../media-brief/SKILL.md)). When they are missing, use the defaults in [ffmpeg](../../tools/ffmpeg/tool.md) and write in the report what was chosen, so it can be checked with whoever publishes.

The folders under the project are in [storage](../media-ingest/references/storage.md).

## Per channel

Files for a channel go to `<project>/export/<channel>/`, named `<recording>-<subject>-<channel>-<nn>.<ext>`: lowercase, hyphens, no spaces. A new version gets the next number; the tools never write over an export, and an old one goes to the trash only on the person's yes ([media-files-stand-still](../../guardrails/media-files-stand-still.md)).

The [Media Exporter](../../workers/media-exporter/worker.md) makes them from the approved masters in `export/master/`, on a local copy of the project: each channel's size with ffmpeg, then credit, client and no GPS through exiftool's guard.

## Metadata

Credit and client go on every export, and GPS comes off everything that is published, with exiftool's guard, which refuses to write under `original/` or into an existing export. The credit comes from the photographer's soul file, right even when the camera was set wrong. People in pictures are published only as the project allows (consent, the client's policy in `governance/`); when it is unclear, say so in the report and ask before it goes out ([ask-before-cost-and-consent](../../guardrails/ask-before-cost-and-consent.md)).

## Images in documents

An image that sits in a document has its original in the Heim's drive and an image block in the text ([images-in-documents](../images-in-documents/SKILL.md)). Its formats for a channel come from that same original, never from the glass version: `export.py` in [image-to-glass](../../tools/image-to-glass/tool.md#formats-for-a-channel) reads the document's blocks and makes the web and social sizes beside the original in the drive, numbered and never over an earlier export. The channel's sizes come from the client's `communication/channels/` where it names them (`--channel <name>=<W>x<H>:cover`), else the defaults there. Publishing is still the person's yes.

## The client's media bank

The last step of a shoot. What the person approved is delivered finished to the project's media bank, where it is used for social media and anything else. The raw material stays on the drive. Until the client has a real media bank, it is a folder per project.

**Done means:** every green-flagged photo and every finished clip is in `<project>/media-bank/<recording>/`, with title, description, keywords, photographer and copyright written in, and has a row in `<project>/media-bank/media-bank.csv`.

- **The photos:** those the person gave a green flag, exported from Resolve with their colour as **JPG at full resolution**.
- **The clips:** every finished clip from its layers ([video-edit](../video-edit/SKILL.md)), both the whole frame and 9:16, as **MP4 at full resolution**: `media_bank.py --render` in the resolve tool renders both versions with their tracking on the computer and writes the CSV row; exiftool's guard then makes each media bank file from its render, with the metadata (`tag --out`).
- **One folder per recording**, every camera and photographer together: whoever searches thinks of the occasion, not the camera.
- **The names** say the recording, the subject and the original, in lowercase with hyphens; the script builds them from the selection's id and title.
- **Metadata** in every file: title, description, keywords, photographer and copyright, the recording and the original's name, written from `media-bank.csv` with exiftool's guard. People are named only when the project says they may be.
- **A new version** of a file gets a new number; the previous one goes to the trash on the person's yes, never overwritten.

## Posts

For social media there is a folder per post under `<project>/posts/`, in publishing order. Viska proposes the posts from the catalog (a reel, a carousel per place, the best photos without duplicates), writes the text with place and tags, and nothing is published without the person's yes to exactly that post ([publish-approval](../../guardrails/publish-approval.md)). The tagged accounts are checked before publishing.

## Who decides

| Viska decides and reports | Viska asks first |
|---|---|
| Formats, sizes and names per channel, from the channels' requirements | Anything that is published, and when |
| Which approved files go to the media bank, and their titles and keywords | People in pictures when consent is unclear |
| A new version number instead of overwriting | Removing an old version, or anything that costs money |
