---
tool: halftone-print
source: heim
owner: idun
used_by: [viska, freya]
skills: [image-generation]
needs: Python 3.9+ with numpy and Pillow (plain `python`, not `python -I`, so the user site is seen)
version: 0.1.0
lang: en
---

# Halftone print

`halftone_print.py` next to this file prints a cut-out picture as if it were torn out of an old printed page: a coarse halftone screen in a few inks, each ink a little off register, paper grain, and when asked a torn white paper edge around its outline. Built 2026-12-19 for Coastwind's paper collage (Mårten, translated: "the new pictures are far too realistic … It should be cut-outs, halftone and so on"; then "everything looks like Nano Banana standard").

**Why the print is ours, not the model's.** An image model asked for "halftone" makes a photograph with a dotted surface, and a different one every time; research found no tested prompt that gives a true, even screen, and the one user who got it fed real print crops as references (2026-12-19, sources in the [image-generation](../../skills/image-generation/SKILL.md) skill). So the model makes the shape, flat and clean, and this tool makes the print: the same screen, inks and paper on every part, frame after frame, at no cost, and it can be tuned afterwards without generating again.

```
python halftone_print.py <in.png> [<in.png> ...] --out <folder>
    [--inks cmyk|k|<hex>,<hex>,...] [--cell 22] [--misregister 3]
    [--paper f2ecde] [--grain 7] [--edge 0] [--suffix print] [--seed 1]
```

- **In:** a PNG with a transparent background, the part as the model made it (Nano Banana 3 with `transparent`).
- **Out:** `<name>-<suffix>.png` in `--out`, RGBA, the same size; never over a file that is there.
- `--inks cmyk` four process inks in press angles (15, 75, 0, 45 degrees) for a colour part; `k` black only, for a part printed in black and white (the turbine, the eagle); hex spot inks (`1626c7,e8452c`) for a two- or three-ink risograph look.
- `--cell` the screen's cell in pixels. **Coarse reads as print, fine as photo:** on a 2048 px part, 22 reads as a magazine cut-out; 13 already turns back toward a photograph (tried on Branden, 2026-12-19).
- `--misregister` how far each ink slips, in pixels; 0 for a clean print.
- `--edge` a torn white paper edge this many pixels wide around the outline (28 on a 2048 px part); 0 for a piece torn without a white edge (the landscape of 000-01). Ask the model for no edge of its own when this is used.
- Deterministic: the same file and settings give the same print, so a part regenerated later matches the rest.

Exit 0 when every file is printed, 1 when one failed (the others are still printed), 2 for bad arguments.

## Not yet

- A scanned paper texture laid over the page (now synthetic grain).
- Ink spread and dot gain at the dots' edges.
