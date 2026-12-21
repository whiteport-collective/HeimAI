"""Put pictures into a lightbox (a Media Archive gallery or an action's Media) as candidates in their piece's folder.

Usage: python lightbox.py add <document.md> <file> [<file> ...] --piece <heading> [--text "..."] [--kind AI-bild]
                              [--title "..."] [--originals <the Heim's drive folder>] [--mark "<note>"] [--refresh] [--dry]

A piece is a folder (where-things-lie, "A piece as a folder"; Mårten, 2026-12-17): `### <piece>` with its `Typ:` line
and text, then a `#### <ID>` per candidate, the ID being the file's name without its extension. Each file goes
through image-to-glass (the original to the Heim's drive at the document's mirrored path, the glass version and the
thumbnail to R2), and its block is put under its own `#### <ID>` at the end of the piece's folder. A piece not there yet
is added at the end of the document; a document that does not exist is made as a gallery with `--title`. A candidate
already there by its ID is left, or with `--refresh` gets the new block. With `--mark`, each candidate added gets an entry
in the repo's `.heimai/decide.yaml` with the note, so the glass draws it in yellow until the agent takes the entry out
(Mårten, 2026-12-18, translated: "marks in yellow the ones that are new, the same way we mark new text"). The `Valt:` and
`Bortvalda:` lines are the person's, never written here. Prints one JSON line per file. Exit 0 done, 1 a file failed,
2 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path


def image_to_glass():
    """image-to-glass, the tool beside this one."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "image-to-glass"))
    import image_to_glass as itg  # noqa: E402

    return itg


def add_candidate(body: str, piece: str, cid: str, block: str, kind: str, text: str, refresh: bool = False) -> tuple[str, bool]:
    """The document with `#### <cid>` and its block at the end of `### <piece>`'s folder; (body, changed). A candidate
    already there is left, or with `refresh` gets the new block in place of its first image block."""
    lines = body.rstrip("\n").split("\n")
    start = next((i for i, l in enumerate(lines) if re.fullmatch(rf"###\s+{re.escape(piece)}\s*#*\s*", l)), -1)
    if start < 0:
        start = len(lines) + 1
        lines += ["", f"### {piece}", "", f"Typ: {kind}."]
        if text:
            lines += ["", text]
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"#{1,3}\s", lines[i])), len(lines))
    at = next((i for i in range(start, end) if re.fullmatch(rf"####\s+{re.escape(cid)}\s*#*\s*", lines[i])), -1)
    if at >= 0:
        img = next((i for i in range(at + 1, end) if lines[i].startswith("![") or lines[i].startswith("#")), -1)
        if not refresh or img < 0 or lines[img].startswith("#") or lines[img] == block:
            return body, False
        lines[img] = block
        return "\n".join(lines) + "\n", True
    while end > start + 1 and lines[end - 1] == "":
        end -= 1
    lines[end:end] = ["", f"#### {cid}", "", block]
    return "\n".join(lines) + "\n", True


def taken_by_other(body: str, piece: str, cid: str, sha: str) -> bool:
    """Whether `#### <cid>` is already in `### <piece>` with another picture (another sha): an ID taken, never overwritten
    or skipped in silence (found 2026-12-19, when a new round's branden-01 would have met the old one)."""
    lines = body.split("\n")
    start = next((i for i, l in enumerate(lines) if re.fullmatch(rf"###\s+{re.escape(piece)}\s*#*\s*", l)), -1)
    if start < 0:
        return False
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"#{1,3}\s", lines[i])), len(lines))
    at = next((i for i in range(start, end) if re.fullmatch(rf"####\s+{re.escape(cid)}\s*#*\s*", lines[i])), -1)
    if at < 0:
        return False
    old = next((re.search(r'sha="([0-9a-f]+)"', lines[i]) for i in range(at + 1, end) if lines[i].startswith("![")), None)
    return bool(old) and old.group(1) != sha


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def with_marks(decide: str, path: str, ids: list[str], note: str) -> str:
    """`.heimai/decide.yaml` with an entry per ID on `path`; an entry already there for the same path and ID is kept once."""
    have = set(re.findall(r"path:\s*(\S+)\s*\n\s*quote:\s*\"?([^\"\n]+)\"?", decide))
    entries = [f"  - path: {path}\n    quote: {yaml_str(i)}\n    note: {yaml_str(note)}\n" for i in ids if (path, i) not in have]
    if not entries:
        return decide
    base = decide.strip()
    if not base or re.fullmatch(r"passages:\s*\[\s*\]", base):
        return "passages:\n" + "".join(entries)
    return decide.rstrip("\n") + "\n" + "".join(entries)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a_ = sub.add_parser("add")
    a_.add_argument("document", type=Path)
    a_.add_argument("files", nargs="+", type=Path)
    a_.add_argument("--piece", required=True, help="the piece's heading, its folder (Molnet, Kullarna, Fotot av Mårten)")
    a_.add_argument("--text", default="", help="the piece's description, only when the piece is new")
    a_.add_argument("--kind", default="AI-bild", help="the piece's Typ: line, only when the piece is new")
    a_.add_argument("--title", default="", help="the gallery's title, only when the document is new")
    a_.add_argument("--originals", default="", help="the Heim's drive folder on this computer (else HEIM_ORIGINALS)")
    a_.add_argument("--mark", default="", help="a note: mark each candidate added in yellow in .heimai/decide.yaml")
    a_.add_argument("--refresh", action="store_true", help="a candidate already there gets the new block")
    a_.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    doc = a.document.resolve()
    if not doc.exists() and not a.title:
        print("The document does not exist: give --title to make it as a gallery", file=sys.stderr)
        return 2
    itg = image_to_glass()
    # The storage Worker refuses Python-urllib's own User-Agent (403, found 2026-12-17).
    opener = urllib.request.build_opener()
    opener.addheaders = [("User-Agent", "heim-lightbox/0.1")]
    urllib.request.install_opener(opener)
    try:
        t = itg.target_for(doc, a.originals, dry=a.dry)
    except itg.ImageError as e:
        print(str(e), file=sys.stderr)
        return 2
    body = doc.read_text(encoding="utf-8") if doc.exists() else f"---\nlang: sv\nkind: media-archive\n---\n# {a.title}\n"
    failed, added_ids = False, []
    for f in a.files:
        cid = f.stem
        try:
            data = f.read_bytes()
            sha = itg.hashlib.sha256(data).hexdigest()[:12]
            if not a.refresh and taken_by_other(body, a.piece, cid, sha):
                raise itg.ImageError(f"the ID {cid} is already in {a.piece} with another picture: give the file another name")
            made = itg.make(t, doc, data, f.name, alt=cid, caption=cid)
        except (itg.ImageError, OSError) as e:
            print(json.dumps({"file": str(f), "error": str(e)[:300]}, ensure_ascii=False))
            failed = True
            continue
        body, changed = add_candidate(body, a.piece, cid, made["block"], a.kind, a.text, a.refresh)
        if changed:
            added_ids.append(cid)
        print(json.dumps({"file": str(f), "id": cid, "piece": a.piece, "changed": changed, "uploaded": made["uploaded"], "original": made["original"]}, ensure_ascii=False))
    if not a.dry:
        doc.write_text(body, encoding="utf-8")
        if a.mark and added_ids:
            decide = t.root / ".heimai" / "decide.yaml"
            old = decide.read_text(encoding="utf-8") if decide.exists() else ""
            decide.write_text(with_marks(old, doc.relative_to(t.root).as_posix(), added_ids, a.mark), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
