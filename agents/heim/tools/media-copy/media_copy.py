"""Copies media from a memory card or an inbox into a recording, without ever overwriting anything.

    python media_copy.py scan <source>
    python media_copy.py cameras <source> --gear <user.md> [<user.md> ...]
    python media_copy.py check <source> [--photographer "<name>"]
    python media_copy.py space <source> [--work <work folder>]
    python media_copy.py register <user.md> --serial <no> --make <make> --model <model> --person <person> --name <camera>
    python media_copy.py sort <source> <project folder> <date>-<place> --gear <user.md> [...] [--from ...] [--to ...] [--move] [--yes]
    python media_copy.py copy <source> <target> [--from "YYYY-MM-DD HH:MM"] [--to "YYYY-MM-DD HH:MM"] [--model <model>] [--serial <no>] [--move] [--yes]

scan      lists the media in the source: count per type, cameras, and the sessions (a new line after more than
          45 minutes without a file), so the agent can propose how the day splits into places.
copy      shows the plan (a dry run) and copies with --yes. Each file is copied to a .part file, checked against the
          source's sha256 and then renamed. A file that already exists with the same content is skipped. A file that
          exists with other content is a collision: it is not copied, and the script ends with exit code 2. Every
          copied file gets a row in <recording>/ingest.csv.
          --move moves instead, from an inbox: on the same drive the file is renamed, otherwise it is copied,
          checked and removed from the inbox. A file that already exists with the same content is removed from the
          inbox. --move is refused against a memory card (exit code 6).
cameras   the cameras in the source (make, model, serial, file count) against the gear in people's soul files
          (the table under ## GEAR in users/<user>/user.md): person and name, or UNKNOWN. Exit code 3 if one is unknown.
check     each camera's metadata: photographer and copyright (Artist, Copyright), owner (OwnerName), serial, time zone
          (OffsetTimeOriginal), the clock (a time in the future or long ago), a locked white balance, Photo Style for
          photos and video, and the video's bit depth (a warning at 8 bits). Says what is missing or wrong, so the
          person can set it in the camera. Exit code 4 when something needs setting.
space     chooses the way of working by free space. The need is the material's size times three (originals,
          previews and proxies, renders) plus 20 GB. direct: the cloud drive's cache has room; copy straight into the
          project's media folder, make it available offline, and work there. external: work in the work folder
          (--work, or HEIM_WORK) and upload each finished step; the drive uploads through its cache, so one upload may
          not be larger than the free space there. Exit code 5 if neither has room.
register  adds or updates a camera in a person's user.md, in the table under ## GEAR (created if missing).
sort      copies a recording (a time window) to <project folder>/<date>-<place>/original/<person>-<camera>/ for each
          camera, with person and camera from the gear. Unknown cameras are skipped (exit code 3).

The time comes from exiftool (DateTimeOriginal, else CreateDate), else the file's modification time.
A camera is recognized by SerialNumber (or InternalSerialNumber); phones, which have none, by make and model.

Exit codes: 0 done, or a dry run without collisions; 1 a copy did not match its source, nothing more was copied;
2 collisions, or bad arguments; 3 a camera is in nobody's gear; 4 the camera's metadata needs setting; 5 no room;
6 --move against a memory card.
"""
import argparse, csv, datetime as dt, hashlib, json, os, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

MEDIA = {".rw2", ".raw", ".dng", ".cr3", ".cr2", ".nef", ".arw", ".raf", ".orf",
         ".jpg", ".jpeg", ".heic", ".hif", ".png", ".tif", ".tiff",
         ".mp4", ".mov", ".mts", ".m2ts", ".avi", ".mxf", ".braw",
         ".wav", ".mp3", ".m4a", ".aac"}
VIDEO = {".mp4", ".mov", ".mts", ".m2ts"}
GAP = dt.timedelta(minutes=45)
MAC, WIN = sys.platform == "darwin", sys.platform == "win32"
TAGS = {}   # every exiftool field per file, from the latest meta()


def files(src: Path):
    """The originals: not proxies, cleaned versions, unfinished .part files or what lies in a file's own folder."""
    # Sony cards: video in PRIVATE/M4ROOT/CLIP; the camera's thumbnails (THMBNL) and proxy clips (SUB) are not originals
    return sorted(p for p in src.rglob("*") if p.is_file() and p.suffix.lower() in MEDIA
                  and ".proxy." not in p.name and "-cleaned" not in p.name and not p.name.endswith(".part")
                  and not {"THMBNL", "SUB"} & set(p.parts)
                  and p.parent.name != p.stem and not p.name.startswith(p.parent.name + "."))


def is_card(src: Path) -> bool:
    """A memory card or a camera in storage mode: DCIM (or Sony's PRIVATE/M4ROOT) at the source or its drive's root."""
    src = src.resolve()
    for p in [src, *src.parents]:
        if (p / "DCIM").is_dir() or (p / "PRIVATE" / "M4ROOT").is_dir() or p.name.upper() == "DCIM":
            return True
    return False


def meta(paths):
    """Time and camera per file, in one exiftool run."""
    out = {}
    if paths and shutil.which("exiftool"):
        # The file list goes through an argument file: many long paths overflow the Windows command line.
        with tempfile.NamedTemporaryFile("w", suffix=".args", delete=False, encoding="utf-8") as f:
            f.write("\n".join(str(p) for p in paths))
        args = ["exiftool", "-json", "-q", "-DateTimeOriginal", "-CreateDate", "-Make", "-Model", "-SerialNumber",
                "-InternalSerialNumber", "-Artist", "-Copyright", "-OwnerName", "-OffsetTimeOriginal", "-WhiteBalance",
                "-PhotoStyle", "-ClipMainClipContentEssenceListVideoBitDepth",
                "-charset", "filename=utf8", "-@", f.name]
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
        os.unlink(f.name)
        for row in json.loads(r.stdout or "[]"):
            out[Path(row["SourceFile"]).resolve()] = row
    result = {}
    for p in paths:
        row = out.get(p.resolve(), {})
        when = None
        for key in ("DateTimeOriginal", "CreateDate"):
            v = str(row.get(key, ""))[:19]
            try:
                when = dt.datetime.strptime(v, "%Y:%m:%d %H:%M:%S")
                break
            except ValueError:
                pass
        if when is None:
            when = dt.datetime.fromtimestamp(p.stat().st_mtime)
        result[p] = (when, str(row.get("Model", "unknown")))
        TAGS[p] = row
    return result


def serial(row) -> str:
    return str(row.get("SerialNumber") or row.get("InternalSerialNumber") or "").strip()


def camera_key(row):
    """(serial, make, model): the camera that wrote the file."""
    return serial(row), str(row.get("Make", "")).strip(), str(row.get("Model", "unknown")).strip()


COLS = ["serial", "make", "model", "person", "camera", "checked", "notes"]
HEADER = "| serial | make | model | person | camera | checked | notes |"


def read_register(paths):
    """The gear in people's soul files: the table under ## GEAR in users/<user>/user.md. Several files are read together."""
    rows = []
    for path in ([paths] if isinstance(paths, Path) else paths):
        if not path.exists():
            continue
        in_table = False
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else None
            if cells and cells[0].lower() == "serial":
                in_table = True
                continue
            if not cells:
                in_table = False
                continue
            if in_table and len(cells) >= 5 and not set("".join(cells)) <= set("-: "):
                rows.append(dict(zip(COLS, cells + [""] * len(COLS))))
    return rows


def lookup(reg, key):
    sn, make, model = key
    if sn:
        hit = [r for r in reg if r["serial"] == sn]
        if hit:
            return hit[0]
    hit = [r for r in reg if not r["serial"] and r["model"].lower() == model.lower()]
    return hit[0] if len(hit) == 1 else None


def groups(ps):
    out = {}
    for p in ps:
        out.setdefault(camera_key(TAGS.get(p, {})), []).append(p)
    return out


def sha256(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def scan(src: Path):
    ps = files(src)
    if not ps:
        print(f"No media files in {src}")
        return 0
    m = meta(ps)
    print(f"{len(ps)} files, {sum(p.stat().st_size for p in ps) / 1e9:.1f} GB in {src}")
    print("Types:   " + ", ".join(f"{k} {v}" for k, v in Counter(p.suffix.lower() for p in ps).most_common()))
    print("Cameras: " + ", ".join(f"{k} {v}" for k, v in Counter(c for _, c in m.values()).most_common()))
    ordered = sorted(m.items(), key=lambda kv: kv[1][0])
    start = prev = ordered[0][1][0]
    count = 0
    print("Sessions (a new line after more than 45 minutes without a file):")
    for p, (when, _) in ordered:
        if when - prev > GAP:
            print(f"  {start:%Y-%m-%d %H:%M} to {prev:%H:%M}  {count} files")
            start, count = when, 0
        prev, count = when, count + 1
    print(f"  {start:%Y-%m-%d %H:%M} to {prev:%H:%M}  {count} files")
    return 0


def copy(src: Path, dest: Path, t_from, t_to, model, move: bool, apply: bool, sn=None, ps=None, m=None):
    if move and is_card(src):
        print(f"Refused: {src} is a memory card. A card is copied, never moved; run again without --move.")
        return 6
    if ps is None:
        ps = files(src)
        m = meta(ps)
    chosen = [p for p in ps if (t_from is None or m[p][0] >= t_from) and (t_to is None or m[p][0] <= t_to)
              and (model is None or m[p][1] == model) and (sn is None or serial(TAGS.get(p, {})) == sn)]
    plan, same, clash = [], [], []
    for p in chosen:
        target = dest / p.name
        if target.exists():
            (same if target.stat().st_size == p.stat().st_size and sha256(target) == sha256(p) else clash).append(p)
        else:
            plan.append(p)
    names = Counter(p.name for p in plan)
    clash += [p for p in plan if names[p.name] > 1]
    plan = [p for p in plan if names[p.name] == 1]

    verb = "moved" if move else "copied"
    print(f"To {dest}")
    print(f"  to be {verb}: {len(plan)} files, {sum(p.stat().st_size for p in plan) / 1e9:.2f} GB")
    print(f"  already there (same content, skipped): {len(same)}")
    print(f"  collisions (same name, other content, not copied): {len(clash)}")
    for p in clash:
        print(f"    COLLISION {p}")
    if not apply:
        print("Dry run. Run again with --yes to copy.")
        return 2 if clash else 0

    dest.mkdir(parents=True, exist_ok=True)
    same_drive = move and os.path.splitdrive(src.resolve())[0].lower() == os.path.splitdrive(dest.resolve())[0].lower()
    recording = dest.parent.parent if dest.parent.name == "original" else dest
    log = recording / "ingest.csv"
    new_log = not log.exists()
    done = 0
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["when", "action", "file", "source", "taken", "camera", "bytes", "sha256"])
        for i, p in enumerate(plan, 1):
            target, part = dest / p.name, dest / (p.name + ".part")
            digest, size = sha256(p), p.stat().st_size
            if target.exists():
                print(f"COLLISION during the copy: {target} appeared. Skipped.")
                clash.append(p)
                continue
            if same_drive:
                os.rename(p, target)
            else:
                shutil.copy2(p, part)
                if sha256(part) != digest:
                    part.unlink()
                    print(f"ERROR: the copy of {p} does not match the original. Stopped.")
                    return 1
                os.replace(part, target)
                if move:
                    p.unlink()
            when, cam = m[p]
            w.writerow([dt.datetime.now().isoformat(timespec="seconds"), verb, target.relative_to(recording).as_posix(),
                        str(p), when.isoformat(), cam, size, digest])
            done += 1
            if i % 50 == 0:
                print(f"  {i}/{len(plan)}")
        if move:
            for p in same:
                p.unlink()
    print(f"Done: {done} files {verb} and checked against sha256. Log: {log}")
    return 2 if clash else 0


def cameras(src: Path, register):
    ps = files(src)
    m = meta(ps)
    reg = read_register(register)
    unknown = 0
    for key, fs in sorted(groups(ps).items(), key=lambda kv: -len(kv[1])):
        hit = lookup(reg, key)
        who = f"{hit['person']}-{hit['camera']}" if hit else "UNKNOWN, register it first"
        unknown += hit is None
        when = sorted(m[p][0] for p in fs)
        print(f"{key[1]} {key[2]} serial {key[0] or '-'}: {len(fs)} files, {when[0]:%Y-%m-%d %H:%M} to {when[-1]:%Y-%m-%d %H:%M} -> {who}")
    return 3 if unknown else 0


def check(src: Path, photographer=None):
    """Each camera's metadata: what is missing or wrong, and what the person should set."""
    ps = files(src)
    m = meta(ps)
    now = dt.datetime.now()
    problems = 0

    def count(rows, tag):
        return Counter(str(r.get(tag, "")).strip() for r in rows if str(r.get(tag, "")).strip())

    for key, fs in groups(ps).items():
        stills = [TAGS.get(p, {}) for p in fs if p.suffix.lower() not in VIDEO | {".wav"}]
        vids = [TAGS.get(p, {}) for p in fs if p.suffix.lower() in VIDEO]
        imgs = stills or vids
        first = lambda tag: next((str(r[tag]).strip() for r in imgs if str(r.get(tag, "")).strip()), "")
        notes, info = [], []
        artist, copyright_, owner = first("Artist"), first("Copyright"), first("OwnerName")
        if not artist:
            notes.append("the photographer (Artist) is not set")
        elif photographer and photographer.lower() not in artist.lower():
            notes.append(f"the photographer is '{artist}', not {photographer}")
        if not copyright_:
            notes.append("the copyright (Copyright) is not set")
        if not key[0] and key[1].lower() not in ("apple", "samsung", "google"):
            notes.append("no serial number in the files; the camera cannot be told from an identical one")
        if not first("OffsetTimeOriginal"):
            notes.append("no time zone in the files (OffsetTimeOriginal); set the time zone in the camera")
        locked = {k: v for k, v in count(stills, "WhiteBalance").items() if not k.lower().startswith("auto")}
        if locked:
            notes.append("white balance was locked on " + ", ".join(f"{k} ({v} files)" for k, v in locked.items())
                         + "; choose Auto (AWB) unless it was meant. RAW can be corrected, JPEG has the colour baked in")
        styles_p, styles_v = count(stills, "PhotoStyle"), count(vids, "PhotoStyle")
        if styles_p or styles_v:
            info.append("  Photo Style: photos " + (", ".join(f"{k} ({v})" for k, v in styles_p.items()) or "-")
                        + "; video " + (", ".join(f"{k} ({v})" for k, v in styles_v.items()) or "-"))
        bits = count(vids, "ClipMainClipContentEssenceListVideoBitDepth")
        eight = {k: v for k, v in bits.items() if k.startswith("8")}
        if eight:
            notes.append(f"{sum(eight.values())} clips are recorded in 8 bits; set 10 bits (Rec Quality)")
        if vids and bits:
            info.append("  video: " + ", ".join(f"{k} bits ({v})" for k, v in bits.items())
                        + "; white balance " + ", ".join(f"{k} ({v})" for k, v in count(vids, "WhiteBalance").items()))
        times = sorted(m[p][0] for p in fs)
        if times[-1] > now + dt.timedelta(minutes=10):
            notes.append(f"the clock is ahead: the latest file is from {times[-1]:%Y-%m-%d %H:%M}, in the future")
        if times[0].year < 2015:
            notes.append(f"the clock is probably not set: {times[0]:%Y-%m-%d}")
        problems += bool(notes)
        print(f"{key[1]} {key[2]} serial {key[0] or '-'} ({len(fs)} files): photographer '{artist or '-'}', "
              f"copyright '{copyright_ or '-'}', owner '{owner or '-'}'")
        for line in info:
            print(line)
        for n in notes:
            print(f"  - {n}")
        if not notes:
            print("  the metadata looks right")
    return 4 if problems else 0


def existing(p: Path) -> Path:
    """The nearest folder that exists (free space is measured there, also for an external disk on a Mac)."""
    while not p.exists() and p != p.parent:
        p = p.parent
    return p


def drive_cache() -> Path:
    """Google Drive for desktop's local cache, which fills when files are made available offline."""
    if MAC:
        return Path.home() / "Library" / "Application Support" / "Google" / "DriveFS"
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Google" / "DriveFS"


def space(src: Path, work: Path | None):
    gb = 1024 ** 3
    size = sum(p.stat().st_size for p in files(src))
    need = size * 3 + 20 * gb
    cache = drive_cache()
    cache_free = shutil.disk_usage(existing(cache)).free
    work = work or (Path(os.environ["HEIM_WORK"]) if os.environ.get("HEIM_WORK") else None)
    work_free = shutil.disk_usage(existing(work)).free if work else 0
    print(f"The material: {size / gb:.1f} GB, needed with margin: {need / gb:.1f} GB")
    print(f"The drive's cache ({cache}): {cache_free / gb:.1f} GB free")
    print(f"The work folder ({work}): {work_free / gb:.1f} GB free" if work else "The work folder: none given (--work or HEIM_WORK)")
    if cache_free >= need:
        print("mode: direct (copy into the project's media folder, make it available offline, work there)")
        return 0
    if work_free >= need:
        print(f"mode: external (work in {work}, upload each finished step; at most {cache_free / gb:.0f} GB per upload)")
        return 0
    print("mode: not enough room in either; free some space or connect an external disk")
    return 5


def register_camera(path: Path, sn, make, model, person, name, note=""):
    """Writes the camera into the person's user.md, in the table under ## GEAR. The rest of the file is not touched."""
    row = f"| {sn} | {make} | {model} | {person} | {name} | {dt.date.today():%Y-%m-%d} | {note} |"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    head = next((i for i, l in enumerate(lines) if l.startswith("|") and l.strip("| ").lower().startswith("serial")), None)
    if head is None:
        lines += ["", "## GEAR",
                  "Cameras and equipment, read by every agent. Viska recognizes a camera by the serial number in its files.",
                  "", HEADER, "|---|---|---|---|---|---|---|"]
        head = len(lines) - 2
    end = head + 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    replaced = False
    for i in range(head + 2, end):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if (sn and cells[0] == sn) or (not sn and not cells[0] and len(cells) > 2 and cells[2].lower() == model.lower()):
            lines[i], replaced = row, True
    if not replaced:
        lines.insert(end, row)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(("updated in " if replaced else "registered in ") + f"{path}: {row}")
    return 0


def sort(src: Path, project: Path, shoot: str, register, t_from, t_to, move: bool, apply: bool):
    if move and is_card(src):
        print(f"Refused: {src} is a memory card. A card is copied, never moved; run again without --move.")
        return 6
    ps = files(src)
    m = meta(ps)
    reg = read_register(register)
    worst = 0
    for key, fs in groups(ps).items():
        inside = [p for p in fs if (t_from is None or m[p][0] >= t_from) and (t_to is None or m[p][0] <= t_to)]
        if not inside:
            continue
        hit = lookup(reg, key)
        if not hit:
            print(f"UNKNOWN camera {key[1]} {key[2]} serial {key[0] or '-'}: {len(inside)} files skipped; "
                  "register it in its owner's user.md first")
            worst = max(worst, 3)
            continue
        code = copy(src, project / shoot / "original" / f'{hit["person"]}-{hit["camera"]}', t_from, t_to, None,
                    move, apply, None, inside, m)
        worst = max(worst, code)
    return worst


def when_arg(s):
    try:
        return dt.datetime.strptime(s, "%Y-%m-%d %H:%M") if s else None
    except ValueError:
        sys.exit(f"Not a time: {s!r}; write YYYY-MM-DD HH:MM")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="what is in the source"); s.add_argument("source", type=Path)
    k = sub.add_parser("cameras", help="the cameras against people's gear")
    k.add_argument("source", type=Path); k.add_argument("--gear", type=Path, nargs="+", required=True)
    h = sub.add_parser("check", help="the cameras' metadata"); h.add_argument("source", type=Path); h.add_argument("--photographer")
    sp = sub.add_parser("space", help="direct or external, by free space"); sp.add_argument("source", type=Path); sp.add_argument("--work", type=Path)
    r = sub.add_parser("register", help="add a camera to a person's gear"); r.add_argument("user_md", type=Path)
    for f in ("--serial", "--make", "--model", "--person", "--name", "--note"):
        r.add_argument(f, default="")
    o = sub.add_parser("sort", help="copy a recording, one folder per person and camera")
    o.add_argument("source", type=Path); o.add_argument("project", type=Path)
    o.add_argument("shoot", help="<date>-<place>"); o.add_argument("--gear", type=Path, nargs="+", required=True)
    o.add_argument("--from", dest="t_from"); o.add_argument("--to", dest="t_to")
    o.add_argument("--move", action="store_true"); o.add_argument("--yes", action="store_true", help="copy; without it a dry run")
    c = sub.add_parser("copy", help="copy into one folder")
    c.add_argument("source", type=Path); c.add_argument("dest", type=Path)
    c.add_argument("--from", dest="t_from"); c.add_argument("--to", dest="t_to"); c.add_argument("--model"); c.add_argument("--serial")
    c.add_argument("--move", action="store_true"); c.add_argument("--yes", action="store_true", help="copy; without it a dry run")
    a = ap.parse_args()
    src = getattr(a, "source", None)
    if src is not None and not src.exists():
        print(f"The source does not exist: {src}")
        return 2
    if a.cmd == "scan":
        return scan(a.source)
    if a.cmd == "cameras":
        return cameras(a.source, a.gear)
    if a.cmd == "check":
        return check(a.source, a.photographer)
    if a.cmd == "space":
        return space(a.source, a.work)
    if a.cmd == "register":
        return register_camera(a.user_md, a.serial, a.make, a.model, a.person, a.name, a.note)
    if a.cmd == "sort":
        return sort(a.source, a.project, a.shoot, a.gear, when_arg(a.t_from), when_arg(a.t_to), a.move, a.yes)
    return copy(a.source, a.dest, when_arg(a.t_from), when_arg(a.t_to), a.model, a.move, a.yes, a.serial)


if __name__ == "__main__":
    sys.exit(main())
