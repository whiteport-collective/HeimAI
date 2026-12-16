"""A DNG of every RAW original with the camera's Adobe Standard profile embedded, so a developer without colour
matrices for the camera's own RAW format gets the same camera colour as Lightroom. One DNG beside each original, in the
folder of the same name: DSC05651/DSC05651.dng. The original is never touched.

    python raw_dng.py <folder> [<folder> ...] [--replace]

<folder> can be a camera folder, a recording or a whole project; every RAW original under it that is not already DNG
is taken (Sony ARW, Panasonic RW2, Nikon NEF, Canon CR3 ...).
  - Adobe DNG Converter carries the camera's Adobe Standard (ForwardMatrix, HueSatMap, LookTable, tone curve).
  - Lossless compression (-c), no preview inside the file (-p0): the previews are our own.
  - The DNGs are made in a temporary folder and moved into place when done.
  - dng.csv in each camera folder: one row per photo with the original, the DNG and its size in MB.
  - About 1.6 s per photo on a laptop.
Exit codes: 0 done, 2 bad arguments or Adobe DNG Converter missing, 4 some photos got no DNG.
"""
import argparse, csv, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

RAW = {".rw2", ".cr3", ".cr2", ".nef", ".arw", ".raf", ".orf"}
BATCH = 40  # files per call to DNG Converter (the command line has a length limit on Windows)
SKIP_DIRS = {"export", "delivery", "media-bank", "inbox", "film"}


def dng_converter() -> Path | None:
    """Adobe DNG Converter, or None when it is not installed."""
    if sys.platform == "darwin":
        p = Path("/Applications/Adobe DNG Converter.app/Contents/MacOS/Adobe DNG Converter")
    else:
        p = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Adobe/Adobe DNG Converter/Adobe DNG Converter.exe"
    return p if p.exists() else None


def is_original(p: Path) -> bool:
    """An original, not a working file: nothing inside a file's own folder, no proxy, cleaned version or .part file."""
    return (p.is_file() and ".proxy." not in p.name and "-cleaned" not in p.name and ".part" not in p.name
            and p.parent.name != p.stem and not p.name.startswith(p.parent.name + ".")
            and not any(x.name in SKIP_DIRS for x in p.parents))


def raws(folders):
    out = []
    for f in map(Path, folders):
        cands = [f] if f.is_file() else f.rglob("*")
        out += [p for p in cands if p.suffix.lower() in RAW and is_original(p)]
    return sorted(set(out))


def target(p: Path) -> Path:
    return p.parent / p.stem / f"{p.stem}.dng"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--replace", action="store_true", help="redo DNGs that already exist")
    a = ap.parse_args()
    missing = [f for f in a.folders if not Path(f).exists()]
    if missing:
        print(f"No such file or folder: {', '.join(missing)}")
        return 2
    exe = dng_converter()
    if not exe:
        print("Adobe DNG Converter is missing: Windows `winget install Adobe.DNGConverter`, Mac `brew install --cask adobe-dng-converter`")
        return 2
    todo = [p for p in raws(a.folders) if a.replace or not target(p).exists()]
    print(f"{len(todo)} RAW files to make DNGs of", flush=True)
    t0, rows, failed = time.time(), {}, 0
    with tempfile.TemporaryDirectory(prefix="heim-dng-") as tmp:
        for i in range(0, len(todo), BATCH):
            chunk = todo[i:i + BATCH]
            subprocess.run([str(exe), "-c", "-p0", "-d", tmp] + [str(p) for p in chunk],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for p in chunk:
                made = Path(tmp) / f"{p.stem}.dng"
                if not made.exists():
                    print(f"  {p.name}: no DNG", file=sys.stderr)
                    failed += 1
                    continue
                dst = target(p)
                dst.parent.mkdir(exist_ok=True)
                shutil.move(str(made), str(dst))
                rows.setdefault(p.parent, []).append({"original": p.name, "dng": f"{p.stem}/{dst.name}",
                                                      "mb": round(dst.stat().st_size / 1e6, 1)})
            print(f"  {min(i + BATCH, len(todo))}/{len(todo)}", flush=True)
    for folder, rs in rows.items():
        log, old = folder / "dng.csv", []
        if log.exists():
            with open(log, encoding="utf-8", newline="") as f:
                old = [r for r in csv.DictReader(f) if r["original"] not in {x["original"] for x in rs}]
        with open(log, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["original", "dng", "mb"])
            w.writeheader()
            w.writerows(sorted(old + rs, key=lambda r: r["original"]))
    n = sum(len(r) for r in rows.values())
    el = time.time() - t0
    print(f"done: {n} DNGs in {el:.0f} s" + (f" ({el / n:.1f} s per photo)" if n else ""))
    return 4 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
