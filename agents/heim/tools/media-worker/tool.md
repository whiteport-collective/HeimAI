---
tool: media-worker
used_by: [viska]
skills: [media-ingest, media-catalog, video-edit]
tools: [heim/media-copy, heim/transcribe, heim/video-reframe]
needs: "Python 3.10+ (standard library), ffmpeg and ffprobe, Heim's transcribe tool (faster-whisper) and video-reframe tool (its encoders.py) beside this one"
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/tools/media-worker.md, worker.py, card_watch.py, clip_batch.py (2026-11-20); English commands, keys and folders, the media root as an argument, cuts from a list instead of the studio's queue, a new cut never moves an old one
---

# media-worker

The long media jobs, without AI and without a server: transcripts and proxies for every clip at ingest, a cleaned version of chosen speech clips, cuts as their own files, and a job queue that a computer which is always on runs every few minutes. A card watcher copies each connected card into the project's inbox on any computer. The cloud drive is the queue between computers.

```
camera -> card_watch.py (any computer) -> <media>/projects/<project>/inbox/<person>/
                                              |  Viska sorts it (media-ingest, media-copy)
          <media>/projects/<project>/<date>-<place>/original/<person>-<camera>/<clip>.MP4
                                              |  worker.py batch / run
          <clip>/<clip>.srt, .words.json, .proxy.mov · <clip>-cleaned.mp4 (chosen clips) · <clip>.cut-N.mp4 · log.md
```

**When:** right after material is copied (`batch`), when a clip is chosen for delivery and has speech (`clean`), when the person has chosen parts of clips (`cuts`), and on a computer left running (`run`). **Not for** the cut of a film (Resolve, [film-assembly](../../skills/film-assembly/SKILL.md)) or reframing ([video-reframe](../video-reframe/tool.md)).

## Commands

```bash
T=agents/heim/tools/media-worker          # in HeimAI-Dev until release: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/media-worker
python $T/worker.py batch "<media>/projects/<project>/<date>-<place>" [--lang sv|en|auto]   # at ingest
python $T/worker.py clean "<clip>" [--lang sv|en] [--out <folder>] [--words <words.json>] [--no-render]
python $T/worker.py check "<clip folder>/<clip>-cleaned.mp4" "<clip folder>/<clip>.words.json"
python $T/worker.py cuts cuts.json [--yes]
python $T/worker.py status --media "<media root>"
python $T/worker.py run --media "<media root>" [--once] [--every 300] [--lang sv]
python $T/card_watch.py --inbox "<media>/projects/<project>/inbox" --person <person> [--once]
python $T/card_watch.py --list
```

The media root is the client's drive as this computer sees it (the client's settings name the drive; [storage](../../skills/media-ingest/references/storage.md)). `--lang` is the language spoken, passed to [transcribe](../transcribe/tool.md); cleaning knows the hesitations and filler words of Swedish and English.

- **batch** transcribes every original clip under the folder, with word times, and makes a proxy for each: `<clip>/<clip>.proxy.mov`, 1080 high with the aspect kept, H.264 on the graphics chip when there is one, a keyframe every twelfth frame. What exists is skipped. Editing and playback run on the proxy, grading and export on the original.
- **clean** makes the cleaned version of one chosen clip with speech: hesitations of any length, pure filler words, the same word twice within 0.3 s, and pauses over 0.6 s are taken out, with 0.15 s of air at each joint, joints on whole frames. Words that often carry meaning stay. Whisper often does not write hesitations at all; they then go as pauses. Writes, in the clip's folder:
  - `<clip>-cleaned.mp4`: one continuous clip in the original's resolution and frame rate (HEVC 10-bit, about 50 Mbit/s), so it is graded like the original;
  - `-cleaned.csv`: the time map, each kept and cut piece with times in the raw clip and in the cleaned one (`kind, start_raw, end_raw, start_cleaned, end_cleaned, word, reason`);
  - `-cleaned.srt`: subtitles at the cleaned times;
  - `-cleaned.xml`: the same cut as an FCP 7 timeline against the raw clip, with a marker at each joint, for whoever wants to pull a joint open (Resolve: File > Import > Timeline).
- **check** transcribes the cleaned version again, compares it word by word with what should remain, measures the level at each joint (loud on both sides means the joint is in speech), and lists the cut words. Run it on every cleaned version before it is handed over, and look at it in Resolve.
- **cuts** cuts parts of clips into their own files, `<clip>/<clip>.cut-<n>.mp4` (H.264, the clip's sound), from a list; `off: true` skips a cut. **An existing cut is never overwritten or moved:** the new one gets the next version, `<clip>.cut-<n>.v2.mp4`. A dry run without `--yes`.

```json
[{"clip": "<path to the original or a graded version>", "cuts": [{"in": 7.75, "out": 13.75}, {"in": 20, "out": 26.5}]}]
```

- **run** goes through every recording under `<media>/projects/*/`: each clip without a transcript is transcribed, and each job file `<project>/jobs/<name>.clean` (one line: the clip's path under the project, for example `2026-10-22-harbour/original/anna-lumix-s9/P1000400.MP4`) cleans that clip; the job file then moves to `jobs/done/`. Each finished job is a line in the project's `log.md`, from `media-worker`.
- **card_watch** copies every card connected after it starts (a drive with `DCIM/` at its root, or Sony's `PRIVATE/M4ROOT/`) into `<inbox>/<person>/` through [media-copy](../media-copy/tool.md), and shows a notice when done. Format the card in the camera only after the notice says everything is copied and the drive has synced. Without `--inbox` and `--person`, it reads `~/.heimai/media.json` (`{"person": "<person>", "inbox": "<media>/projects/<project>/inbox"}`); change project by changing the line.

## On a computer that is always on

1. The programs, and a first transcription of a short clip, so the model is downloaded.
2. No sleep while on power.
3. A task that starts the worker (and, if wanted, the card watcher) at login. Show the command and get the person's yes first:

```powershell
schtasks /Create /TN "Heim media-worker" /SC ONLOGON /RL LIMITED /TR "pythonw <heim>\agents\heim\tools\media-worker\worker.py run --media <media root>"
```

On a Mac, a LaunchAgent with the same command.

## Output

Files only in the folder beside each clip, the project's `jobs/` and `log.md`, and (card_watch) the inbox and `~/.heimai/card_watch.log`. `clean` and `check` print a JSON summary (`clip, kept, cut, seconds_cut, csv, xml, mp4`; `words_expected, words_heard, similarity, words_missing, joints, joints_in_speech, words_cut`). Every file a job writes goes through a `.part` file and is renamed when done; the file's `comment` says which computer made it.

## Errors

| Exit | Meaning |
|---|---|
| 0 | Done, or a dry run |
| 2 | Bad arguments, or a file or folder is missing |
| 4 | A job failed (a transcript, a proxy or a cut); the message says which |

In `run`, a failing cleaning job stays in `jobs/` and is tried again next round.

## Auth, side effects, retries

- No network after the transcription model is downloaded, no keys.
- Originals are never touched; everything is written beside them, in the clip's own folder.
- **Safe to retry:** what exists is skipped (a transcript, a proxy), an unfinished file is redone next round, a finished job is never redone, and a new cut never replaces an old one.

## Tried on

The fixture card (2026-11-20) after media-copy, plus a 16-second clip with synthetic speech: `batch --lang en` wrote `.srt`, `.words.json` and `.proxy.mov` for all three clips; `clean` cut a 2.1 s pause and a hesitation (16.6 s to 9.1 s, HEVC, with the CSV, SRT and XML); `check` found both joints outside speech; `cuts` made two cuts, and a second run wrote `.v2` beside them with the first file unchanged; a `.clean` job ran in `run --once`, moved to `jobs/done/` and wrote a line in `log.md`. `card_watch` was compiled and listed cards; no real card was connected.

## Not yet

- Stabilizing shaky clips and grading the review versions are done in Resolve; they come with the [Resolve tool](../resolve/tool.md).
- Waking Viska when an inbox has stood still a while, so sorting happens without anyone at the computer.
