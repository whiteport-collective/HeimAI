---
tool: resolve
used_by: [viska]
skills: [video-edit, media-export, motion-graphics, media-catalog, film-production, film-sourcing, film-assembly]
needs: "DaVinci Resolve Studio 21.1+ for the scripting API (the free version takes the start file only); Python 3.10+, ffmpeg and ffprobe; numpy, Pillow and OpenCV for measure, steady and stills; faster-whisper for measure hear"
packages:
  mac: [brew:ffmpeg-full!link, pip:numpy, pip:pillow, pip:opencv-python, venv:whisper:faster-whisper, venv:whisper:av<17]
  windows: [winget:Gyan.FFmpeg, pip:numpy, pip:pillow, pip:opencv-python, pip:faster-whisper, pip:av<17]
version: 0.3.0
copied_from: northwind-kommunikation agents/northwind/tools/resolve.md and tools/resolve/ (2026-11-20); rewritten in English as a contract, the notes moved to references/api-notes.md, the measurement scripts made one CLI, the reel scripts left for the event-reel template
---

# resolve

Drives DaVinci Resolve Studio from Python through its scripting API: one Resolve project per project, bins by recording, proxies, LUTs, the layered clip timelines, the media bank and stills renders; and gives the free version a start file it imports. What a good cut is lives in the skills ([video-edit](../../skills/video-edit/SKILL.md), [film-assembly](../../skills/film-assembly/SKILL.md)); how the API behaves, with what was tested, is in [api-notes](references/api-notes.md). No MCP server: Resolve's built-in one is not used.

**When:** material is catalogued and is to be cut, graded or delivered from Resolve. **Not for** a render ffmpeg does alone (reframing, a cleaned talk, subtitles: [ffmpeg](../ffmpeg/tool.md), [video-reframe](../video-reframe/tool.md)), nor for graphics ([hyperframes](../hyperframes/tool.md)).

## Commands

Every script takes the project folder on the client's media root, `<media>/projects/<project>/` ([storage](../../skills/media-ingest/references/storage.md)); the Resolve project has the folder's name. Resolve must be running with *Preferences > System > General > External scripting using: Local*; `--start` starts it. Every script's `--help` runs without Resolve.

```bash
T=agents/heim/tools/resolve      # in HeimAI-Dev: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/resolve
python $T/timeline_xml.py "<project>"                 # free version: FCP 7 XML start file, File > Import > Timeline
python $T/import_project.py "<project>" --fps 25      # the Resolve project: bins, metadata, colours, timelines
python $T/proxies.py "<project>" [--no-link]          # proxies beside each clip, linked in Resolve
python $T/looks.py "<project>" --map "*=warm" --preview [--apply] | --neutral   # a LUT per clip
python $T/clip_layers.py "<project>" [--render]       # raw, clean, moment, 9:16 per clip (resolve/clip-selection.json)
python $T/cut_list.py segments <stem>.words.json ...          # transcripts as text with rough times (no Resolve)
python $T/cut_list.py check <cut list> --project "<project>"   # a cut list against the transcripts (no Resolve)
python $T/cut_list.py lay "<project>" <cut list> [--start]    # the cut list as a new timeline: the radio cut
python $T/media_bank.py "<project>" [--render]        # media bank clips with keyframed 9:16 (resolve/media-bank-selection.json)
python $T/stills_resolve.py "<project>" <recording> --files <stem>,...   # JPEG stills with a measured balance
python $T/render_stills.py "<timeline>" "<out>=2400x1600:<name>-{nn}"    # one JPEG per image
python $T/measure.py level|hear|shake|beats <file> ...  # cut points, what is heard, shake, beats (no Resolve)
python $T/steady.py <clip> <out.mov> --start <s> --length <s>           # harder stabilization than Stabilize()
```

**The cut list** (`cut_list.py --help` has its keys) is the radio cut of [film-assembly](../../skills/film-assembly/SKILL.md) or a talk's highlights in [video-edit](../../skills/video-edit/SKILL.md): the pieces of speech in the order they are heard, each with its clip, in and out in seconds, the words it says and the beat it serves, the reorderings and the beats no quote covers. `check` refuses one where a word is cut through, a piece says other than what was said between its in and out, the same words are used twice, or a piece heard before what was said earlier is not listed as a reordering ([no-invented-claims](../../guardrails/no-invented-claims.md)); `lay` checks first, and never touches a timeline that exists (exit 4). `segments` prints the transcripts as text with rough times, a line per sentence or stretch of speech (`--pause`, default 0.7 s, and `--max-seconds`, default 30, end one), so a story is read without the word times: on the made-up film about a sixth of the characters of the `.words.json` files. Four workers share the cut: the [Story Selector](../../workers/story-selector/worker.md) picks the passages from the segments, the [Story Cutter](../../workers/story-cutter/worker.md) turns its selection into the cut list from the word times, the [Story Reviewer](../../workers/story-reviewer/worker.md) reviews the list against the script, and the [Resolve Editor](../../workers/resolve-editor/worker.md) lays it. Tests without Resolve: `python test_cut_list.py`, on the made-up film in `testdata/cut-list/` (two sittings of one interview, the answer keys `good.selection.json` and `good.cut-list.json`, a list `check` refuses, `assembled.cut-list.json`, and one it passes that a reviewer must not, `misread.cut-list.json`).

The frame rate comes from the client's settings (`--fps`); it is set on the project before the first timeline. The selection files' keys are in each script's `--help`. `common.py` holds what the scripts share, the hard rules among them.

## Output

| Script | Writes |
|---|---|
| `timeline_xml` | `<project>/resolve/<project>-start.xml` |
| `import_project`, `stills_resolve` | the Resolve project (bins, metadata, timelines), nothing on disk |
| `proxies` | `<stem>/<stem>.proxy.mov`, in the folder beside each clip |
| `looks` | `<project>/resolve/lut/<recording>/<stem>.cube`, `looks.json`, `--preview` a before-and-after JPEG; `--neutral` `<stem>/<stem>.cube` beside the clip |
| `clip_layers`, `media_bank` | timelines in Resolve, LUTs and `.drt` archives in the folder beside the clip; `--render` `<id>_<title>.mp4` and `_9x16.mp4` rendered locally (`--out`, default `~/Videos/heim-renders/<project>/<recording>/`), a row per file in `<project>/media-bank/media-bank.csv` with the render's path and its media bank name |
| `render_stills` | `<out>/<name>.jpg` per image |
| `cut_list` | `segments` prints the segments per transcript; `check` prints each problem; `lay` a new timeline in the Resolve project, the pieces in order on V1 and A1, a clip nested from its `<stem>-1-raw` layer when it has one; nothing on disk |
| `measure` | prints; `--json <file>` |
| `steady` | the ProRes file named |

Video is rendered locally and reaches the drive as a finished file: [exiftool](../exiftool/tool.md)'s guard makes each media bank file from its render (`exif_guard.py tag <render> --out <project>/media-bank/<file>`), with credit, client, title, keywords and no GPS, from the row in `media-bank.csv`. The Resolve scripts write no metadata into files.

## Rules the scripts enforce

- **No camera file is written, and nothing under `original/` except the folder beside a file** (`original/<person>-<camera>/<stem>/`, where [storage](../../skills/media-ingest/references/storage.md) puts what is made from a file): every write goes through `common.guard_write`, which refuses with exit 4 ([media-files-stand-still](../../guardrails/media-files-stand-still.md)).
- **No export is overwritten**: a render, a still or a start file whose name exists gets the next number (`-02`, `-03`); `steady` refuses an existing target.
- A timeline that exists is not touched without `--replace`, so what the person adjusted by hand in Resolve stays.

## Exit codes and errors

| Exit | Meaning |
|---|---|
| `0` | Done |
| `1` | A render or step failed; the line above says which |
| `2` | Bad arguments, a missing project folder or selection file |
| `3` | Resolve does not answer: not Studio, not running, or External scripting is not Local. In the free version `scriptapp("Resolve")` returns nothing |
| `4` | Refused: a write under `original/` outside the folder beside a file, or onto an existing file |

`the import failed` from `media_bank`: Resolve is rendering, or hung after a full disk; restart Resolve. `Media Offline` although the files exist: save, close and reopen the project by script ([api-notes](references/api-notes.md#pitfalls)).

## Auth, side effects, retries

- No account, no key and no network; the Studio licence is the person's own, activated in Resolve.
- Writes into Resolve's own database and LUT folder (`SetLUT` takes only LUTs there); `--apply` and the layer scripts copy LUTs into it.
- Safe to retry: imported files are skipped, existing timelines and proxies are kept, a new render gets a new number.

## Left for later

- **The reel scripts** (`reel.py`, `reel_build.py`, `reel_grafik.py`, `reel_render.py`, `reel_timeline.py`) come with the event-reel template, in a story of its own.
- **The lightbox chain** (`review_grade.py`, `review_resolve.py`, `stabilize.py`: graded review versions and the stabilization round for Viska Studio's batches) comes with the media jobs; until then, shake is measured with `measure.py shake` and `TimelineItem.Stabilize()` is called as in the notes.
- **Photo measurement** (`photo_measure.py`, `photo_compare.py`) does not drive Resolve; it goes with photo development (Lightcraft, later).
- **The ten timeline checks** of film-assembly become `timeline-check`, later.
- **Not carried:** `shoot_document.py` and its project template (a Resolve project per recording), replaced by one Resolve project per project; the template's bins are named in Swedish inside Resolve's binary project format.

Tried on 2026-11-20 on a fixture project made with ffmpeg: every script compiles and prints its help; `timeline_xml`, `looks`, `proxies --no-link`, `measure` and `steady` ran, and the guard refused a write in a camera folder, onto a camera file and into a folder with no camera file beside it, and allowed the folder beside a file. The scripts that need Resolve were not run in Heim; the calls are those tested in Resolve Studio 21.1 before the port.
