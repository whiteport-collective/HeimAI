---
tool: exiftool
used_by: [viska]
skills: [media-ingest, media-catalog, media-export, film-sourcing]
needs: "ExifTool (winget install --id OliverBetz.ExifTool -e, or brew install exiftool; check with exiftool -ver), Python 3.10+ for the guard"
packages:
  mac: [brew:exiftool]
  windows: [winget:OliverBetz.ExifTool]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/tools/exiftool.md (2026-11-20); the guard script exif_guard.py is new
---

# exiftool

Reads and writes metadata in photos and video (time, camera, lens, place, credit, copyright) with ExifTool, through a guard script that refuses the writes that would break a project. The rule it enforces is [media-files-stand-still](../../guardrails/media-files-stand-still.md): originals are never written, and a finished file is never rewritten.

**When:** reading time and camera of new material ([media-ingest](../../skills/media-ingest/SKILL.md)), credit, client, description and keywords on an export ([media-export](../../skills/media-export/SKILL.md)), and taking GPS out of what is published. **Not for** sorting by time (that is [media-copy](../media-copy/tool.md)) or correcting a camera's clock: clock drift between cameras is written in the recording's notes and handled in the editing program; the time in the originals is never changed.

## Commands

```bash
T=agents/heim/tools/exiftool          # in HeimAI-Dev until release: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/exiftool
python $T/exif_guard.py read "<file or folder>" [--json]
python $T/exif_guard.py check "<path>"
python $T/exif_guard.py tag "<work>/<file>" --out "<media>/projects/<project>/export/<channel>/<name>" \
  --credit "<photographer>" --client "<client>" [--year 2026] [--title "<text>"] [--description "<text>"] [--keywords "a, b"] \
  [--source "<recording>/<original>"] [--strip-gps] [--from-original "<original>"] [--yes]
python $T/exif_guard.py tag "<work>/<file>" --in-place --credit "<photographer>" [--yes]
python $T/exif_guard.py preview "<raw file or folder>" "<work folder>" [--yes]
```

- **read** prints time, camera, lens, credit, copyright, description and GPS per file; `--json` gives every field, grouped (`exiftool -json -a -G1`).
- **check** says whether a write to a path is allowed, and why not.
- **tag** writes:
  - the credit into `Artist`, XMP `Creator` and XMP `Credit`;
  - the client as copyright holder, `© <year> <client>`, into `Copyright` and XMP `Rights`;
  - a title into XMP `Title`, a description into XMP `Description` and `ImageDescription`, keywords into XMP `Subject`, and where the file comes from (the recording and the original's name) into XMP `Source`;
  - with `--strip-gps`, removes every GPS field (EXIF, XMP and the QuickTime location in video);
  - with `--from-original`, first copies all metadata from the original (only read), for a file that lost it in ffmpeg.
- **`--out` makes a fresh export:** ExifTool writes a new file with the metadata from the rendered file in the work folder. **`--in-place`** changes a file itself, and only in a work folder.
- **preview** writes the JPEG that a RAW file carries inside to `<work folder>/<name>.jpg`, enough to see what a photo shows without developing it.
- **Without `--yes`** every write only shows what it would write.

For anything the guard does not cover, plain ExifTool reads freely: `exiftool -json -q -r -DateTimeOriginal -CreateDate -Model -LensModel -FileType "<folder>"`, or `exiftool -a -G1 "<file>"` for everything about one file. Write only through the guard.

## What it refuses

| Write | Refused because |
|---|---|
| Any path under a folder named `original/`, the folder beside each file included | Originals are never written: no metadata, no rename, no conversion in place. Metadata goes into the exports |
| `--in-place` on a file that exists in `export/`, `delivery/` or `media-bank/` | A finished file is never rewritten. Make a new file with `--out` and the next version number |
| `--out` onto any file that exists | It never overwrites |
| `preview` into a folder under `original/` | Previews go to a work folder |

## Output

What it would write (or writes), one argument per line, then ExifTool's own line (`1 image files created`). Text goes to ExifTool through an argument file in UTF-8, so names with accents arrive whole also from PowerShell on Windows (a plain command line there turns them into Latin-1).

## Errors

| Exit | Meaning |
|---|---|
| 0 | Done, a dry run, or `check` allows the write |
| 2 | Bad arguments, a missing file, or ExifTool is not installed (the install command is printed) |
| 3 | Refused by the guard, with the reason |
| 4 | ExifTool failed; its message is printed |

## Auth, side effects, retries

- No network and no keys.
- `--out` writes one new file; `--in-place` rewrites the work file (no `_original` copy is left, since only work files are changed in place). `read` and `check` write nothing.
- **Safe to retry:** a refused or failed write changes nothing. A second `--out` to the same name is refused, so an export is never tagged twice by accident.

## Tried on

The fixture card (2026-11-20), after media-copy put it in `2026-11-18-harbour/original/anna-lumix-s9/`: a write to an original refused (exit 3); a JPEG rendered to a work folder with the original's GPS, tagged into `export/web/` with credit `Anna Ångström`, client `Example Client AB`, description, keywords and `--strip-gps`, read back with `exiftool -a -G1`: credit, rights and keywords present, no GPS field left; the same export in place, and `--out` onto it, refused (exit 3); an existing file in `delivery/video/` refused; an MP4 re-encoded by ffmpeg tagged into `export/` with `--from-original` (make and model back, the original's XMP GPS removed), the original's sha256 unchanged.
