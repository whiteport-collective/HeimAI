---
tool: cutout
used_by: [viska]
skills: [motion-graphics, social-create]
needs: Python 3.12+, its own venv with rembg (Setup below)
version: 0.1.0
---

# cutout

Cuts a person or a thing out of a photo as a PNG with transparency, and gives it a white paper edge when asked: the cut-out look of a collage or an explainer animation. Built 2026-12-16 for the person's photo in a social media action (a bust, cut out, with a white edge).

## Command

```powershell
& $HOME/.venvs/rembg/Scripts/python.exe agents/heim/tools/cutout/cutout.py <image> <out.png> [--model birefnet-portrait] [--border 24] [--margin 0.04] [--max 2400] [--matting]
```

In HeimAI-Dev, until the release: `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/cutout/cutout.py`.

| Option | Default | |
|---|---|---|
| `--model` | `birefnet-portrait` | see Models |
| `--border` | 0 | the white edge in px around the subject, rounded the way scissors cut; 0 for none |
| `--margin` | 0.04 | transparent margin around the result, as a share of its longest side |
| `--max` | 2400 | the longest side the photo is scaled to before the cut |
| `--matting` | off | alpha matting for fine hair; slower, and BiRefNet is often sharp enough without it |

The output must be a `.png` and may not lie beside the source. A cut-out that goes into a document goes on through [image-to-glass](../image-to-glass/tool.md), like any image.

## Models

Models are downloaded the first time they are used, to `~/.rembg/models/`.

| Model | Use |
|---|---|
| `birefnet-portrait` | **People.** Trained for portraits: hair, glasses, shoulders |
| `birefnet-general` | Things, animals, and a person the portrait model misses |
| `bria-rmbg` | Never: rembg's default, but its licence needs a paid agreement for commercial use |

BiRefNet's weights are MIT; the portrait model was trained on datasets some of which carry research terms. That is fine for a person's own posts; check it before a cut-out goes into a client's paid work (checked 2026-12-16, rembg 2.0.93).

## Setup

Once per computer:

```powershell
python -m venv $HOME/.venvs/rembg
& $HOME/.venvs/rembg/Scripts/python.exe -m pip install "rembg[cpu]" pillow
```

On an NVIDIA card, `rembg[gpu]` instead, with the CUDA and cuDNN that onnxruntime-gpu asks for. Intel graphics run on the CPU.

## Speed and memory

Measured 2026-12-16 on the Surface Laptop 7 (CPU, 32 GB, 12 GB of the commit limit free): a 1000 x 1333 portrait in 51 s with `birefnet-portrait`. onnxruntime's memory arena is turned off in the script: with it, BiRefNet asked for a 0.8 GB buffer in one piece and failed (`BFCArena … Failed to allocate memory`).

## Side effects and errors

Writes one PNG and nothing else; never touches the source. Exit 0 done, 2 a refused input (source missing, not a `.png`, beside the source). Look at the result against a dark and a light background before it is used: the edge around hair and glasses is where a cut-out fails.
