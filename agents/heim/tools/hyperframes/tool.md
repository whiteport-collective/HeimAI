---
tool: hyperframes
used_by: [viska]
skills: [motion-graphics, film-assembly]
needs: Node 22+ (npx), ffmpeg and ffprobe, Python 3.10+; Chrome headless shell is fetched by HyperFrames the first time
packages:
  mac: [brew:ffmpeg-full!link]
  windows: [winget:Gyan.FFmpeg]
version: 0.1.0
copied_from: northwind-kommunikation agents/northwind/tools/hyperframes.md and tools/hyperframes/film.py (2026-11-20); film.json keys in English, the templates read from agents/heim/templates/, a dry run added
---

# hyperframes

Renders motion graphics written as HTML and GSAP to video with [HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, Apache 2.0): it steps a paused GSAP timeline frame by frame in Chrome, so every render is the same. Viska never writes the page by hand: `film.py` builds it from a template in `agents/heim/templates/` (today [spoken-word](../../templates/spoken-word/template.md)) and the client's `brand/design-system/` (`tokens.css` and `film.css`). What good graphics are is the skill [motion-graphics](../../skills/motion-graphics/SKILL.md).

**When:** words, numbers, a sender or an end over a reel, a talk or an interview, or a graphics layer with alpha to lay in Resolve. **Not for** titles Resolve does well on its own timeline, nor a headline burned into a social clip ([ffmpeg](../ffmpeg/tool.md)).

## Setup

Nothing is installed globally: the CLI runs with `npx` and a pinned version. No MCP server, and HyperFrames' own skills are not installed (they write into the agent's global skill folder; the craft is in motion-graphics, and `film.py` needs no `init`). Turn telemetry and the skill install off in every shell:

```bash
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_SKIP_SKILLS=1
npx -y hyperframes@0.8.196 doctor          # Node, ffmpeg, Chrome; whisper, Kokoro and Docker are not needed
```

## Commands

```bash
H=agents/heim/tools/hyperframes      # in HeimAI-Dev: heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/hyperframes
python $H/film.py build "<clip>/film.json" "<work>/film" --dry      # check the transcript, numbers and brand; write nothing
python $H/film.py build "<clip>/film.json" "<work>/film"            # the HyperFrames folder (outside the repo)
cd "<work>/film"
npx -y hyperframes@0.8.196 check --json 2>/dev/null                 # lint, run, layout, motion, contrast (stdout is JSON)
npx -y hyperframes@0.8.196 snapshot --at 0.5,1.2,6,9.2,13           # PNGs and a sheet in .hyperframes/artifacts/snapshots/
npx -y hyperframes@0.8.196 render --fps 25 --quality looks --output renders/<name>.mp4
python $H/film.py sheet renders/<name>.mp4 <name>-sheet.jpg          # contact sheet, one frame a second with its real time
```

- `film.json`'s keys are in the template's `template.md`. The frame rate is the plate's, from the client's settings.
- **A graphics layer for Resolve:** `build ... --overlay` leaves the plate out with a transparent background (the end's ground still covers). Render `--format mov` (ProRes 4444 with real alpha, the first choice for Resolve), `--format webm` (VP9 with alpha; ffmpeg reads the alpha only with `-c:v libvpx-vp9` before `-i`) or `--format png-sequence` (RGBA images, safest when a program does not read alpha in video). All three laid on the plate with ffmpeg `overlay=format=auto` gave the same picture as the film rendered with the plate.
- **Preview for the person:** `npx -y hyperframes@0.8.196 preview --background --port 3017`, then `http://localhost:3017/#project/<folder>`; stop with `preview --stop`. Changes made there land in the work folder's `index.html` and are carried back to `film.json` or the template by hand.

## Output

`build` writes `<work>/index.html` (the client's CSS inlined), `hyperframes.json` and `assets/` (the plate, the end's photo and logo, copied), and prints how many words go on screen and when the end comes. `sheet` writes the JPEG named. Renders go where `--output` says: pick a new name per version, never one that exists ([media-files-stand-still](../../guardrails/media-files-stand-still.md)). The sound follows from the plate (`data-has-audio`).

## Errors

| Exit or message | Meaning |
|---|---|
| `0` | Built, or the dry run passed |
| `1`, `The phrase "..." is not in the transcript` | A `word`, `line` or `then` is not said verbatim; the graphics show only what is said |
| `1`, `The number N ... is not spoken and not listed under "proven"` | A number nobody said and no source proves ([no-invented-claims](../../guardrails/no-invented-claims.md)) |
| `2` | A missing film.json, template, plate, photo, `tokens.css` or `film.css`, or `film.css` lacks a role |
| `4` | Refused: the work folder or sheet is under `original/` |

## Side effects and retries

- `build` overwrites its own work folder, so run it again after any change to `film.json`; it never writes beside the film's sources.
- `npx` fetches HyperFrames the first time, and HyperFrames fetches Chrome's headless shell into `~/.cache/puppeteer`; GSAP comes from jsDelivr at a pinned version (3.14.2, GreenSock's free licence), so the first render needs the network. No keys.
- A 15 s render at 1080x1920 takes about a minute on a laptop with integrated graphics, about twice that with two renders at once; run it in the background.

## Pitfalls (HyperFrames 0.8)

- **The timeline is global.** Every GSAP time in a page counts from the film's start, also for elements inside a `.clip` with `data-start`.
- **Do not animate letter spacing, `width`, `left` and the like** (`gsap_non_transform_motion`): they stutter when frames are stepped. Animate `x`, `y`, `scale`, `opacity` and `clip-path`, and give `clip-path` the same units at start and end.
- **Fonts in linked CSS files are not found**: HyperFrames embeds only fonts in the page's own `<style>`, which is why `film.py` inlines the client's CSS. Look at a cropped frame of the finished film, not only at `snapshot`.
- Fonts that are not built in need `@font-face` with a file in the client's `film.css`; a `local()` that is not on the computer falls back silently.
- `nested_structure_needs_subcomposition` is a warning for editing in HyperFrames Studio, not a fault in the film.
- ffmpeg on Windows has no fontconfig: `drawtext` needs `fontfile=`, which is why `sheet` looks up a system font.

## Open questions

- Importing the ProRes 4444 overlay in Resolve (V2 over the plate, Alpha Mode: Straight) is expected to work and is not yet tried; write the result here the first time.

Tried on 2026-11-20 on a fixture (a 6 s 1080x1920 test plate, a hand-written word list, a neutral design system): the dry run passed, a phrase not in the transcript and an unproven number each stopped the build, and `render --quality draft` made the 6 s film in about 50 s after `npx` fetched HyperFrames 0.8.196 in about 30 s.
