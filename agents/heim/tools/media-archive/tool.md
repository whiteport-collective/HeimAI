---
tool: media-archive
used_by: [viska]
skills: [media-catalog, social-create]
needs: Python 3.10+, Pillow (pillow-heif for HEIC), ffmpeg for films, the GitHub CLI or GITHUB_TOKEN for R2
packages:
  mac: [brew:ffmpeg-full!link, brew:gh, pip:pillow, pip:pillow-heif]
  windows: [winget:Gyan.FFmpeg, winget:GitHub.cli, pip:pillow, pip:pillow-heif]
version: 0.1.1
---

# media-archive

Shows one media folder in a Heim's Media Archive: a thumbnail of every picture and film in it goes to R2, and the folder's gallery document is written, which the glass draws three wide. **The folder stays where it lies and nothing in it is touched**; reorganising it is a dialogue with the person, never done by the tool. Built 2026-12-17 for the photo sessions on a shared drive.

## Command

```bash
python agents/heim/tools/media-archive/media_archive.py <folder> --doc <marketing>/media-archive/<name>.md [--title "..."] [--source "..."] [--kind Original] [--limit N] [--dry]
```

In HeimAI-Dev, until the release: `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/media-archive/media_archive.py`.

| Option | |
|---|---|
| `--doc` | the folder's gallery document, one per folder, in the Heim's `media-archive/` under Marketing |
| `--title` | the gallery's title, else the folder's name |
| `--source` | where the folder lies as a person names it, else from the path (`Whiteport Team/Photo Sessions/…`) |
| `--kind` | every card's `Typ:` line (`Original`, `Skiss`, `Referens`); a film is always `Film` |
| `--limit` | only the first N files, to test |
| `--dry` | make the thumbnails locally, send nothing, write no document |

## What it does

1. Takes every picture (JPEG, PNG, WebP, GIF, TIFF, BMP, HEIC) and film (MP4, MOV, M4V, AVI, MKV, WebM, MTS) in the folder and its subfolders, in natural order (2 before 10), the folder's own files first. Other files are counted and left out.
2. A thumbnail of each, 480 px WebP, made the way [image-to-glass](../image-to-glass/tool.md) makes them (the same module); a film's from a frame a second in, read by ffmpeg without copying the film.
3. Puts each in R2 under the document's image folder through the storage Worker.
4. Writes the document: front matter `kind: media-archive` and `source:`, the title, a line with the counts, and a card per file: `### <file>`, the image block (`original="drive:<path in the folder>"`, which the glass does not link yet), `Typ: …`.

A manifest in the staging folder (the temp folder's `heim-glass/<repo>/<image folder>/manifest.json`) keeps each file's size and time: a run again sends only what is new or changed, and rewrites the document. Lines written by hand in the document are not kept across a run.

## Side effects and errors

Reads the folder; writes the thumbnails to the staging folder and R2, and the one document. One file that fails is listed and the run goes on; exit 1 when any failed, 2 when the folder or the storage Worker is missing.

## Not yet

- **Folders:** the tool writes a card per file. Variants of one part (a generator's, a photo's crops) are grouped afterwards into a folder per part, a `#### <ID>` per file and a `Valt:` line for the person's choice ([where-things-lie](../../../../../../ravens/where-things-lie.md), *A piece as a folder*); a run again writes the cards flat over that grouping, so a grouped gallery is not run again until the tool keeps its folders.
- **A link to the original:** the card opens nothing; the drive's file id is not read.
- **Where a picture is used:** the thread's third point; the sha in every image block is what will tie them together.
