#!/usr/bin/env python3
"""Google Drive for desktop: what is kept on this computer (decision 28).

Reads Drive for desktop's own metadata database, read-only. Nothing is written, and no MCP
server is started: Drive's MCP server is switched off by Google for most accounts
(`enable_mcp_ipc_server: false` in its feature config) and has no offline tool anyway.

    python gdrive.py pinned                 the folders made available offline, and how many files
    python gdrive.py status <path> [...]    for each path: offline, cached or online only
    python gdrive.py accounts               the Drive accounts and their database on this computer

Paths are as Explorer shows them: G:\\My Drive\\..., G:\\Shared drives\\<drive>\\...
"offline" = marked "Available offline" (kept, never evicted). "cached" = a copy happens to be on
the computer now, and may be evicted. "online only" = opening it downloads it.

Making a file available offline has no command in Drive for desktop; it is done in Explorer
(right-click > Offline access > Available offline), or by keeping the files in a folder Drive mirrors.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from pathlib import Path, PureWindowsPath

ROOT_NAMES = {"My Drive": "My Drive"}  # the title Drive gives the root of My Drive


def drivefs_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "Google" / "DriveFS"
    return Path.home() / "Library" / "Application Support" / "Google" / "DriveFS"


def accounts() -> list[Path]:
    base = drivefs_dir()
    return sorted(p for p in base.iterdir() if p.is_dir() and p.name.isdigit() and (p / "metadata_sqlite_db").exists()) if base.exists() else []


def mount_letter() -> str:
    """The drive letter from Drive's own preferences (Windows), default G."""
    if sys.platform != "win32":
        return ""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\DriveFS") as k:
            prefs = json.loads(winreg.QueryValueEx(k, "PerAccountPreferences")[0])
        return prefs["per_account_preferences"][0]["value"].get("mount_point_path", "G")
    except Exception:
        return "G"


class Drive:
    def __init__(self, account: Path):
        db = account / "metadata_sqlite_db"
        self.c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        self.c.text_factory = bytes  # some values are binary; titles are decoded below
        self.parent = dict(self.c.execute("select item_stable_id, parent_stable_id from stable_parents"))
        self.title = {s: (v.decode("utf-8", "replace") if isinstance(v, bytes) else v)
                      for s, v in self.c.execute("select item_stable_id, value from item_properties where key='local-title'")}
        # shared drives the account no longer has mounted (left, removed or hidden)
        self.inactive = {s for s, v in self.c.execute("select item_stable_id, value from item_properties where key='td-active'") if v == 0}
        self.children: dict[tuple, int] = {}
        for s, p in self.parent.items():
            self.children[(p, (self.title.get(s) or "").casefold())] = s
        self.roots = {(self.title.get(s) or "").casefold(): s for s in self.title if s not in self.parent}

    def props(self, s: int) -> dict:
        return {k.decode() if isinstance(k, bytes) else k: v
                for k, v in self.c.execute("select key, value from item_properties where item_stable_id=?", (s,))}

    def path(self, s: int) -> str:
        parts, seen, root = [], set(), None
        while s is not None and s not in seen:
            seen.add(s)
            parts.append(self.title.get(s) or "?")
            root, s = s, self.parent.get(s)
        parts.reverse()
        letter = mount_letter()
        if parts and parts[0] == "My Drive":
            return "\\".join([f"{letter}:", *parts])
        if root in self.inactive:
            return "\\".join(["(shared drive no longer mounted)", *parts])
        if parts and parts[0] != "?":
            return "\\".join([f"{letter}:", "Shared drives", *parts])
        return "\\".join(["(shared with me)", *parts[1:]])

    def find(self, path: str) -> int | None:
        parts = list(PureWindowsPath(path).parts)
        if parts and parts[0].endswith(":\\"):
            parts = parts[1:]
        if parts[:1] == ["Shared drives"]:
            parts = parts[1:]
        if not parts:
            return None
        s = self.roots.get(parts[0].casefold())
        for name in parts[1:]:
            if s is None:
                return None
            s = self.children.get((s, name.casefold()))
        return s

    def state(self, s: int) -> str:
        chain, cur = [], s
        while cur is not None:
            chain.append(cur)
            cur = self.parent.get(cur)
        p = self.props(s)
        if p.get("pinned") == 1 or any(self.props(a).get("explicitly-pinned-folder") == 1 for a in chain):
            return "offline"
        if self.c.execute("select is_folder from items where stable_id=?", (s,)).fetchone() == (1,):
            return "not offline"  # a folder: its files may still be cached one by one
        if "content-entry" in p:
            return "cached"
        return "online only"

    def pinned(self) -> list[tuple[str, int]]:
        out = []
        for (s,) in self.c.execute("select item_stable_id from item_properties where key='explicitly-pinned-folder' and value=1"):
            out.append((self.path(s), s))
        return sorted(out)

    def pinned_file_count(self) -> int:
        return self.c.execute("select count(*) from item_properties where key='pinned' and value=1").fetchone()[0]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    accs = accounts()
    if not accs:
        sys.exit("Google Drive for desktop is not set up on this computer (no DriveFS account folder).")
    cmd = args[0]
    if cmd == "accounts":
        for a in accs:
            print(f"{a.name}  {a / 'metadata_sqlite_db'}")
        return
    for a in accs:
        d = Drive(a)
        if cmd == "pinned":
            rows = d.pinned()
            print(f"{len(rows)} folders available offline, {d.pinned_file_count()} items marked offline in all (account {a.name}):")
            for p, _ in rows:
                print(f"  {p}")
        elif cmd == "status":
            for path in args[1:]:
                s = d.find(path)
                print(f"{'not found in Drive' if s is None else d.state(s):12}  {path}")
        else:
            sys.exit(f"unknown command {cmd}; see --help")


if __name__ == "__main__":
    main()
