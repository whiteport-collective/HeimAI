"""Reads and writes photo and video metadata through ExifTool, and refuses the writes that would break a project.

    python exif_guard.py read <file or folder> [--json]
    python exif_guard.py check <path>
    python exif_guard.py tag <file> --out <new file> [--credit "<name>"] [--client "<client>"] [--year <yyyy>]
                         [--title "<text>"] [--description "<text>"] [--keywords "a, b"] [--source "<text>"]
                         [--strip-gps] [--from-original <file>] [--yes]
    python exif_guard.py tag <file> --in-place [...] [--yes]
    python exif_guard.py preview <raw file or folder> <work folder> [--yes]

read     prints time, camera, lens, credit, copyright, description and GPS per file (all fields with --json).
check    says whether a write to the path is allowed, and why not.
tag      writes credit (Artist, XMP Creator and Credit), the client as copyright holder ("(c) <year> <client>" in
         Copyright and XMP Rights), a title, a description, keywords and the source (the recording and the
         original's name, in XMP Source), and with --strip-gps removes every GPS field.
         --out writes a new file (a fresh export) from <file>: the target must not exist. --in-place changes <file>
         itself, only in a work folder. --from-original first copies all metadata from the original (read only),
         for a file that lost it in ffmpeg. Text goes through a UTF-8 argument file, so names with accents survive
         on Windows.
preview  writes the JPEG a RAW file carries inside to <work folder>/<name>.jpg, without developing.

The guard, for every write:
  - nothing under a folder named original/ (the camera's files, and the folder beside each file);
  - nothing into a file that already exists in export/, delivery/ or media-bank/: a finished file is never rewritten;
    write a new file with --out instead;
  - --out never overwrites, wherever it points.
Without --yes a write only shows what it would do.

Exit codes: 0 done, or allowed; 2 bad arguments, a missing file, or exiftool missing; 3 refused by the guard;
4 exiftool failed.
"""
import argparse, datetime as dt, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

PROTECTED_ORIGINAL = "original"
FINISHED = {"export", "delivery", "media-bank"}
SHOWN = ["DateTimeOriginal", "CreateDate", "Make", "Model", "LensModel", "Artist", "Creator", "Credit", "Copyright",
         "Rights", "Description", "Subject", "GPSLatitude", "GPSLongitude", "GPSCoordinates", "GPSPosition"]


def folders(p: Path):
    """The names of the folders a path lies in, in lower case."""
    return [x.lower() for x in p.resolve().parent.parts]


def refusal(p: Path, in_place: bool) -> str | None:
    """Why a write to p is refused, or None when it is allowed."""
    if PROTECTED_ORIGINAL in folders(p):
        return f"{p} is under an original/ folder: originals are never written. Write the metadata into the export."
    if p.exists() and in_place and FINISHED & set(folders(p)):
        where = sorted(FINISHED & set(folders(p)))[0]
        return f"{p} already exists in {where}/: a finished file is never rewritten. Write a new file with --out."
    if p.exists() and not in_place:
        return f"{p} already exists: --out never overwrites. Choose a new name (the next version number)."
    return None


def exiftool():
    exe = shutil.which("exiftool")
    if not exe:
        print("exiftool is missing: winget install --id OliverBetz.ExifTool -e (Windows), brew install exiftool (Mac)")
        sys.exit(2)
    return exe


def run_args(lines):
    """Runs exiftool with an argument file in UTF-8, one argument per line."""
    with tempfile.NamedTemporaryFile("w", suffix=".args", delete=False, encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    try:
        return subprocess.run([exiftool(), "-charset", "filename=utf8", "-@", f.name],
                              capture_output=True, text=True, encoding="utf-8")
    finally:
        os.unlink(f.name)


def tag_args(a):
    args = ["-charset", "utf8"]
    if a.from_original:
        args += ["-TagsFromFile", str(a.from_original), "-all:all", "-unsafe"]
    if a.credit:
        args += [f"-Artist={a.credit}", f"-XMP-dc:Creator={a.credit}", f"-XMP-photoshop:Credit={a.credit}"]
    if a.client:
        holder = f"© {a.year} {a.client}"
        args += [f"-Copyright={holder}", f"-XMP-dc:Rights={holder}"]
    if a.title:
        args += [f"-XMP-dc:Title={a.title}"]
    if a.description:
        args += [f"-XMP-dc:Description={a.description}", f"-ImageDescription={a.description}"]
    if a.source:
        args += [f"-XMP-dc:Source={a.source}"]
    if a.keywords:
        for k in [k.strip() for k in a.keywords.split(",") if k.strip()]:
            args += [f"-XMP-dc:Subject+={k}"]
    if a.strip_gps:
        args += ["-gps:all=", "-xmp-exif:gps*=", "-GPSCoordinates=", "-Keys:GPSCoordinates=",
                 "-UserData:GPSCoordinates=", "-ItemList:GPSCoordinates="]
    return args


def cmd_tag(a):
    src = a.file
    if not src.is_file():
        print(f"No such file: {src}")
        return 2
    if bool(a.out) == bool(a.in_place):
        print("Give either --out <new file> (a fresh export) or --in-place (a file in a work folder).")
        return 2
    target = a.out or src
    why = refusal(target, a.in_place)
    if why:
        print(f"Refused: {why}")
        return 3
    if a.from_original and not a.from_original.is_file():
        print(f"No such original: {a.from_original}")
        return 2
    args = tag_args(a)
    if len(args) == 2:
        print("Nothing to write: give --credit, --client, --title, --description, --keywords, --source, --strip-gps "
              "or --from-original.")
        return 2
    shown = [x for x in args if x.startswith("-") and x not in ("-charset", "-TagsFromFile", "-unsafe")]
    print(("Would write" if not a.yes else "Writing") + f" into {target}" + (f" (from {src})" if a.out else "") + ":")
    for x in shown:
        print(f"  {x}")
    if not a.yes:
        print("Dry run. Run again with --yes to write.")
        return 0
    if a.out:
        target.parent.mkdir(parents=True, exist_ok=True)
        r = run_args(args + ["-o", str(target), str(src)])
    else:
        r = run_args(args + ["-overwrite_original", str(src)])
    out = (r.stdout + r.stderr).strip()
    if r.returncode != 0:
        print(f"exiftool failed: {out}")
        return 4
    print(out)
    return 0


def cmd_read(a):
    if not a.path.exists():
        print(f"No such file or folder: {a.path}")
        return 2
    fields = ["-a", "-G1"] if a.json else [f"-{t}" for t in SHOWN]
    r = run_args(["-json", "-q", "-r", *fields, str(a.path)])
    rows = json.loads(r.stdout or "[]")
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return 0
    for row in rows:
        print(row.pop("SourceFile"))
        for k in SHOWN:
            if k in row:
                print(f"  {k}: {row[k]}")
    return 0


def cmd_check(a):
    why = refusal(a.path, in_place=True)
    print(f"Refused: {why}" if why else f"Allowed: a write to {a.path}")
    return 3 if why else 0


def cmd_preview(a):
    if not a.source.exists():
        print(f"No such file or folder: {a.source}")
        return 2
    if PROTECTED_ORIGINAL in [x.lower() for x in a.work.resolve().parts]:
        print(f"Refused: {a.work} is under an original/ folder; write previews to a work folder.")
        return 3
    print(("Writing" if a.yes else "Would write") + f" the embedded previews of {a.source} to {a.work}/<name>.jpg")
    if not a.yes:
        print("Dry run. Run again with --yes to write.")
        return 0
    a.work.mkdir(parents=True, exist_ok=True)
    r = run_args(["-b", "-PreviewImage", "-W", str(a.work / "%f.jpg"), "-r", str(a.source)])
    print((r.stdout + r.stderr).strip())
    return 0 if r.returncode == 0 else 4


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read", help="time, camera, credit and GPS per file")
    r.add_argument("path", type=Path); r.add_argument("--json", action="store_true")
    c = sub.add_parser("check", help="may this path be written?"); c.add_argument("path", type=Path)
    t = sub.add_parser("tag", help="credit, client, description, keywords, GPS")
    t.add_argument("file", type=Path)
    t.add_argument("--out", type=Path, help="write a new file (a fresh export); it must not exist")
    t.add_argument("--in-place", action="store_true", help="change the file itself (a work folder only)")
    t.add_argument("--credit", help="the photographer or filmmaker")
    t.add_argument("--client", help="the copyright holder")
    t.add_argument("--year", type=int, default=dt.date.today().year)
    t.add_argument("--title"); t.add_argument("--description"); t.add_argument("--keywords", help="comma separated")
    t.add_argument("--source", help="where the file comes from: the recording and the original's name")
    t.add_argument("--strip-gps", action="store_true")
    t.add_argument("--from-original", type=Path, help="copy all metadata from this original first (read only)")
    t.add_argument("--yes", action="store_true", help="write; without it a dry run")
    p = sub.add_parser("preview", help="the JPEG inside a RAW file, to a work folder")
    p.add_argument("source", type=Path); p.add_argument("work", type=Path); p.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    return {"read": cmd_read, "check": cmd_check, "tag": cmd_tag, "preview": cmd_preview}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
