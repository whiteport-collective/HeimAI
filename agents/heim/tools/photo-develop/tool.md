---
tool: photo-develop
used_by: [viska]
skills: [media-ingest, media-catalog]
needs: "Python 3.10+, exiftool; numpy, rawpy, Pillow and opencv-python (python -m pip install numpy rawpy pillow opencv-python; pillow-heif for HEIC); Adobe DNG Converter for raw_dng (winget install Adobe.DNGConverter, or brew install --cask adobe-dng-converter)"
packages:
  mac: [brew:exiftool, pip:numpy, pip:rawpy, pip:pillow, pip:opencv-python, cask:adobe-dng-converter]
  windows: [winget:OliverBetz.ExifTool, pip:numpy, pip:rawpy, pip:pillow, pip:opencv-python, winget:Adobe.DNGConverter]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/tools/media-worker/raw_dng.py, raw_previews.py, panasonic_lens.py, sortera.py (2026-11-20); English, the light measurement and the project mood table left out, metadata written before a preview is put in place
---

# photo-develop

From RAW to something a person can judge, without AI: a DNG with the camera's colour profile, our own previews developed from the sensor data, the camera's own lens correction, and a cull that proposes the obvious misses before anything is developed. Every file is made in the folder beside its original ([storage](../../skills/media-ingest/references/storage.md)); the original is never touched. The chain these steps belong to, and the rules for developing, are [photo-development](../../skills/media-catalog/references/photo-development.md).

**When:** at ingest (DNGs), before cataloguing (the cull, then the previews), and again with `--replace` after the rules change. **Not for** final delivery files (media-export) or masks per part of a photo (the Lightcraft tool, later).

## Commands

```bash
T=agents/heim/tools/photo-develop          # in HeimAI-Dev until release: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/photo-develop
python $T/raw_dng.py "<recording or camera folder>" [...] [--replace]
python $T/cull.py "<media>/projects/<project>/<date>-<place>" [...] [--write]
python $T/raw_previews.py "<recording or camera folder>" [...] [--workers 8] [--full] [--replace]
python $T/panasonic_lens.py "<file.RW2>"
```

- **raw_dng** makes `<photo>/<photo>.dng` of every RAW original that is not DNG (Sony ARW, Panasonic RW2, Nikon NEF, Canon CR3 …), with the camera's Adobe Standard profile embedded (Adobe DNG Converter, lossless, no preview inside), and keeps `dng.csv` in each camera folder (`original, dng, mb`). A developer without colour matrices for the camera's own format then gets the camera's colour as Lightroom shows it. About 1.6 to 4 s per photo.
- **cull** measures each photo on the camera's embedded preview (under a second per photo) and proposes for rejection: black, blown (over 60 % white), blurred (the sharpest of 8 x 8 tiles under a fifth of the recording's median), and in a series taken within 2 s that is nearly identical, all but the sharpest. It writes `cull.csv` and the contact sheet `cull-proposals.jpg` in the recording; Viska looks at the sheet, since a blurred background can be meant, and then runs `--write`, which puts `proposal: reject` and `reason: Cull: …` into `contents.csv` where the proposal is empty. A photo Viska keeps against the measure gets an empty proposal and a reason starting `kept after review` in `cull.csv`, which stays when the cull runs again.
- **raw_previews** develops `<photo>/<photo>.jpg` from every RAW (and corrects JPEG or HEIC that have no RAW beside them) on every core: half resolution (`--full` for full), exposure per photo (at least the camera's own brightness, the bright parts towards 150 of 255, highlights protected), the camera's white balance when it was on Auto and halfway towards neutral when it was locked, Panasonic's lens correction, and a finish (midtones, a soft S-curve, a little colour). The camera's metadata goes in before the file is put in place. It keeps `previews.csv` in each camera folder (`file, source, preview, done, seconds, date`).
- **panasonic_lens** is the module raw_previews uses; run alone it prints a file's correction words. Panasonic stores its distortion correction in tag 0x0119 of the RW2 file, which LibRaw ignores; applied, the preview matches the camera's JPEG within a pixel.

## What it does and refuses

- Writes only into the folder beside each original (`<photo>/`) and the CSV files named above; never into the original, never in `export/`, `delivery/` or `media-bank/`.
- **Nothing is overwritten:** without `--replace` an existing DNG or preview is skipped; with it, a previous preview is kept as `<photo>.v<N>.jpg` (DNGs, which come out the same each time, are replaced).
- A photo that fails is reported and does not stop the others.

## Output

Progress per 25 photos and a summary line (`Done: N previews in S s …, E errors`). The CSV files are the record of what was done per photo.

## Errors

| Exit | Meaning |
|---|---|
| 0 | Done |
| 2 | Bad arguments, a missing folder, or a program or package missing (the install command is printed) |
| 4 | Some photos got no DNG or no preview; they are listed |

## Auth, side effects, retries

- No network, no keys. Runs on the processor on every core; there is no graphics path for RAW that a script can steer.
- **Safe to retry:** what exists is skipped, an unfinished `.part.jpg` is replaced. Work locally and copy the result to the drive: exiftool writing file by file over a cloud drive is far slower than the developing.

## Tried on

The fixture card (2026-11-20, four JPEGs from a fictional Lumix S9): four previews with the camera's metadata copied in, and `--replace` keeping the first as `.v1.jpg`. Six synthetic photos for the cull: a black one, a blurred one and the softer of two nearly identical frames 1 s apart proposed, and `--write` putting three rejections in `contents.csv`. A Sony ZV-E10 ARW: a DNG in 4 s, and a preview with its locked white balance drawn halfway to neutral and +1.9 stops (`panasonic_lens` correctly found no correction in it). No RW2 file was at hand, so the lens correction was compiled but not run on a Panasonic photo here.

## Not yet

- **Lightcraft** with the `autocorrect-temp` rules, the camera profiles and masks per part of a photo comes later as its own tool; until then raw_previews is the preview path.
- A light measurement per group of photos (a recipe per light, the recording's mood) is not copied; a dark room is lifted by the exposure rule only.
