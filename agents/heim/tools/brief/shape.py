"""Does a folder made from a template still have the template's shape? Reads only (story 5.18).

The brief's shape is written here (decision 26's numbering, the glass's view.yaml); the shape of the impact map and of a
project is read from the template folder itself, so it cannot drift from it.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"
OLD_FOLDER = re.compile(r"^([A-D])-[A-Za-z][\w-]*$")
OLD_FOLDER_TO = {"A": "01-brief/", "B": "02-impact-map/"}
DOC = re.compile(r"^(\d\d)-.+\.md$")
KNOWN = {"01-brief.md", "view.yaml", "overview.html", "overview-script.md", "inputs", "README.md", "00-intake.md"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__"}


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def brief_shape(folder: Path) -> list[str]:
    """What is off the brief template in this folder, each with where to move what is there."""
    folder = Path(folder)
    m = OLD_FOLDER.match(folder.name)
    if m:
        to = OLD_FOLDER_TO.get(m.group(1))
        if not to:
            return [f"{folder.name} is the old lettered shape; move its documents to the template's folder for them"]
        return [f"{folder.name} is the old lettered shape; move its documents to {to}"
                + (" (01-brief.md, view.yaml, inputs/)" if m.group(1) == "A" else " (the impact map template)")]
    out = []
    names = {p.name for p in folder.iterdir()}
    docs = [n for n in names if DOC.match(n) and ".draft-" not in n]
    if "01-brief.md" not in names:
        found = ", ".join(sorted(n for n in names if not n.startswith("."))[:4]) or "nothing"
        out.append(f"01-brief.md is missing (here: {found}); the brief is written there by `brief.py new`")
    if "input" in names:
        out.append("input/ should be inputs/ (inputs/sources.md lists what the brief builds on)")
    view = folder / "view.yaml"
    if not view.is_file():
        out.append("view.yaml is missing; it names the presentation: `presentation: overview.html`")
    else:
        m = re.search(r"^presentation:[ \t]*(\S+)", _read(view), re.M)
        if not m:
            out.append("view.yaml names no presentation (`presentation: overview.html`)")
        elif not (folder / m.group(1)).is_file():
            out.append(f"view.yaml names {m.group(1)} but the folder has no such file")
    for n in sorted(docs):
        if not 0 <= int(DOC.match(n).group(1)) <= 29:
            out.append(f"{n} is numbered outside 00-29; the levels are why 00-09, what 10-19, how 20-29 (decision 26)")
    reason = _read(folder / "README.md") + _read(view)
    for n in sorted(names):
        if n.startswith(".") or n in KNOWN or (DOC.match(n) and 0 <= int(DOC.match(n).group(1)) <= 29) or ".draft-" in n:
            continue
        if n in ("input",) or n in reason:
            continue
        out.append(f"{n} is not in the brief template; a document goes in numbered by level, other material in inputs/ (or the README says why it is here)")
    return out


PITCH_DOCS = ("01-pitch.md", "10-term-sheet.md")
PITCH_KNOWN = {"01-pitch.md", "view.yaml", "overview.html", "overview-script.md", "presentation.html", "presentation-script.md",
               "inputs", "README.md"}


def pitch_shape(folder: Path) -> list[str]:
    """What is off a pitch folder (`00-pitch/`, the Heim's or a project's). It stands alone: no brief, no deck and no
    inputs are asked for; `01-pitch.md` is the pitch and the deck's script, the other documents are numbered 00-29 (HEI-22)."""
    folder = Path(folder)
    names = {p.name for p in folder.iterdir()}
    out = []
    if "01-pitch.md" not in names:
        out.append("01-pitch.md is missing; the pitch is written there (`brief.py new <folder> --quick`)")
    view = folder / "view.yaml"
    if view.is_file():
        m = re.search(r"^presentation:[ \t]*(\S+)", _read(view), re.M)
        if m and not (folder / m.group(1)).is_file():
            out.append(f"view.yaml names {m.group(1)} but the folder has no such file")
    reason = _read(folder / "README.md") + _read(view)
    for n in sorted(names):
        if n.startswith(".") or n in PITCH_KNOWN or ".draft-" in n:
            continue
        if DOC.match(n):
            if not 0 <= int(DOC.match(n).group(1)) <= 29:
                out.append(f"{n} is numbered outside 00-29; the levels are why 00-09, what 10-19, how 20-29 (decision 26)")
            continue
        if n not in reason:
            out.append(f"{n} is not in the pitch template; a document goes in numbered by level, other material in inputs/ (or the README says why it is here)")
    return out


def template_shape(folder: Path, kind: str) -> list[str]:
    """A folder made from a template folder holds every file and folder the template has, read from the template itself."""
    tpl = TEMPLATES / kind
    have = {p.name for p in Path(folder).iterdir()}
    return [f"{n} is missing; the {kind} template has it" for n in sorted(p.name for p in tpl.iterdir()) if n not in have]


SUB_HEIM_MACHINERY = ("AGENTS.md", "CLAUDE.md", ".heimai/users", ".heimai/06-sessions", ".heimai/sessions", ".heimai/tasks/inbox.md")


def _plan(folder: Path) -> Path:
    return Path(folder) / ".heimai" / "heimai.yaml"


def sub_heim_shape(folder: Path) -> list[str]:
    """A sub-Heim (heim-scaffold sub-heim): its own floor plan with `parent:`, named by the parent's `sections:`, and none of a
    Heim's machinery unless its floor plan asks for its own users (HEI-233, story 5.21 AC4)."""
    folder = Path(folder).resolve()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "heim-floor"))
    import floor  # type: ignore
    try:
        cfg = floor.read_yaml(_plan(folder))
    except floor.FloorError as e:
        return [f"the floor plan cannot be read: {e}"]
    out = []
    for key in ("name", "parent"):
        if not cfg.get(key):
            out.append(f"`{key}:` is missing in the floor plan")
    parent = (folder / str(cfg["parent"])).resolve() if cfg.get("parent") else None
    pplan = _plan(parent) if parent else None
    if parent and not (pplan.is_file() or (parent / "heim.yaml").is_file()):
        out.append(f"`parent: {cfg['parent']}` does not reach a Heim (no floor plan there)")
    elif parent:
        pcfg = floor.read_yaml(pplan if pplan.is_file() else parent / "heim.yaml")
        named = [(parent / str(x if isinstance(x, str) else (x or {}).get("path", ""))).resolve()
                 for key in ("sections", "brands") for x in (pcfg.get(key) or []) if x]
        if folder not in named:
            out.append("the parent's floor plan does not name this folder under `sections:` (the glass finds a sub-Heim only there)")
    own = bool(cfg.get("users"))
    for rel in SUB_HEIM_MACHINERY:
        if (folder / rel).exists() and not own:
            out.append(f"{rel} is a Heim's machinery; a sub-Heim uses its parent's (`--own-users` keeps its own)")
    return out


def kind_of(folder: Path):
    """Which template a folder was made from: by its marker file, the folder's name for the old lettered shape."""
    folder = Path(folder)
    if re.search(r"^parent:[ \t]*\S", _read(_plan(folder)), re.M):
        return "sub-heim"
    if OLD_FOLDER.match(folder.name) and folder.name[0] in "AB":
        return "brief"
    if folder.name == "01-brief" or (folder / "01-brief.md").is_file():
        return "brief"
    if re.match(r"^(\d+-)?pitch$", folder.name, re.I) and (folder / "01-pitch.md").is_file():
        return "pitch"
    if (folder / "impact-map.yaml").is_file():
        return "impact-map"
    if (folder / "feature.yaml").is_file() and (folder / "00-intake.md").is_file():
        return "project"
    return None


def shape(folder: Path, kind: str | None = None) -> list[str]:
    folder = Path(folder)
    kind = kind or kind_of(folder)
    if kind == "brief":
        return brief_shape(folder)
    if kind == "pitch":
        return pitch_shape(folder)
    if kind == "sub-heim":
        return sub_heim_shape(folder)
    if kind in ("impact-map", "project"):
        return template_shape(folder, kind)
    return []


def find(root: Path) -> list[Path]:
    """Every template folder under root: a brief folder, an impact map, a project."""
    out = []
    def walk(d: Path, depth: int) -> None:
        try:
            entries = sorted(d.iterdir())
        except OSError:
            return
        if depth and kind_of(d) and not (d.parent.name == "templates" or "templates" in d.parts):
            out.append(d)
            if kind_of(d) == "brief":
                return
        if depth < 9:
            for e in entries:
                if e.is_dir() and e.name not in SKIP_DIRS and not (e.name.startswith(".") and e.name not in (".heimai",)):
                    walk(e, depth + 1)
    walk(Path(root), 0)
    return out
