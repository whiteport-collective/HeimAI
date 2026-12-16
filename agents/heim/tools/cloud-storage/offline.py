#!/usr/bin/env python3
"""Which cloud folders a session keeps on the computer, and freeing them when nobody needs them (HEI-52).

A session lists the folders it keeps available offline under `offline:` in its session file:

    offline:
      - G:\\My Drive\\Clients\\Acme\\Video

    python offline.py need <session file> <folder> [...]   check, make available offline, write under offline:
    python offline.py release <session file> [--yes]        free each listed folder no other active session lists
    python offline.py round [--yes]                          free every offline folder no active session lists (the Lighthouse's round)
    python offline.py list                                   what each active session lists, and what the round would free

Without --yes, release and round only print what they would free. Making and freeing a folder is Explorer's menu on
Windows (shell-menu.ps1); on macOS Drive has no command either, so the folder is named and the person sets it in Finder.
Small files are never listed: Drive fetches them when they are opened.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "heim-floor"))

STALE_DAYS = 3   # an active session file untouched this long is a session that died; it no longer holds a folder
SKIP = {".git", "node_modules", ".venv", "__pycache__"}


def norm(p: str) -> str:
    return p.strip().strip("\"'").replace("/", "\\").rstrip("\\").lower()


def covers(a: str, b: str) -> bool:
    """a is b, or a folder above b."""
    a, b = norm(a), norm(b)
    return a == b or b.startswith(a + "\\")


def front_matter(text: str) -> tuple[list[str], list[str]]:
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                return lines[1:i], lines[i + 1:]
    return [], lines


def listed(fm: list[str]) -> list[str]:
    """The folders under `offline:`, as a block list or inline `[a, b]`."""
    out, inside = [], False
    for line in fm:
        if not line.startswith((" ", "\t")) and not line.startswith("- "):
            key, _, val = line.partition(":")
            inside = key.strip().lower() == "offline"
            if inside and val.strip():
                v = val.strip()
                if v.startswith("[") and v.endswith("]"):
                    out += [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
                inside = False
        elif inside and line.strip().startswith("-"):
            item = line.strip()[1:].strip().strip("\"'")
            if item:
                out.append(item)
    return out


def with_listed(fm: list[str], folders: list[str]) -> list[str]:
    """The front matter with `offline:` rewritten to the folders (the key stays, empty, when there are none)."""
    out, skipping, done = [], False, False
    block = ["offline:"] + [f"  - {f}" for f in folders]
    for line in fm:
        top = not line.startswith((" ", "\t")) and not line.startswith("- ")
        if top:
            skipping = line.partition(":")[0].strip().lower() == "offline"
            if skipping:
                out += block
                done = True
                continue
        elif skipping:
            continue
        out.append(line)
    if not done:
        out += block
    return out


def status_of(fm: list[str]) -> str:
    for line in fm:
        k, _, v = line.partition(":")
        if k.strip().lower() == "status":
            return v.strip().lower()
    return ""


def active_sessions(roots: list[Path], now: float | None = None) -> list[tuple[Path, list[str]]]:
    """Every `*-active.md` session file under the roots that is still running, with the folders it lists."""
    now = now if now is not None else time.time()
    found = []
    for root in roots:
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for f in files:
                if not f.endswith("-active.md"):
                    continue
                p = Path(dirpath) / f
                if now - p.stat().st_mtime > STALE_DAYS * 86400:
                    continue
                fm, _ = front_matter(p.read_text(encoding="utf-8", errors="replace"))
                if status_of(fm) in ("active", "pågår"):
                    found.append((p, listed(fm)))
    return found


def protected(folder: str, holders: list[str]) -> bool:
    """A folder is held when a holder is it, is inside it, or is a folder above it."""
    return any(covers(h, folder) or covers(folder, h) for h in holders)


def to_free(pinned: list[str], sessions: list[tuple[Path, list[str]]], keep: list[str], own: Path | None = None) -> list[str]:
    """The offline folders nobody holds: not in another active session's list (`own` is left out of the count), and not
    under the Heim's keep list."""
    holders = [f for p, fs in sessions if own is None or p.resolve() != own.resolve() for f in fs]
    return [p for p in pinned if not protected(p, holders) and not any(covers(k, p) for k in keep)]


def keep_list(heim: str | None) -> list[str]:
    """`offline_keep:` in the Heim's floor plan: small, often-read folders (thumbnails) that stay offline."""
    try:
        import floor
        f = floor.load(heim=heim)
        for name in ("heimai.yaml", "heim.yaml"):
            for base in (f.root / ".heimai", f.root):
                if (base / name).exists():
                    v = floor.read_yaml(base / name).get("offline_keep")
                    if isinstance(v, list):
                        return [str(x) for x in v]
                    if isinstance(v, str):
                        return [x.strip() for x in v.split(",") if x.strip()]
    except Exception:
        pass
    return []


def roots_of(a) -> list[Path]:
    if a.sessions:
        return [Path(s).resolve() for s in a.sessions]
    try:
        import floor
        return [floor.load(heim=a.heim).root]
    except Exception:
        return [Path.cwd()]


def drive():
    import gdrive
    accs = gdrive.accounts()
    if not accs:
        return []
    return [gdrive.Drive(x) for x in accs]


def pinned_folders() -> list[str]:
    return sorted({p for d in drive() for p, _ in d.pinned()})


def set_offline(folder: str, on: bool) -> bool:
    """Available offline / Online only through Explorer's menu (Windows). False where nothing can do it from here."""
    if sys.platform != "win32":
        print(f"  set {folder!r} {'Available offline' if on else 'Online only'} in Finder (Drive has no command for it)")
        return False
    item = "Available offline" if on else "Online only"
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "shell-menu.ps1"),
                        "-Path", folder, "-Item", item], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  could not set {folder}: {(r.stderr or r.stdout).strip()[:200]}")
    return r.returncode == 0


def read_session(path: Path) -> tuple[list[str], list[str]]:
    return front_matter(path.read_text(encoding="utf-8"))


def write_session(path: Path, fm: list[str], body: list[str]) -> None:
    path.write_text("---\n" + "\n".join(fm) + "\n---\n" + "\n".join(body), encoding="utf-8", newline="\n")


def cmd_need(a) -> int:
    path = Path(a.session)
    fm, body = read_session(path)
    have = listed(fm)
    states = {}
    try:
        for d in drive():
            for f in a.folders:
                s = d.find(f)
                if s is not None:
                    states[f] = d.state(s)
    except Exception as e:
        print(f"could not read Drive's database: {e}")
    for f in a.folders:
        st = states.get(f, "unknown")
        print(f"{st:12}  {f}")
        if st != "offline" and not set_offline(f, True) and sys.platform == "win32":
            continue
        if not any(norm(f) == norm(h) for h in have):
            have.append(f)
    write_session(path, with_listed(fm, have), body)
    print(f"offline: {len(have)} folder(s) listed in {path.name}")
    return 0


def cmd_release(a) -> int:
    path = Path(a.session)
    fm, body = read_session(path)
    mine = listed(fm)
    others = [(p, fs) for p, fs in active_sessions(roots_of(a)) if p.resolve() != path.resolve()]
    held = [f for f in mine if protected(f, [h for _, fs in others for h in fs])]
    free = [f for f in mine if f not in held]
    for f in held:
        print(f"kept (another active session lists it)  {f}")
    for f in free:
        print(f"{'freeing' if a.yes else 'would free'}  {f}")
        if a.yes:
            set_offline(f, False) if sys.platform == "win32" else None
    if a.yes:
        write_session(path, with_listed(fm, held), body)
    return 0


def cmd_round(a) -> int:
    sessions = active_sessions(roots_of(a))
    free = to_free(pinned_folders(), sessions, a.keep or keep_list(a.heim))
    for f in free:
        print(f"{'freeing' if a.yes else 'would free'}  {f}")
        if a.yes:
            set_offline(f, False)
    print(f"offline round: {len(free)} folder(s) {'freed' if a.yes else 'to free'}, {len(sessions)} active session(s) held their lists")
    return 0


def cmd_list(a) -> int:
    sessions = active_sessions(roots_of(a))
    for p, fs in sessions:
        print(f"{p.name}: {', '.join(fs) or '(none)'}")
    keep = a.keep or keep_list(a.heim)
    print("keep list:", ", ".join(keep) or "(none)")
    print("would free:", ", ".join(to_free(pinned_folders(), sessions, keep)) or "(none)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("need")
    n.add_argument("session")
    n.add_argument("folders", nargs="+")
    r = sub.add_parser("release")
    r.add_argument("session")
    for name in ("round", "list"):
        sub.add_parser(name)
    for p in sub.choices.values():
        p.add_argument("--yes", action="store_true", help="free for real (release, round)")
        p.add_argument("--sessions", action="append", help="a folder to search for active session files (repeatable; default: the Heim)")
        p.add_argument("--heim")
        p.add_argument("--keep", action="append", help="a keep-list folder (default: offline_keep: in the floor plan)")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    return {"need": cmd_need, "release": cmd_release, "round": cmd_round, "list": cmd_list}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
