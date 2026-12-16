"""The cull before developing: obvious misses are proposed for rejection before anything is developed, so the
developing and the masks only work on photos that can become something.

    python cull.py <recording> [<recording> ...] [--write]

Measures on the camera's embedded preview (exiftool -PreviewImage, no RAW decoding, under a second per photo), and on
JPEG and HEIC directly:
  - black: mean brightness under 4 % and almost nothing bright (a lens cap, a photo taken in a pocket)
  - blown: more than 60 % of the picture fully white
  - blurred: the sharpest part of the picture (8 x 8 tiles, Laplacian variance on the brightness stretched between the
    1st and 99th percentile) under a fifth of the recording's median. The sharpest tile counts, so a blurred
    background behind a sharp subject passes, and the stretch keeps a dark photo from looking blurred
  - series: taken within 2 seconds and nearly identical (dHash, at most 8 of 64 bits different); the sharpest is kept
Out, in the recording's folder:
  - cull.csv: the measures per photo and the proposal with its reason
  - cull-proposals.jpg: a contact sheet of the photos proposed for rejection with the reasons, for Viska's eye
  - with --write: proposal = reject and reason ("Cull: ...") in contents.csv, only where proposal is empty; a missing
    row is added. Viska looks at the contact sheet first, then runs --write. A rejection is undone by emptying the row.
  - Viska's eye goes before the measure: a photo Viska wants to keep gets an empty proposal and a reason starting with
    "kept after review" in cull.csv. That row stays when the cull is run again.
Needs numpy and Pillow (pillow-heif for HEIC), and exiftool.
Exit codes: 0 done, 2 bad arguments, exiftool or a package missing.
"""
import argparse, csv, datetime as dt, json, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SIDE = 1024
KEPT = "kept after review"
CONTENTS = ["file", "source", "kind", "taken", "description", "keywords", "technical", "technical_note",
            "artistic", "artistic_note", "rating", "favorite", "proposal", "reason"]


def load(p: Path, prev: Path | None, orient: int = 1):
    from PIL import Image
    import raw_previews as rp
    try:
        if p.suffix.lower() in rp.DEVELOPED:
            if p.suffix.lower() in (".heic", ".heif", ".hif"):
                import pillow_heif
                pillow_heif.register_heif_opener()
            im = Image.open(p)
        else:
            im = Image.open(prev)
            im = im.rotate({3: 180, 6: 270, 8: 90}.get(orient, 0), expand=True)   # the embedded preview is not turned
        im = im.convert("RGB")
        im.thumbnail((SIDE, SIDE))
        return im
    except Exception:
        return None


def sharpness(g, n=8):
    """Laplacian variance in the sharpest of n x n tiles, on the brightness stretched between the 1st and 99th
    percentile, so a dark photo does not look blurred. Small tiles, so a small sharp subject counts."""
    import numpy as np
    lo, hi = np.percentile(g, [1, 99])
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    lap = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    h, w = lap.shape
    return float(max(lap[i * h // n:(i + 1) * h // n, j * w // n:(j + 1) * w // n].var() for i in range(n) for j in range(n)))


def dhash(g):
    import numpy as np
    from PIL import Image
    small = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((9, 8), Image.BILINEAR), dtype=float)
    return (small[:, 1:] > small[:, :-1]).ravel()


def measure(im):
    import numpy as np
    a = np.asarray(im, dtype=np.float64) / 255
    g = a @ np.array([0.2126, 0.7152, 0.0722])
    return {"mean": round(float(g.mean()), 3), "p99": round(float(np.percentile(g, 99)), 3),
            "white": round(float((a.min(-1) >= 0.98).mean()), 3), "sharpness": round(sharpness(g) * 1e4, 2), "_hash": dhash(g)}


def argfile(files):
    """The file names for exiftool in a file (-@): hundreds of long paths overflow the Windows command line."""
    f = tempfile.NamedTemporaryFile("w", suffix=".args", delete=False, encoding="utf-8")
    f.write("\n".join(str(p) for p in files))
    f.close()
    return f.name


def times(files):
    """The time (seconds, with fractions) and the turn (EXIF Orientation) per file."""
    r = subprocess.run(["exiftool", "-j", "-n", "-SubSecDateTimeOriginal", "-DateTimeOriginal", "-Orientation",
                        "-charset", "filename=utf8", "-@", argfile(files)], capture_output=True, text=True, encoding="utf-8")
    out, orient = {}, {}
    for d in json.loads(r.stdout or "[]"):
        name = Path(d["SourceFile"]).name
        orient[name] = int(d.get("Orientation") or 1)
        s = str(d.get("SubSecDateTimeOriginal") or d.get("DateTimeOriginal") or "")
        try:
            fmt = "%Y:%m:%d %H:%M:%S.%f" if "." in s[:22] else "%Y:%m:%d %H:%M:%S"
            out[name] = dt.datetime.strptime(s[:22].split("+")[0], fmt).timestamp()
        except ValueError:
            pass
    return out, orient


def sheet(items, path):
    from PIL import Image, ImageDraw, ImageFont
    if not items:
        return
    try:
        f = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        f = ImageFont.load_default()
    th, cols = 260, 5
    cw, ch = th * 3 // 2 + 10, th + 52
    cells = []
    for name, im, why in items:
        t = im.copy()
        t.thumbnail((th * 3 // 2, th))
        cells.append((name, t, why))
    out = Image.new("RGB", (cols * cw, ((len(cells) + cols - 1) // cols) * ch), (24, 24, 24))
    d = ImageDraw.Draw(out)
    for i, (name, t, why) in enumerate(cells):
        x, y = (i % cols) * cw, (i // cols) * ch
        out.paste(t, (x, y))
        d.text((x + 4, y + th + 4), name, fill=(230, 230, 230), font=f)
        d.text((x + 4, y + th + 24), why[:46], fill=(240, 170, 120), font=f)
    out.save(path, quality=85)


def run(rec: Path, write: bool):
    import numpy as np
    import raw_previews as rp
    files = [p for p in rp.originals(rec / "original" if (rec / "original").exists() else rec)
             if p.suffix.lower() in rp.RAW | rp.DEVELOPED]
    if not files:
        print(f"{rec.name}: no photos")
        return
    t, orient = times(files)
    rows, ims = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        raws = [p for p in files if p.suffix.lower() in rp.RAW]
        if raws:
            subprocess.run(["exiftool", "-q", "-b", "-PreviewImage", "-W", str(Path(tmp) / "%f.jpg"),
                            "-charset", "filename=utf8", "-@", argfile(raws)], capture_output=True)
        for p in files:
            im = load(p, Path(tmp) / f"{p.stem}.jpg", orient.get(p.name, 1))
            if im is None:
                rows[p.name] = {"file": p.name, "proposal": "", "reason": "could not be read"}
                continue
            rows[p.name] = {"file": p.name, "source": p.parent.name, **measure(im)}
            ims[p.name] = im
    med = float(np.median([r["sharpness"] for r in rows.values() if "sharpness" in r]) or 1)
    for r in rows.values():
        if "mean" not in r:
            continue
        why = ""
        if r["mean"] < 0.04 and r["p99"] < 0.25:
            why = "black"
        elif r["white"] > 0.6:
            why = "blown"
        elif r["sharpness"] < med / 5:
            why = "blurred"
        r["proposal"], r["reason"] = ("reject", why) if why else ("", "")
    seq = sorted((n for n in rows if n in t and "_hash" in rows[n]), key=lambda n: (rows[n]["source"], t[n]))
    group = []

    def close(g):
        if len(g) > 1:
            best = max(g, key=lambda n: rows[n]["sharpness"])
            for n in g:
                if n != best and not rows[n]["proposal"]:
                    rows[n]["proposal"], rows[n]["reason"] = "reject", f"nearly the same as {Path(best).stem}, which is sharper"
                rows[n]["series"] = Path(best).stem

    for n in seq:
        prev = group[-1] if group else None
        if prev and rows[n]["source"] == rows[prev]["source"] and t[n] - t[prev] <= 2 \
                and int((rows[n]["_hash"] != rows[prev]["_hash"]).sum()) <= 8:
            group.append(n)
        else:
            close(group)
            group = [n]
    close(group)
    old = rec / "cull.csv"                       # Viska's eye goes before the measure
    if old.exists():
        with open(old, encoding="utf-8", newline="") as fh:
            for o in csv.DictReader(fh):
                if o.get("file") in rows and not o.get("proposal") and (o.get("reason") or "").startswith(KEPT):
                    rows[o["file"]]["proposal"], rows[o["file"]]["reason"] = "", o["reason"]
    keys = ["file", "source", "mean", "p99", "white", "sharpness", "series", "proposal", "reason"]
    with open(rec / "cull.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows.values(), key=lambda r: r["file"]))
    prop = [(n, ims[n], r["reason"]) for n, r in sorted(rows.items()) if r.get("proposal") == "reject" and n in ims]
    sheet(prop, rec / "cull-proposals.jpg")
    print(f"{rec.name}: {len(rows)} photos, {len(prop)} proposed for rejection (median sharpness {med:.1f})."
          + (f" Contact sheet: {rec / 'cull-proposals.jpg'}" if prop else ""))
    for n, _, why in prop:
        print(f"   {n}: {why}")
    if write:
        cat = rec / "contents.csv"
        old_rows = []
        if cat.exists():
            with open(cat, encoding="utf-8", newline="") as fh:
                old_rows = list(csv.DictReader(fh))
        fields = list(old_rows[0].keys()) if old_rows else CONTENTS
        by, n = {r["file"]: r for r in old_rows}, 0
        for name, r in rows.items():
            if r.get("proposal") != "reject":
                continue
            row = by.setdefault(name, {k: "" for k in fields} | {"file": name, "source": r.get("source", ""), "kind": "photo"})
            if not row.get("proposal"):
                row["proposal"], row["reason"] = "reject", f"Cull: {r['reason']}"
                n += 1
        with open(cat, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(sorted(by.values(), key=lambda r: r["file"]))
        print(f"   {n} rejections written to {cat.name}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recordings", nargs="+", type=Path)
    ap.add_argument("--write", action="store_true", help="write the proposals into contents.csv (after Viska has seen the sheet)")
    a = ap.parse_args()
    missing = [str(r) for r in a.recordings if not r.is_dir()]
    if missing:
        print(f"No such recording folder: {', '.join(missing)}")
        return 2
    if not shutil.which("exiftool"):
        print("exiftool is missing: winget install --id OliverBetz.ExifTool -e (Windows), brew install exiftool (Mac)")
        return 2
    try:
        import numpy, PIL  # noqa: F401
    except ImportError as e:
        print(f"A package is missing ({e.name}): python -m pip install numpy pillow")
        return 2
    for rec in a.recordings:
        run(rec, a.write)
    return 0


if __name__ == "__main__":
    sys.exit(main())
