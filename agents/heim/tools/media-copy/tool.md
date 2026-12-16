---
tool: media-copy
used_by: [viska]
skills: [media-ingest]
needs: Python 3.10+ (standard library); exiftool for times and cameras (without it, the files' modification times)
packages:
  mac: [brew:exiftool]
  windows: [winget:OliverBetz.ExifTool]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/tools/media-copy.md and media-copy/media_copy.py (2026-11-20); English commands and columns, --yes for --apply, --move refused against a card, the camera menus to references/cameras.md
---

# media-copy

Reads a memory card or an inbox, recognizes the cameras against the gear in people's soul files, checks the cameras' metadata, and copies media into `<date>-<place>/original/<person>-<camera>/` under a project's media folder, checked with sha256 and without overwriting anything. The layout is [storage](../../skills/media-ingest/references/storage.md); the rule behind it is [media-files-stand-still](../../guardrails/media-files-stand-still.md).

**When:** a card or camera is connected, an inbox has new files, or a file landed in the wrong recording. **Not for** exports and deliveries (they are new files written by the tools that make them), nor for uploading from a computer with little space to a cloud drive (see *Not yet*).

## Commands

```bash
T=agents/heim/tools/media-copy          # in HeimAI-Dev until release: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/media-copy
python $T/media_copy.py scan "<card>"                                  # what is on it, cameras, sessions
python $T/media_copy.py cameras "<card>" --gear "<soul files>/users/<user>/user.md" [...]
python $T/media_copy.py check "<card>" [--photographer "<name>"]
python $T/media_copy.py register "<soul files>/users/<user>/user.md" --serial <no> --make Panasonic --model DC-S9 --person <person> --name lumix-s9
python $T/media_copy.py space "<card>" [--work <work folder>]
python $T/media_copy.py sort "<card>" "<media>/projects/<project>" <date>-<place> --gear <user.md> [...] [--from "2026-10-22 11:30"] [--to "2026-10-22 15:00"] [--yes]
python $T/media_copy.py copy "<source>" "<media>/projects/<project>/<date>-<place>/original/<person>-<camera>" [--from ...] [--to ...] [--model <model>] [--serial <no>] [--move] [--yes]
```

- **scan** prints the count per type, the cameras, and the sessions: one line per continuous period, a new line after more than 45 minutes without a file. The sessions are the basis for splitting a day into places.
- **cameras** shows each camera in the source (make, model, serial, file count, time span) and whose it is by the gear table, or `UNKNOWN`.
- **check** shows each camera's photographer, copyright, owner, serial, time zone, clock, locked white balance, Photo Style and video bit depth, and what to set in the camera. Where it is set: [references/cameras.md](references/cameras.md).
- **register** adds or updates a camera in the person's `user.md`, in the table under `## GEAR` (`| serial | make | model | person | camera | checked | notes |`), created if missing. The rest of the file is not touched. A phone is registered without a serial and recognized by model.
- **space** compares the material's size times three plus 20 GB with the free space in Google Drive for desktop's cache and in the work folder (`--work` or `HEIM_WORK`): `mode: direct` (copy into the media folder and work there, offline) or `mode: external` (work in the work folder, upload each finished step). The cache must be on NTFS on Windows, so an exFAT disk can only be a work folder.
- **sort** copies each known camera within the time window to `<project>/<date>-<place>/original/<person>-<camera>/`. Unknown cameras are skipped.
- **copy** copies into one folder; `--model` or `--serial` picks one camera when several share an inbox.
- **Without `--yes` every copy is a dry run:** what is copied, what is already there, what collides.

## What it does and refuses

- Each file is copied to `<name>.part`, checked against the source's sha256, then renamed. A stopped run leaves only `.part` files, which may be removed; run it again.
- **Already there with the same content:** skipped, so the same card can be run any number of times.
- **A collision** (same name, other content, or two files with the same name in the source) is never copied. The run ends with exit code 2 and lists them; the agent asks the person. The script never guesses and never overwrites.
- **`--move`** moves from an **inbox**: on the same drive the file is renamed; otherwise it is copied, checked and removed from the inbox. A file already there with the same content is removed from the inbox. **Refused against a memory card** (exit code 6): a card is copied, never moved.
- Without `--move` it only reads the source and never removes anything there.
- **Correcting a file in the wrong place:** move it with `copy --move` and a time window or camera that picks just those files, from the wrong folder to the right one. The move is logged in the new recording's `ingest.csv`. Say so if a Resolve document already uses the file: it must be relinked.

## Output

One row per copied file in `<recording>/ingest.csv`: `when, action, file, source, taken, camera, bytes, sha256` (the file path relative to the recording). The checksums are used again when the folder is archived.

## Errors

| Exit | Meaning |
|---|---|
| 0 | Done, or a dry run without collisions |
| 1 | A copy did not match its source; nothing more was copied |
| 2 | Collisions (listed), or bad arguments, or the source is missing |
| 3 | A camera is in nobody's gear (`cameras`, `sort`) |
| 4 | The camera's metadata needs setting (`check`) |
| 5 | Not enough room for either way of working (`space`) |
| 6 | `--move` against a memory card |

## Auth, side effects, retries

- No network and no keys. The cloud drive is reached as a folder on the computer.
- Writes only into the target folder, the recording's `ingest.csv`, and (`register`) the named `user.md`. With `--move` it removes files from the inbox after the checked copy.
- **Safe to retry:** a finished file is skipped, a `.part` file is replaced. A run against the same card adds no rows.

## Cards

`<card>` is the card's root: `E:/` (or another letter) on Windows, `/Volumes/<card name>` on a Mac. Sony video lies in `PRIVATE/M4ROOT/CLIP/`; the camera's thumbnails (`THMBNL/`) and proxy clips (`SUB/`) are skipped. More in [references/cameras.md](references/cameras.md).

## Tried on

A fixture card made with ffmpeg and exiftool (four JPEGs and two MP4s, one camera, 2026-11-20): `scan`, `cameras` (exit 3, then 0 after `register`), `check` (exit 4: no artist, copyright or time zone), `sort` dry run, `sort --yes` into `2026-11-18-harbour/original/anna-lumix-s9/` with matching sha256, a second run skipping all six, a changed file under the same name refused as a collision (exit 2, the copy untouched), and `--move` against the card refused (exit 6).

## Not yet

- **Uploading from a computer with little space** (copy one file at a time, wait for the drive's upload, then release the local copy): the copy this tool was ported from has a macOS script for it, left out here; it belongs in [cloud-storage](../cloud-storage/tool.md) when it is needed.
- The work folder per computer is to come from the computer's settings (`machine`) instead of `--work` or `HEIM_WORK`.
