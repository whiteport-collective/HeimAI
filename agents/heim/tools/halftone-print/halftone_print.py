"""Print a cut-out picture as if it were torn out of an old printed page.

Takes a PNG with a transparent background (a part from an image model, a cut-out photo)
and gives it a coarse halftone screen in a few inks, each ink a little off register,
paper grain, and optionally a torn white paper edge around its outline. The same
settings give the same print on every part, so a collage made of many pieces looks
printed on one press. Deterministic: the same file and settings give the same result.

  python halftone_print.py <in.png> [<in.png> ...] --out <folder>
      [--inks cmyk|k|<hex>,<hex>,...] [--cell 22] [--misregister 3]
      [--paper f2ecde] [--grain 7] [--edge 0] [--suffix print] [--seed 1]

Exit 0 when every file is printed, 1 when one failed, 2 for bad arguments.
"""
import argparse
import math
import sys
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:  # pragma: no cover
    sys.exit("halftone-print needs numpy and Pillow: python -m pip install --user numpy pillow")

# Screen angles as on an offset press, so the inks make a rosette rather than a moiré.
ANGLES = {"c": 15, "m": 75, "y": 0, "k": 45}
# Process inks a little warm and dirty, as on newsprint, not screen primaries.
PROCESS = {"c": (0, 150, 196), "m": (214, 40, 108), "y": (246, 208, 0), "k": (28, 25, 22)}


def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"not a hex colour: {h}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def separations(rgb, inks):
    """The coverage (0..1) of each ink, per pixel."""
    if inks == "cmyk":
        c, m, y = 1 - rgb[..., 0], 1 - rgb[..., 1], 1 - rgb[..., 2]
        k = np.minimum(np.minimum(c, m), y)
        den = np.maximum(1 - k, 1e-6)
        return [((c - k) / den, ANGLES["c"], PROCESS["c"]), ((m - k) / den, ANGLES["m"], PROCESS["m"]),
                ((y - k) / den, ANGLES["y"], PROCESS["y"]), (k, ANGLES["k"], PROCESS["k"])]
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    if inks == "k":
        return [(1 - lum, ANGLES["k"], PROCESS["k"])]
    # Spot inks: each pixel goes to the ink nearest its colour, by its darkness.
    cols = [hex_rgb(h) for h in inks.split(",") if h.strip()]
    if not cols:
        raise ValueError("--inks needs cmyk, k or hex colours")
    pal = np.array(cols, dtype=float) / 255
    dist = ((rgb[..., None, :] - pal[None, None, :, :]) ** 2).sum(-1)
    nearest = dist.argmin(-1)
    angles = [15, 75, 45, 0, 30, 60]
    out = []
    for i, col in enumerate(cols):
        cov = np.where(nearest == i, np.clip(1.15 - lum, 0, 1) ** 0.8, 0.0)
        out.append((cov, angles[i % len(angles)], col))
    return out


def screen(cov, angle, cell, size):
    """One ink's dots: a round dot per cell, its area the ink's coverage there."""
    W, H = size
    layer = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(layer)
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    R = int(math.hypot(W, H) / 2) + cell
    for gy in range(-R, R, cell):
        for gx in range(-R, R, cell):
            x = gx * ca - gy * sa + W / 2
            y = gx * sa + gy * ca + H / 2
            if 0 <= x < W and 0 <= y < H:
                v = float(cov[int(y), int(x)])
                r = cell * 0.70 * math.sqrt(max(v, 0.0))
                if r > 0.5:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return layer


def torn_edge(alpha, edge, rng):
    """The outline grown by `edge` pixels with a ragged, fibrous border: the white paper around a cut-out."""
    W, H = alpha.size
    solid = alpha.point(lambda v: 255 if v > 127 else 0)
    grown = np.asarray(solid.filter(ImageFilter.GaussianBlur(edge * 0.6))).astype(float) / 255
    # Ragged: coarse waves plus fine fibres, so the edge looks torn, not offset.
    coarse = Image.fromarray((rng.random((max(H // 40, 2), max(W // 40, 2))) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    fine = Image.fromarray((rng.random((max(H // 6, 2), max(W // 6, 2))) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    noise = (np.asarray(coarse).astype(float) / 255 - 0.5) * 0.10 + (np.asarray(fine).astype(float) / 255 - 0.5) * 0.06
    paper = ((grown + noise) > 0.06) & (grown > 0.02)  # only near the outline: no specks of paper out in the open
    return np.maximum(paper, np.asarray(solid) > 0)


def print_one(src, out_dir, a, rng):
    im = Image.open(src).convert("RGBA")
    W, H = im.size
    alpha = im.split()[3]
    rgb = np.asarray(im.convert("RGB")).astype(float) / 255
    paper_rgb = hex_rgb(a.paper)
    page = np.ones((H, W, 3)) * (np.array(paper_rgb, dtype=float) / 255)
    for cov, angle, col in separations(rgb, a.inks):
        dots = screen(np.clip(cov, 0, 1), angle, a.cell, (W, H))
        dx, dy = rng.integers(-a.misregister, a.misregister + 1, 2) if a.misregister else (0, 0)
        dots = dots.transform((W, H), Image.AFFINE, (1, 0, -int(dx), 0, 1, -int(dy)))
        cover = np.asarray(dots).astype(float)[..., None] / 255 * 0.94  # ink never quite covers the paper
        page = page * (1 - cover) + page * (np.array(col, dtype=float) / 255) * cover  # multiply, as ink on paper
    grain = rng.normal(0, a.grain / 255, (H, W, 1)) if a.grain else 0
    page = np.clip(page + grain, 0, 1)
    if a.edge > 0:
        mask = torn_edge(alpha, a.edge, rng)
        subject = (np.asarray(alpha).astype(float) / 255)[..., None]
        plain = np.ones((H, W, 3)) * (np.array(paper_rgb, dtype=float) / 255) + (grain if a.grain else 0)
        page = page * subject + np.clip(plain, 0, 1) * (1 - subject)
        out_alpha = Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.7))
    else:
        out_alpha = alpha
    out = Image.fromarray((page * 255).astype("uint8"), "RGB").convert("RGBA")
    out.putalpha(out_alpha)
    dest = out_dir / f"{src.stem}-{a.suffix}.png"
    if dest.exists():
        raise FileExistsError(f"{dest} is there already; never printed over")
    out.save(dest)
    return dest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True, help="the folder the prints go in")
    p.add_argument("--inks", default="cmyk", help="cmyk (four process inks), k (black only), or hex spot inks: 1626c7,e8452c")
    p.add_argument("--cell", type=int, default=22, help="the screen's cell in pixels; coarser reads as print, finer as photo (22 on a 2048 px part)")
    p.add_argument("--misregister", type=int, default=3, help="how far each ink may slip, in pixels")
    p.add_argument("--paper", default="f2ecde", help="the paper's colour, hex")
    p.add_argument("--grain", type=float, default=7, help="the paper's grain, 0 for none")
    p.add_argument("--edge", type=int, default=0, help="a torn white paper edge this many pixels wide; 0 for none")
    p.add_argument("--suffix", default="print")
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args(argv)
    if a.cell < 4 or a.misregister < 0 or a.edge < 0:
        p.error("--cell 4 or more, --misregister and --edge 0 or more")
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    failed = 0
    for f in a.files:
        rng = np.random.default_rng(a.seed)
        try:
            dest = print_one(Path(f), out_dir, a, rng)
            print(f"printed  {dest}")
        except Exception as e:  # one file failing does not stop the rest
            failed += 1
            print(f"failed   {f}: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
