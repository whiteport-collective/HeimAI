---
name: images-in-documents
source: heim
owner: idun
description: "Adds an image to a document the one way Heim handles every image: the high-resolution original to the Heim's drive, a glass version and thumbnail to R2, an image block in the document, and publication formats later from the same original. Use when a person or an agent puts an image into a document, imports documents or a site that hold images, says \"add this picture\" (\"lägg in bilden\"), or asks why a document's images are gone, or for the image in another size or format for the site or social media."
used_by: [idun, saga, freya, mimir, viska]
version: 0.1.0
tools: [heim/image-to-glass, heim/docs-to-md, heim/site-to-md]
guardrails: [heim/media-files-stand-still]
---

# Images in documents

A document in a Heim is text in git. An image in it is not: the original is large and lives in the Heim's drive, the glass needs a small version that opens on any device, and the public site needs yet other sizes. So every image is handled the same way, in every Heim (Mårten via Saga, 2026-12-09, open-glass story 7.20), whoever adds it and through whatever route.

**Done means:** the document holds an image block for the image, its original is in the drive and opens from there, its glass version and thumbnail are in R2 (or in the staging folder, said plainly, when the Heim has no storage Worker yet), and `rule-check` passes.

## The steps

1. **Find the Heim's drive.** `storage.originals:` in the floor plan names it; the person's own Heim maps the name to a folder on this computer (`computers:`). Pass it as `--originals`, or set `HEIM_ORIGINALS`. None mapped: ask for it once, in one line; never put the original in git or in the document's folder.
2. **Run [image-to-glass](../../tools/image-to-glass/tool.md)** with the image and the document it belongs in. It copies the original to the drive at the document's mirrored path, makes the glass version and thumbnail, puts them in R2 through the storage Worker (`storage.previews:`), and prints the block. Put the block in the document where the image stands.
3. **Write the alt text and the caption yourself** when you can see the image (`--alt`, `--caption`): the alt text says what is in it for someone who cannot see it, the caption says why it is there. An importer takes them from the source where it has them.
4. **Importing documents or a site:** `docs-to-md` and `site-to-md` do steps 1 to 3 for every image they meet and report the ones they could not keep; they stop before writing when no drive is mapped, so images are never lost silently. A second run over text already imported (`--again` for a site) fills the images in.
5. **Another size or format** (the public site, social media, print): [export.py](../../tools/image-to-glass/tool.md#formats-for-a-channel) makes it from the original in the drive, never from the glass version. What is published, and when, is the person's yes ([publish-approval](../../guardrails/publish-approval.md)), as for every export ([media-export](../media-export/SKILL.md)).

## What never happens

- A document links an image by a web address, a file beside the document or an `<img>`: no tool made it, and `rule-check` says `image-unmade`. Re-add it through the tool.
- The original is edited, resized or sent to R2. Only the glass version and the thumbnail go there.
- The block is rewritten by hand. Changing the alt text or the caption is fine, and the glass does it without touching the two addresses; moving the addresses is the tool's job.
- A video or raw footage goes through here: a video keeps its original in the drive with a review copy in R2 by [publish.py](../../apps/viska-studio/app.md) as story 7.8 has it, and an embedded YouTube video stays a link.

## When a step fails

| What | Do |
|---|---|
| No originals folder | Ask the person for the drive's folder on this computer, once |
| No storage Worker for the Heim | The tool keeps the glass versions in its staging folder and says so; the glass shows the link to the original (7.8 AC2) until R2 is set up (story 7.8 AC2's `r2-setup`, not built yet; a bucket and a Worker are the person's step). Run the tool again then, and the files go up |
| An image the tool cannot read (SVG, a broken file) | It is listed in the report and left out of the document; say so to the person, with the file's name |
