"""Our own JPEG previews of every photo, independent of the camera's picture style: RAW is developed from the sensor
data with LibRaw (rawpy), on every processor core. One preview beside each original, in the folder of the same name:
P1000604/P1000604.jpg.

    python raw_previews.py <folder> [<folder> ...] [--workers 8] [--full] [--replace]

<folder> can be a camera folder, a recording or a whole project; every RAW original under it is taken, and every
JPEG or HEIC that has no RAW file of the same name beside it.
  - Half resolution, JPEG quality 90. --full gives full resolution (slower).
  - Exposure per photo, so a preview can be judged: the starting point is +1 EV with the highlights protected. The
    photo becomes at least as bright as the camera's own JPEG (at most half a stop darker), and a dark photo is lifted
    so its bright parts (the 80th percentile: faces, a screen) land around 150 of 255. At most +4 stops, and no more
    than the highlights allow.
  - White balance: the camera's when it was on Auto. When it was locked (Shade, Cloudy, Daylight ...) the camera's
    value is drawn halfway towards neutral (grey world), keeping the light's warmth without the locked setting's excess.
  - Photos that exist only as JPEG or HEIC (phones, cameras without RAW) are already developed and corrected gently
    in floating point: white balance 40 % towards grey world, exposure lifted at most one stop.
  - The finish: midtones lifted towards a normal level when the photo is dark, a soft S-curve and a little more colour.
  - Lens distortion is corrected as the camera does, from the correction Panasonic stores in the RW2 file
    (panasonic_lens.py); LibRaw does not do it by itself.
  - The camera's metadata (time, camera, lens, exposure) is copied in with exiftool before the file is put in place,
    without Orientation: the picture is already turned right.
  - --replace keeps the previous preview as <photo>.v<N>.jpg beside it; nothing is overwritten.
  - previews.csv in each folder of originals: one row per photo with the source (RAW, JPEG, HEIC) and what was done.
LibRaw develops on the processor; the speed comes from every core working at once.
Needs numpy, rawpy, Pillow and opencv-python (pillow-heif for HEIC).
Exit codes: 0 done, 2 bad arguments or a package missing, 4 some photos failed.
"""
import argparse, csv, json, math, os, re, shutil, subprocess, sys, tempfile, time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

RAW = {".rw2", ".dng", ".cr3", ".cr2", ".nef", ".arw", ".raf", ".orf"}
DEVELOPED = {".jpg", ".jpeg", ".heic", ".hif", ".heif"}
KEY_TARGET = 0.30   # linear brightness for the bright parts (80th percentile), about 150 of 255 in sRGB
SKIP_DIRS = {"export", "delivery", "media-bank", "inbox", "film", "transcripts"}
LUMA = (0.2126, 0.7152, 0.0722)


def drive_copy(p: Path) -> bool:
    """The cloud drive's copy of a file that already lies beside it ("P1000309 (1).RW2" beside P1000309.RW2, same size)."""
    m = re.match(r"(.+) \(\d+\)$", p.stem)
    if not m:
        return False
    orig = p.with_name(m.group(1) + p.suffix)
    return orig.exists() and orig.stat().st_size == p.stat().st_size


def originals(root: Path):
    """The RAW originals, and JPEG/HEIC without a RAW file of the same name beside them."""
    cand = [p for p in ([root] if root.is_file() else root.rglob("*"))
            if p.is_file() and p.suffix.lower() in RAW | DEVELOPED and ".part" not in p.name
            and not p.name.startswith(p.parent.name + ".") and p.parent.name != p.stem
            and not any(x.name in SKIP_DIRS for x in p.parents) and not drive_copy(p)]
    raws = {(p.parent, p.stem) for p in cand if p.suffix.lower() in RAW}
    base = lambda p: re.sub(r" \(\d+\)$", "", p.stem)
    return sorted(p for p in cand if p.suffix.lower() in RAW or (p.parent, base(p)) not in raws)


def argfile(lines):
    f = tempfile.NamedTemporaryFile("w", suffix=".args", delete=False, encoding="utf-8")
    f.write("\n".join(lines) + "\n")
    f.close()
    return f.name


def white_balance_modes(paths):
    """The camera's white balance mode per file (Auto, Shade, Cloudy ...), in one exiftool run."""
    modes = {}
    if not paths or not shutil.which("exiftool"):
        return modes
    name = argfile([str(p) for p in paths])
    r = subprocess.run(["exiftool", "-json", "-q", "-WhiteBalance", "-charset", "filename=utf8", "-@", name],
                       capture_output=True, text=True, encoding="utf-8")
    os.unlink(name)
    for row in json.loads(r.stdout or "[]"):
        modes[str(Path(row["SourceFile"]).resolve())] = str(row.get("WhiteBalance", "Auto"))
    return modes


def target(p: Path) -> Path:
    return p.parent / p.stem / f"{p.stem}.jpg"


def part_of(p: Path) -> Path:
    t = target(p)
    return t.with_name(t.stem + ".part.jpg")


def to_linear(a):
    import numpy as np
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def correct_developed(src: Path, full: bool):
    """A gentle correction of a finished JPEG/HEIC in floating point: white balance 40 % towards grey world,
    exposure at most +1 stop, so blown parts and banding do not get worse."""
    import numpy as np
    from PIL import Image, ImageOps
    if src.suffix.lower() in (".heic", ".hif", ".heif"):
        import pillow_heif
        pillow_heif.register_heif_opener()
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if not full and max(im.size) > 4000:
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    a = np.asarray(im).astype("float32") / 255.0
    lin = to_linear(a)
    y = lin @ np.array(LUMA, dtype="float32")
    lo, hi = np.quantile(y, [0.15, 0.95])
    sel = (y > lo) & (y < hi) & (a.max(axis=2) < 0.98)
    means = lin[sel].mean(axis=0) if sel.sum() > 500 else lin.reshape(-1, 3).mean(axis=0)
    gains = (means.mean() / np.maximum(means, 1e-6)) ** 0.4
    gains /= gains @ np.array(LUMA)            # keep the brightness
    stops = max(0.0, min(1.0, np.log2(0.18 / max(float(np.median(y)), 1e-4)) * 0.5))
    lin = np.clip(lin * gains * (2 ** stops), 0, 1)
    out = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    how = f"{src.suffix[1:].upper()} corrected: white balance 40 % towards neutral, exposure +{stops:.1f} stops"
    return (np.clip(out, 0, 1) * 255 + 0.5).astype("uint8"), how


def finish(rgb, mid=0.42, contrast=0.18, sat=1.10):
    """The finish a photographer gives a photo before showing it: midtones lifted with a gamma curve towards mid when
    the photo is dark (the highlights barely move, so nothing blows out), a soft S-curve for contrast in the middle,
    and a little more colour."""
    import numpy as np
    x = rgb.astype("float32") / 255
    med = float(np.median(x @ np.array(LUMA, dtype="float32")))
    g = 1.0 if med >= mid else max(0.55, math.log(mid) / math.log(max(med, 1e-3)))
    x = x ** g
    x = np.clip(x + contrast * (x - 0.5) * 4 * x * (1 - x), 0, 1)
    lum = x.mean(axis=2, keepdims=True)
    x = np.clip(lum + (x - lum) * sat, 0, 1)
    return (x * 255 + 0.5).astype("uint8"), g


def camera_median(src: Path):
    """The camera's JPEG beside the RAW file: its median brightness, linear (0 to 1), or None."""
    import numpy as np
    from PIL import Image
    jpg = next((p for p in (src.with_suffix(".JPG"), src.with_suffix(".jpg")) if p.exists()), None)
    if not jpg:
        return None
    im = Image.open(jpg)
    im.draft("RGB", (600, 600))
    a = np.asarray(im.convert("RGB")).astype("float32") / 255.0
    return float(np.median(to_linear(a) @ np.array(LUMA, dtype="float32")))


def exposure(lin16, src: Path):
    """Stops beyond +1 EV for a RAW development: at least the camera's brightness, dark photos towards mid grey,
    the highlights protected."""
    import numpy as np
    y = (lin16.reshape(-1, 3).astype("float32") / 65535.0) @ np.array(LUMA, dtype="float32")
    med, p80, p995 = (float(x) for x in np.quantile(y, [0.5, 0.8, 0.995]))
    key = 2 * max(p80, 1e-5)                                    # the bright parts after +1 EV, not a dark background
    want = 0.85 * math.log2(KEY_TARGET / key)
    cam = camera_median(src)
    floor = math.log2(cam / (2 * max(med, 1e-5))) - 0.5 if cam else 0.0   # at most half a stop darker than the camera
    headroom = math.log2(1.0 / max(2 * p995, 1e-5)) + 1.0       # the highlights may be compressed one stop
    lift = max(0.0, min(want, headroom, 4.0))
    stops = max(lift, min(floor, 4.0))
    return round(stops, 2), "the camera's brightness" if stops > lift else "bright parts" if stops > 0 else ""


def develop(job):
    """Develops a RAW file (or corrects a JPEG/HEIC) into <photo>/<photo>.part.jpg. Runs in its own process per core."""
    src, wb_mode, full = job
    from PIL import Image
    t0 = time.time()
    part = part_of(Path(src))
    try:
        if Path(src).suffix.lower() in DEVELOPED:
            rgb, how = correct_developed(Path(src), full)
            quality = 92
        else:
            import rawpy
            with rawpy.imread(src) as r:
                # a quick linear development measures the exposure (and the grey world when white balance was locked)
                lin = r.postprocess(use_camera_wb=True, half_size=True, no_auto_bright=True, gamma=(1, 1), output_bps=16)
                stops, why = exposure(lin, Path(src))
                shift = 2.0 * 2 ** stops                    # LibRaw protects highlights up to 8x; the rest is brightness
                kw = dict(half_size=not full, no_auto_bright=True, exp_shift=min(shift, 8.0), bright=max(1.0, shift / 8.0),
                          exp_preserve_highlights=0.75, output_bps=8)
                expo = f", exposure +{1 + stops:.1f} stops" + (f" ({why})" if why else "")
                if wb_mode.lower().startswith("auto"):
                    rgb = r.postprocess(use_camera_wb=True, **kw)
                    how = "RAW developed: the camera's white balance (Auto)" + expo
                else:
                    cam = [float(x) for x in r.camera_whitebalance[:3]]
                    means = lin.reshape(-1, 3).astype("float64")
                    means = means[means.max(axis=1) < 60000].mean(axis=0) + 1e-6
                    corr = [(means.mean() / m) ** 0.5 for m in means]
                    user = [cam[0] * corr[0], cam[1] * corr[1], cam[2] * corr[2], cam[1] * corr[1]]
                    rgb = r.postprocess(user_wb=user, **kw)
                    how = f"RAW developed: white balance locked on {wb_mode}, halfway towards neutral" + expo
            import panasonic_lens
            rgb, lens = panasonic_lens.correct(rgb, src)
            if lens:
                how += ", lens distortion corrected as in the camera"
            rgb, g = finish(rgb)
            how += f", midtones{' lifted (gamma ' + format(g, '.2f') + ')' if g < 1 else ''}, contrast and colour"
            quality = 90
        part.parent.mkdir(exist_ok=True)
        Image.fromarray(rgb).save(part, quality=quality, optimize=True)
        return src, round(time.time() - t0, 2), how, None
    except Exception as e:  # a broken file does not stop the others
        part.unlink(missing_ok=True)
        return src, round(time.time() - t0, 2), "", str(e)


def copy_metadata(sources):
    """The camera's metadata into the unfinished previews, without Orientation (the picture is already turned)."""
    if not sources or not shutil.which("exiftool"):
        return
    lines = []
    for src in sources:
        lines += ["-overwrite_original", "-q", "-TagsFromFile", str(src), "-EXIF:all", "-Orientation=",
                  "-Software=Heim raw_previews (LibRaw)", str(part_of(src)), "-execute"]
    name = argfile(lines)
    subprocess.run(["exiftool", "-charset", "filename=utf8", "-@", name], capture_output=True)
    os.unlink(name)


def put_in_place(src: Path):
    """Renames the finished preview into place; a previous preview is kept as <photo>.v<N>.jpg."""
    out, part = target(src), part_of(src)
    if out.exists():
        n = 1
        while out.with_name(f"{out.stem}.v{n}.jpg").exists():
            n += 1
        os.replace(out, out.with_name(f"{out.stem}.v{n}.jpg"))
    os.replace(part, out)


def write_log(log):
    """previews.csv in each folder of originals: source and what was done, one row per photo (updated)."""
    by_dir = {}
    for src, how, secs in log:
        by_dir.setdefault(src.parent, []).append((src, how, secs))
    fields = ["file", "source", "preview", "done", "seconds", "date"]
    for d, items in by_dir.items():
        f = d / "previews.csv"
        rows = {}
        if f.exists():
            with open(f, encoding="utf-8", newline="") as h:
                rows = {r["file"]: r for r in csv.DictReader(h)}
        for src, how, secs in items:
            rows[src.name] = {"file": src.name, "source": src.suffix[1:].upper(), "preview": f"{src.stem}/{src.stem}.jpg",
                              "done": how, "seconds": secs, "date": time.strftime("%Y-%m-%d")}
        with open(f, "w", encoding="utf-8", newline="") as h:
            w = csv.DictWriter(h, fieldnames=fields)
            w.writeheader()
            w.writerows(sorted(rows.values(), key=lambda r: r["file"]))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roots", type=Path, nargs="+")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--full", action="store_true", help="full resolution")
    ap.add_argument("--replace", action="store_true", help="develop again; the previous preview is kept as .v<N>.jpg")
    a = ap.parse_args()
    missing = [str(r) for r in a.roots if not r.exists()]
    if missing:
        print(f"No such file or folder: {', '.join(missing)}")
        return 2
    try:
        import numpy, rawpy, PIL, cv2  # noqa: F401
    except ImportError as e:
        print(f"A package is missing ({e.name}): python -m pip install numpy rawpy pillow opencv-python")
        return 2
    files = [p for root in a.roots for p in originals(root)]
    todo = [p for p in files if a.replace or not target(p).exists()]
    print(f"{len(files)} photos, {len(todo)} to develop, {a.workers} processes", flush=True)
    if not todo:
        return 0
    modes = white_balance_modes(todo)
    jobs = [(str(p), modes.get(str(p.resolve()), "Auto"), a.full) for p in todo]
    t0, done, errors, locked, log = time.time(), [], [], 0, []
    with Pool(min(a.workers, len(jobs))) as pool:
        for n, (src, secs, how, err) in enumerate(pool.imap_unordered(develop, jobs, chunksize=2), 1):
            if err:
                errors.append((src, err))
            else:
                done.append(Path(src))
                locked += "locked" in how
                log.append((Path(src), how, secs))
            if n % 25 == 0 or n == len(jobs):
                el = time.time() - t0
                print(f"  {n}/{len(jobs)}  {el:.0f} s  ({n / max(el, 0.01):.1f} photos/s)", flush=True)
    copy_metadata(done)
    for p in done:
        put_in_place(p)
    write_log(log)
    el = time.time() - t0
    print(f"Done: {len(done)} previews in {el:.0f} s ({len(done) / max(el, 1):.1f} photos/s), "
          f"{locked} with a locked white balance adjusted, {len(errors)} errors", flush=True)
    for src, err in errors[:10]:
        print(f"  ERROR {src}: {err}", flush=True)
    return 4 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
