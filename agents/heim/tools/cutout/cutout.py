"""cutout: a person or a thing cut out of a photo, with a paper edge if asked.

    python cutout.py <image> <out.png> [--model birefnet-portrait] [--border 24] [--margin 0.04]
                     [--max 2400] [--matting]

Runs in the venv Setup makes (tool.md). Writes one PNG with alpha. Never writes beside the source.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps


def cut(src: Path, model: str, matting: bool, max_side: int) -> Image.Image:
    import onnxruntime as ort
    from rembg import new_session, remove

    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    # BiRefNet asks for buffers near 1 GB; onnxruntime's arena keeps them all at once and fails
    # on a computer with little room left. Without the arena it runs slower but within ~6 GB.
    opts = ort.SessionOptions()
    opts.enable_cpu_mem_arena = False
    opts.enable_mem_pattern = False
    session = new_session(model, sess_opts=opts)
    return remove(im, session=session, alpha_matting=matting, post_process_mask=True).convert("RGBA")


def paper_edge(rgba: Image.Image, border: int) -> Image.Image:
    """A white edge of about `border` px around the subject, rounded like scissors would cut it."""
    if border <= 0:
        return rgba
    pad = border * 2
    big = Image.new("RGBA", (rgba.width + pad * 2, rgba.height + pad * 2), (0, 0, 0, 0))
    big.paste(rgba, (pad, pad))
    alpha = big.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    grown = alpha.filter(ImageFilter.GaussianBlur(border * 0.6)).point(lambda v: 255 if v > 6 else 0)
    grown = grown.filter(ImageFilter.GaussianBlur(1.2))
    paper = Image.new("RGBA", big.size, (255, 255, 255, 0))
    paper.putalpha(grown)
    return Image.alpha_composite(paper, big)


def trim(rgba: Image.Image, margin: float) -> Image.Image:
    box = rgba.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        return rgba
    m = int(max(rgba.size) * margin)
    x0, y0, x1, y1 = box
    return rgba.crop((max(0, x0 - m), max(0, y0 - m), min(rgba.width, x1 + m), min(rgba.height, y1 + m)))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--model", default="birefnet-portrait")
    p.add_argument("--border", type=int, default=0, help="white paper edge in px, 0 for none")
    p.add_argument("--margin", type=float, default=0.04, help="transparent margin, share of the longest side")
    p.add_argument("--max", type=int, default=2400, help="longest side before the cut")
    p.add_argument("--matting", action="store_true", help="alpha matting for fine hair; slower")
    a = p.parse_args()

    if not a.image.is_file():
        print(f"Source not found: {a.image}", file=sys.stderr)
        return 2
    if a.out.suffix.lower() != ".png":
        print("The output must be a .png (it keeps the transparency)", file=sys.stderr)
        return 2
    if a.out.resolve().parent == a.image.resolve().parent:
        print("Write the output somewhere else than beside the source", file=sys.stderr)
        return 2

    rgba = trim(paper_edge(cut(a.image, a.model, a.matting, a.max), a.border), a.margin)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(a.out, optimize=True)
    print(f"{a.out}  {rgba.width}x{rgba.height}  model {a.model}  border {a.border}px")
    return 0


if __name__ == "__main__":
    sys.exit(main())
