"""media-archive: one media folder shown in a Heim's Media Archive. A thumbnail of every picture and film in it goes
to R2, and the folder's gallery document is written. The folder itself stays where it is, and nothing in it is touched.

    python media_archive.py <folder> --doc <archive document.md> [--title "..."] [--source "..."] [--kind Original]
        [--limit N] [--storage <address>] [--repo <owner/repo>] [--dry]

Thumbnails are made the way image-to-glass makes them (same module), put under the document's image folder in R2.
A manifest in the staging folder remembers each file's size and time, so a run again sends only what is new or changed.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "image-to-glass"))
import image_to_glass as itg  # noqa: E402

THUMB_EDGE = 480
IMAGES = itg.READABLE
VIDEOS = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm", ".mts"}
SKIP = {"desktop.ini", "thumbs.db", ".ds_store"}


def drive_label(folder: Path) -> str:
    """The folder as a person names it: from the shared drive or My Drive on, else the full path."""
    parts = folder.resolve().parts
    for i, p in enumerate(parts):
        if p in ("Shared drives", "My Drive") and i + 1 < len(parts):
            return "/".join(parts[i + 1:])
    return folder.resolve().as_posix()


def video_frame(path: Path) -> bytes:
    """A frame a second in (the first frame of a short clip), as PNG, read without copying the film."""
    for at in ("1", "0"):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", at, "-i", str(path), "-frames:v", "1", "-vf", f"scale={THUMB_EDGE}:-2",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout
    raise itg.ImageError("ffmpeg could not read a frame")


def file_sha(path: Path, size: int) -> str:
    """The image's sha as image-to-glass takes it (the whole file); a film's from its first 4 MB and its size."""
    h = hashlib.sha256()
    if path.suffix.lower() in VIDEOS:
        with path.open("rb") as f:
            h.update(f.read(4 * 1024 * 1024))
        h.update(str(size).encode())
    else:
        h.update(path.read_bytes())
    return h.hexdigest()[:12]


def heading(rel: str) -> str:
    return rel.replace("/", " / ")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--doc", type=Path, required=True, help="the folder's gallery document in the Heim's repo")
    ap.add_argument("--title", default="", help="the gallery's title, else the folder's name")
    ap.add_argument("--source", default="", help="where the folder lies, as a person names it (else from the path)")
    ap.add_argument("--kind", default="Original", help="the Typ: line of every card (Original, Skiss, Referens)")
    ap.add_argument("--limit", type=int, default=0, help="only the first N files (a test)")
    ap.add_argument("--storage", default="")
    ap.add_argument("--repo", default="")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    src = a.folder
    if not src.is_dir():
        print(f"media-archive: not a folder: {src}", file=sys.stderr)
        return 2
    doc = a.doc.resolve()
    try:
        t = itg.target_for(doc, storage=a.storage, repo=a.repo, dry=a.dry)
    except itg.ImageError as e:
        print(f"media-archive: {e}", file=sys.stderr)
        return 2
    if not t.storage and not a.dry:
        print("media-archive: no storage Worker (storage.previews: in the floor plan, or --storage)", file=sys.stderr)
        return 2
    folder_repo, folder_rel = itg.image_folder(t.root, doc)
    stage = t.staging / folder_repo
    stage.mkdir(parents=True, exist_ok=True)
    manifest_path = stage / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    natural = lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s.lower())]  # noqa: E731, 2 before 10
    files = sorted(
        (p for p in src.rglob("*") if p.is_file() and p.name.lower() not in SKIP and p.suffix.lower() in IMAGES | VIDEOS),
        key=lambda p: (len(p.relative_to(src).parts) > 1, natural(p.relative_to(src).as_posix())),
    )
    skipped = sum(1 for p in src.rglob("*") if p.is_file() and p.suffix.lower() not in IMAGES | VIDEOS and p.name.lower() not in SKIP)
    if a.limit:
        files = files[: a.limit]

    items, failed, sent, names = [], [], 0, set()
    for i, p in enumerate(files, 1):
        rel = p.relative_to(src).as_posix()
        st = p.stat()
        known = manifest.get(rel)
        film = p.suffix.lower() in VIDEOS
        if known and known["size"] == st.st_size and known["mtime"] == int(st.st_mtime) and known.get("sent"):
            items.append(known | {"rel": rel})
            names.add(known["name"])
            continue
        try:
            sha = file_sha(p, st.st_size)
            if film:
                im = itg.open_image(video_frame(p))
            else:
                im = itg.open_image(p.read_bytes())
            w, h = im.size
            thumb = itg.webp(im, THUMB_EDGE, 75)
            name = itg.slug(str(Path(rel).with_suffix("")))
            if name in names:
                name = f"{name}-{sha[:6]}"
            names.add(name)
            (stage / f"{name}{itg.THUMB_SUFFIX}").write_bytes(thumb)
            if not a.dry:
                itg.put_r2(t, f"{folder_repo}/{name}{itg.THUMB_SUFFIX}", thumb)
                sent += 1
            entry = {"size": st.st_size, "mtime": int(st.st_mtime), "sha": sha, "name": name, "w": w, "h": h, "film": film, "sent": not a.dry}
            manifest[rel] = entry
            items.append(entry | {"rel": rel})
        except (itg.ImageError, OSError, Exception) as e:  # one file's failure never stops the folder
            failed.append(f"{rel}: {e}")
        if i % 10 == 0:
            print(f"  {i}/{len(files)}", flush=True)
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

    source = a.source or drive_label(src)
    title = a.title or src.name
    pictures = sum(1 for x in items if not x["film"])
    films = len(items) - pictures
    lines = ["---", "lang: sv", "kind: media-archive", f"source: \"{source}\"", "---", f"# {title}", "",
             f"{pictures} bilder" + (f" och {films} filmer" if films else "") + f" i {source}. Mappen ligger kvar där den är; miniatyrerna ligger i R2.", ""]
    for x in items:
        thumb = f"{folder_rel}{x['name']}{itg.THUMB_SUFFIX}"
        alt = Path(x["rel"]).name
        lines += [f"### {heading(x['rel'])}", "",
                  f"![{itg.attr(alt).replace('[', '(').replace(']', ')')}]({thumb}){{original=\"drive:{itg.attr(x['rel'])}\" thumb=\"{thumb}\" sha=\"{x['sha']}\" size=\"{x['w']}x{x['h']}\"}}",
                  "", f"Typ: {'Film' if x['film'] else a.kind}.", ""]
    if not a.dry:
        doc.parent.mkdir(parents=True, exist_ok=True)
        doc.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    print(f"{'Dry run: ' if a.dry else ''}{len(items)} of {len(files)} in the gallery ({sent} thumbnails sent to R2), "
          f"{len(failed)} failed, {skipped} other files left out")
    for f in failed:
        print(f"  failed: {f}")
    print(f"document: {doc}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
