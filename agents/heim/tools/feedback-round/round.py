#!/usr/bin/env python3
"""Write a feedback round as a sub-process with its points, in the Heim's or a project's tasks/.

    processes [--project P] [--heim DIR] [--json]
    new   --parent <process.md> --round <round-document.md> [--owner freya] [--due YYYY-MM-DD] [--yes]
    add   <sub-process.md> --text "..." [--link <doc#anchor>] [--weight High|Medium|Low]
    set   <sub-process.md> <n> --status open|done|skipped [--note "..."] [--when "..."]
    list  <sub-process.md> [--json]

The sub-process is <parent folder>/<parent name>/feedback-<date>-<slug>.md, in the
ordinary process format (HeimAI's docs/reference/process-files.md): one point per
numbered section (`## 1. Title`) of the round document, written from
templates/feedback-round.md, and a row in the parent's History. `new` writes only with
--yes and never overwrites. Folders come from the floor plan (../heim-floor/floor.py).
See tool.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "heim-floor"))
import floor  # noqa: E402

STATUSES = ("open", "done", "skipped")
WEIGHTS = ("High", "Medium", "Low")
NOT_PROCESSES = {"inbox.md", "field.md"}
SECTION = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")
WEIGHT = re.compile(r"^\*\*Weight:\*\*\s*(\w+)", re.IGNORECASE)


class Refused(Exception):
    pass


# ---------- small helpers ----------

def today() -> str:
    return dt.date.today().isoformat()


def slugify(text: str, limit: int = 40) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:limit].strip("-") or "round"


def anchor(heading: str) -> str:
    """GitHub's anchor for a heading: lowercase, punctuation dropped, spaces to hyphens."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def rel_link(from_file: Path, to_file: Path) -> str:
    return os.path.relpath(to_file.resolve(), from_file.resolve().parent).replace("\\", "/")


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def row(values: list[str]) -> str:
    return "| " + " | ".join(v.replace("|", "\\|") for v in values) + " |"


def front_matter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    return floor.parse_flat_yaml(text[3:end]) if end > 0 else {}


def table_span(lines: list[str], section: str) -> tuple[int, int, int] | None:
    """(the header line, the first row, the line after the last row) of the table in ## section."""
    start = next((i for i, l in enumerate(lines) if l.strip().lower() == f"## {section}"), None)
    if start is None:
        return None
    i = start + 1
    while i < len(lines) and not lines[i].strip().startswith("|"):
        if lines[i].startswith("## "):
            return None
        i += 1
    if i >= len(lines):
        return None
    header, j = i, i + 2
    while j < len(lines) and lines[j].strip().startswith("|"):
        j += 1
    return header, i + 2, j


def history_row(lines: list[str], what: str, note: str = "") -> list[str]:
    """The lines with one row added to ## History, fitted to its columns; a History is made if missing."""
    span = table_span(lines, "history")
    if span is None:
        at = next((i for i, l in enumerate(lines) if l.strip().lower() == "## script"), len(lines))
        block = ["## History", "| Date | What | Note |", "|---|---|---|", row([today(), what, note]), ""]
        return lines[:at] + block + lines[at:]
    header, _, end = span
    cols = [c.lower() for c in cells(lines[header])]
    values = []
    for k, c in enumerate(cols):
        if k == 0 or "date" in c:
            values.append(today())
        elif c in ("what", "status", "event") or (k == 1 and "what" not in cols):
            values.append(what)
        elif "note" in c:
            values.append(note)
        else:
            values.append("")
    if "note" not in cols and note:
        values[1 if len(values) > 1 else 0] += f" ({note})"
    return lines[:end] + [row(values)] + lines[end:]


# ---------- the Heim's tasks ----------

def tasks_folders(f) -> list[Path]:
    value = getattr(f, "tasks", None) or f.config.get("tasks")
    base = f.root if f.format == 2 else f.heimdocs
    entries = value if isinstance(value, list) else [value or (".heimai/tasks/" if f.format == 2 else "tasks/")]
    out: list[Path] = []
    for e in entries:
        if isinstance(e, Path):
            p = e
        else:
            prefix = re.split(r"[*?\[]", str(e))[0]
            p = base / prefix
            if p.suffix == ".md":
                p = p.parent
        p = p.resolve()
        if p not in out:
            out.append(p)
    for pf in f.projects:
        if pf.is_dir():
            for d in sorted(pf.iterdir()):
                if (d / "tasks").is_dir() and (d / "tasks").resolve() not in out:
                    out.append((d / "tasks").resolve())
    return out


def in_tasks(path: Path, f) -> bool:
    try:
        parts = path.resolve().relative_to(f.root).parts
    except ValueError:
        return False
    return "tasks" in parts[:-1]


def process_head(path: Path) -> tuple[str, str, str]:
    """(title, field, owner) from the first heading and the line under it."""
    title, field, owner = path.stem, "", ""
    for line in path.read_text(encoding="utf-8").splitlines()[:6]:
        if line.startswith("# ") and title == path.stem:
            title = line[2:].strip()
        m = re.search(r"Field:\s*([^·]+)", line)
        if m:
            field = m.group(1).strip()
        m = re.search(r"Owner:\s*([^·]+)", line)
        if m:
            owner = m.group(1).strip()
    return title, field, owner


# ---------- the round document ----------

def read_round(path: Path) -> tuple[dict, list[dict]]:
    text = path.read_text(encoding="utf-8")
    fm = front_matter(text)
    points: list[dict] = []
    for line in text.splitlines():
        m = SECTION.match(line)
        if m:
            heading = line[3:].strip()
            points.append({"n": int(m.group(1)), "title": m.group(2).strip(), "anchor": anchor(heading), "weight": ""})
            continue
        m = WEIGHT.match(line.strip())
        if m and points:
            points[-1]["weight"] = m.group(1).capitalize()
    return fm, points


# ---------- commands ----------

def load(a):
    start = None
    for attr in ("parent", "process"):
        v = getattr(a, attr, None)
        if v and Path(v).exists():
            start = Path(v).resolve().parent
    return floor.load(start=start, heim=a.heim)


def cmd_processes(f, a) -> int:
    folders = tasks_folders(f)
    if a.project:
        folders = [p for p in folders if p.parent.name == a.project]
        if not folders:
            raise Refused(f"the project {a.project!r} has no tasks/ folder")
    found = []
    for folder in folders:
        if folder.is_dir():
            for p in sorted(folder.rglob("*.md")):
                if p.name not in NOT_PROCESSES:
                    title, field, owner = process_head(p)
                    found.append({"path": f.rel(p), "title": title, "field": field, "owner": owner})
    if a.json:
        print(json.dumps({"tasks": [f.rel(p) for p in folders], "processes": found}, ensure_ascii=False, indent=2))
        return 0
    print("Tasks folders: " + ", ".join(f.rel(p) + ("" if p.is_dir() else " (missing)") for p in folders))
    for p in found:
        print(f"  {p['path']:60}  {p['title']}" + (f"  · {p['field']}" if p["field"] else "") + (f"  · {p['owner']}" if p["owner"] else ""))
    print(f"{len(found)} processes.")
    return 0


def cmd_new(f, a) -> int:
    parent, doc = Path(a.parent).resolve(), Path(a.round).resolve()
    if not parent.is_file() or parent.suffix != ".md" or parent.name in NOT_PROCESSES:
        raise Refused(f"{a.parent} is not a process file")
    if not in_tasks(parent, f):
        raise Refused(f"{a.parent} is not in a tasks/ folder of the Heim at {f.root}")
    if not doc.is_file():
        raise Refused(f"no round document at {a.round}")
    if a.due and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.due):
        raise Refused(f"--due {a.due!r} is not a date (YYYY-MM-DD)")
    fm, points = read_round(doc)
    if not points:
        raise Refused(f"{a.round} has no numbered points (`## 1. Title`); write the round from templates/feedback-round.md first")
    p_title, p_field, _ = process_head(parent)
    subject = str(fm.get("title") or doc.stem)
    subject = re.sub(r"^feedback:\s*", "", subject, flags=re.IGNORECASE)
    date = str(fm.get("date") or today())
    target = parent.parent / parent.stem / f"feedback-{date}-{slugify(subject)}.md"
    if target.exists():
        raise Refused(f"{f.rel(target)} exists; a round is never overwritten (add points with `add`)")
    link = rel_link(target, doc)
    rows = [row([f"{p['title']} ([{p['n']}]({link}#{p['anchor']}))", p["weight"], "next", "open"]) for p in points]
    script = ["export default {", f"  // a sub-process of {parent.stem}"]
    if a.due:
        script.append(f"  due: '{a.due}',")
    script += ["  prepare: '7d',", "};"]
    text = "\n".join([
        f"# Feedback: {subject}",
        f"Field: {p_field or parent.parent.name} · Owner: {a.owner}",
        "",
        f"A feedback round on {p_title}, {date}, with {len(points)} point{'s' if len(points) != 1 else ''}. "
        f"What was seen, the reviewer's words and the suggestions are in [the round]({link}). "
        "Fixed one point at a time, in the order the person picks.",
        "",
        "## Points",
        "| Point | Weight | When | Status |",
        "|---|---|---|---|",
        *rows,
        "",
        "## History",
        "| Date | What | Note |",
        "|---|---|---|",
        row([today(), f"Round opened with {len(points)} points", f"by {a.owner}"]),
        "",
        "## Script",
        "```js",
        *script,
        "```",
        "",
    ])
    sub_link = rel_link(parent, target)
    parent_lines = parent.read_text(encoding="utf-8").splitlines()
    new_parent = history_row(parent_lines, f"Feedback round opened: {len(points)} points ([{subject}]({sub_link}))")

    print(f"Heim:        {f.name}  ({f.root})")
    print(f"Parent:      {f.rel(parent)}  ({p_title})")
    print(f"Round:       {f.rel(doc)}")
    print(f"Sub-process: {f.rel(target)}")
    for p in points:
        print(f"  {p['n']:>3}  {p['title'][:60]:60}  {p['weight'] or '-'}")
    if not a.yes:
        print("Nothing written; add --yes to write the sub-process and the parent's History row.")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    parent.write_text("\n".join(new_parent) + "\n", encoding="utf-8")
    print(f"wrote {f.rel(target)}")
    print(f"added a History row to {f.rel(parent)}")
    return 0


def read_points(path: Path) -> tuple[list[str], tuple[int, int, int], list[str]]:
    if not path.is_file():
        raise Refused(f"no sub-process at {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    span = table_span(lines, "points")
    if span is None:
        raise Refused(f"{path.name} has no ## Points table")
    return lines, span, [c.lower() for c in cells(lines[span[0]])]


def cmd_add(f, a) -> int:
    path = Path(a.process).resolve()
    lines, (header, first, end), cols = read_points(path)
    if not a.text.strip():
        raise Refused("the point's text is empty")
    if a.weight and a.weight.capitalize() not in WEIGHTS:
        raise Refused(f"--weight must be one of {', '.join(WEIGHTS)}")
    n = end - first + 1
    text = a.text.strip() + (f" ([{n}]({a.link}))" if a.link else "")
    values = []
    for c in cols:
        values.append(text if c == "point" else (a.weight or "").capitalize() if c == "weight"
                      else "next" if c == "when" else "open" if c == "status" else "")
    lines = lines[:end] + [row(values)] + lines[end:]
    lines = history_row(lines, f"Point {n} added: {a.text.strip()[:60]}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"added point {n} to {f.rel(path)}")
    return 0


def cmd_set(f, a) -> int:
    path = Path(a.process).resolve()
    lines, (header, first, end), cols = read_points(path)
    if a.status not in STATUSES:
        raise Refused(f"--status must be one of {', '.join(STATUSES)}")
    if not 1 <= a.n <= end - first:
        raise Refused(f"there is no point {a.n}; the round has {end - first}")
    i = first + a.n - 1
    values = cells(lines[i])
    i_status = next((k for k, c in enumerate(cols) if "status" in c), None)
    i_when = next((k for k, c in enumerate(cols) if "when" in c), None)
    if i_status is None:
        raise Refused("the Points table has no Status column")
    before = values[i_status]
    values[i_status] = a.status
    if a.when is not None and i_when is not None:
        values[i_when] = a.when
    lines[i] = row(values)
    title = re.sub(r"\s*\(\[\d+\]\([^)]*\)\)\s*$", "", values[0])
    lines = history_row(lines, f"Point {a.n} {a.status}: {title[:60]}", a.note or "")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"point {a.n}: {before} -> {a.status}  ({title[:60]})")
    statuses = [cells(lines[k])[i_status] for k in range(first, end)]
    if all(s in ("done", "skipped") for s in statuses):
        parent = path.parent.parent / (path.parent.name + ".md")
        if parent.is_file():
            plines = history_row(parent.read_text(encoding="utf-8").splitlines(),
                                 f"Feedback round closed: [{path.stem}]({rel_link(parent, path)})")
            parent.write_text("\n".join(plines) + "\n", encoding="utf-8")
            print(f"Every point is done or skipped: the round is closed, and {f.rel(parent)} has a History row.")
        else:
            print("Every point is done or skipped: the round is closed.")
    else:
        print(f"{statuses.count('open')} open, {statuses.count('done')} done, {statuses.count('skipped')} skipped.")
    return 0


def cmd_list(f, a) -> int:
    path = Path(a.process).resolve()
    lines, (header, first, end), cols = read_points(path)
    rows = [dict(zip(cols, cells(lines[k]))) for k in range(first, end)]
    if a.json:
        print(json.dumps({"process": f.rel(path), "points": rows}, ensure_ascii=False, indent=2))
        return 0
    print(f"{f.rel(path)}")
    for n, r in enumerate(rows, 1):
        print(f"  {n:>3}  {r.get('status', ''):8} {r.get('weight', ''):7} {r.get('point', '')[:80]}")
    st = [r.get("status", "") for r in rows]
    print(f"{st.count('open')} open, {st.count('done')} done, {st.count('skipped')} skipped.")
    return 0


def main() -> int:
    floor.utf8_stdout()
    ap = argparse.ArgumentParser(description="A feedback round as a sub-process with points (see tool.md).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("processes")
    s.add_argument("--project")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("new")
    s.add_argument("--parent", required=True, help="the process the round goes under")
    s.add_argument("--round", required=True, help="the round document, from templates/feedback-round.md")
    s.add_argument("--owner", default="Freya")
    s.add_argument("--due")
    s.add_argument("--yes", action="store_true", help="write; without it, only show")
    s = sub.add_parser("add")
    s.add_argument("process")
    s.add_argument("--text", required=True)
    s.add_argument("--link")
    s.add_argument("--weight")
    s = sub.add_parser("set")
    s.add_argument("process")
    s.add_argument("n", type=int)
    s.add_argument("--status", required=True)
    s.add_argument("--note")
    s.add_argument("--when")
    s = sub.add_parser("list")
    s.add_argument("process")
    s.add_argument("--json", action="store_true")
    for p in sub.choices.values():
        p.add_argument("--heim", help="the Heim's folder (default: the nearest at or above here)")
    a = ap.parse_args()
    try:
        f = load(a)
        return {"processes": cmd_processes, "new": cmd_new, "add": cmd_add, "set": cmd_set, "list": cmd_list}[a.cmd](f, a)
    except Refused as e:
        print(f"Refused: {e}", file=sys.stderr)
        return 1
    except (floor.FloorError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
