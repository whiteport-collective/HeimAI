---
tool: ffmpeg
used_by: [viska]
needs: ffmpeg and ffprobe (winget install --id Gyan.FFmpeg -e; on a Mac brew install ffmpeg-full && brew link --force ffmpeg-full, since Homebrew's ffmpeg has no drawtext, subtitles or ass)
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
---

# ffmpeg

Reads, converts, cuts and finishes video, audio and images with ffmpeg and ffprobe. The recipes Viska uses most; ported from her Northwind copy and rewritten in English, with what the the beach clips needed added (2026-11-15): subtitles and a headline burned in, loudness, and finding shot changes. Reframing to 9:16 or 4:5 is its own tool, [video-reframe](../video-reframe/tool.md).

## Rules

- Read from the original or an export of the editing program; write to a work folder or `export/`. Never write under `original/` ([media-files-stand-still](../../guardrails/media-files-stand-still.md)).
- Never `-y` onto a file that already exists in `export/` without the person's yes. In a work folder `-y` is fine.
- ffmpeg drops metadata; copy it back afterwards when it matters.
- On Windows, run recipes with filter strings from Git Bash, or pass paths relative to the working folder: PowerShell mangles the quoting, and `subtitles=` and `drawtext=` need `:` escaped in paths (`C\:/Windows/Fonts/arial.ttf`).

## Read

```bash
ffprobe -v error -print_format json -show_format -show_streams "<file>"
```

## Cut and convert

```bash
# A stretch without re-encoding (fast; cuts on the nearest keyframe)
ffmpeg -ss <start> -to <end> -i "<in>" -c copy "<out>"

# Web: H.264, at most 1920 wide, fast start
ffmpeg -i "<in>" -vf "scale='min(1920,iw)':-2" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "<out>.mp4"

# Audio for speech recognition: mono 16 kHz
ffmpeg -i "<in>" -vn -ac 1 -ar 16000 "<out>.wav"

# A still
ffmpeg -ss <time> -i "<in>" -frames:v 1 -q:v 2 "<out>.jpg"

# A silent video header loop
ffmpeg -ss <start> -t <seconds> -i "<in>" -an -vf "scale=1920:-2" -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -movflags +faststart "<out>.mp4"
```

Images: ffmpeg reads JPEG, PNG and TIFF, not RAW. `-vf "scale='min(2400,iw)':-2" -q:v 3` for web JPEG, `-quality 82` for WebP.

## Finish a social clip: headline, subtitles, loudness

From a reframed clip ([video-reframe](../video-reframe/tool.md)) and its `.srt` ([transcribe](../transcribe/tool.md)), run in the clip's work folder so the paths stay relative. The headline is read from a file, so colons and quotes need no escaping.

```bash
printf 'The headline' > headline.txt
ffmpeg -i 4x5/seg00-clip.mp4 \
  -vf "drawbox=x=0:y=0:w=iw:h=170:color=black@0.55:t=fill,\
drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':textfile='headline.txt':x=(w-tw)/2:y=62:fontsize=58:fontcolor=white,\
subtitles='srt/seg00-clip.srt':force_style='FontName=Arial,FontSize=15,Bold=1,BorderStyle=1,Outline=2,Shadow=0,MarginV=40,Alignment=2'" \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart \
  rough/clip-4x5.mp4
```

- The look (colours, font, the band) comes from the client's `brand/design-system/`; the above is a neutral rough cut. The headline says only what the clip says ([no-invented-claims](../../guardrails/no-invented-claims.md)).
- **Loudness:** one pass of `loudnorm` lands about 1.5 LU low (−17.5 for −16, 2026-11-15). For a delivery, two passes: run `-af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -` first and feed the measured values back as `measured_I`, `measured_TP`, `measured_LRA`, `measured_thresh`, `offset` with `linear=true`.

## Check

```bash
# A contact sheet, a frame every 2.5 s: cuts, order, the end
ffmpeg -i film.mp4 -vf "fps=1/2.5,scale=180:-1,tile=13x2" -frames:v 1 contact.jpg
# Loudness (LUFS) and peaks
ffmpeg -i film.mp4 -af ebur128=framelog=quiet -f null -
```

Look at the file, not a screen recording: frames from the file are sharper and cheaper. Smoothness of motion does not show in stills; the person judges it.

## Find shot changes

```bash
# A frame every 2 s with its time from the stretch's start, to read where it changes shot
ffmpeg -ss <start> -t <seconds> -i "<in>" -vf "fps=1/2,scale=240:-1,drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=8x4" -frames:v 1 shots.jpg
```

Scene detection (`select='gt(scene,0.3)'`) finds hard cuts only. **Found 2026-11-15:** a filmed talk that dissolves between the speaker and the slides scored at most 0.012, so nothing was found; read the sheet instead.
