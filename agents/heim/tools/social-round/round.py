"""The ravens' round: Munin places what each profile's reading holds in its project and asks the owner about the rest;
Hugin proposes, posts what a Post click approved and carries out the cases approved in the glass.

  python round.py run   [--readings <folder>] [--force] [--commit]
  python round.py take  <handed case .json> [--issue HEI-123] [--commit]
  python round.py cases [--status new] [--json]
  python round.py propose <case> --text "…" | --file <text file> [--commit]
  python round.py posts [--due] [--computer <name>] [--json]
  python round.py claim <post.md> [--computer <name>] [--commit]
  python round.py blocked <post.md> --why "…" [--computer <name>] [--commit]
  python round.py posted <post.md> --address <url> [--screenshot <file name>] [--issue HEI-123] [--commit]
  python round.py approved [--json]
  python round.py carry <case> [--issue HEI-123] [--commit]
  python round.py carried <case> --receipt <screenshot> [--address <url>] [--issue HEI-123] [--commit]
  python round.py due

Every command takes --heim <the owner's Heim> (default: the Heim at or above the current folder) and
--repos <the folder the Heims' checkouts lie in> (default: the folder the owner's Heim lies in).
Where things lie: heimdocs/04-projects/ravens/where-things-lie.md. What each may write: munin-mandate, hugin-mandate.
The tool's file: tool.md beside this script.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "heim-floor"))
import floor  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "chain"))
import chain as chainmod  # noqa: E402

try:
    import yaml
except ImportError:  # the instructions hold lists of maps, which the flat reader cannot
    yaml = None

NUMBERS = ["read_at", "views", "likes", "shares", "comments"]
CSV_HEADER = ["seen", "at", "kind", "by", "name", "profile", "id", "count", "state", "text", "link"]   # the post's CSV (where-things-lie)
CASE_STATUSES = ["new", "proposed", "approved", "done", "ignored"]
DEFAULT_PACE = "4h"
POSTS = "posts"   # marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md and .csv: a post is two files (where-things-lie)


class RoundError(Exception):
    pass


# ---------- small files ----------

def front(path: Path) -> tuple[dict, str]:
    """(front matter, body) of a markdown file; ({}, text) without front matter."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    if yaml is None:
        return floor.parse_flat_yaml(m.group(1)), m.group(2)
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        raise RoundError(f"{path}: the front matter is not valid YAML: {e}") from e
    return (data if isinstance(data, dict) else {}), m.group(2)


def set_front_value(text: str, key: str, value: str) -> str:
    """The front matter's top-level `key:` set to value; nothing else in the file changes."""
    m = re.match(r"^(---\r?\n)(.*?)(\r?\n---)", text, re.S)
    if not m:
        return text
    head = m.group(2)
    line = f"{key}: {value}"
    if re.search(rf"^{re.escape(key)}:.*$", head, re.M):
        head = re.sub(rf"^{re.escape(key)}:.*$", lambda _: line, head, count=1, flags=re.M)
    else:
        head = f"{head}\n{line}"
    return m.group(1) + head + m.group(3) + text[m.end():]


def q(value) -> str:
    """A YAML scalar, quoted so any text is safe."""
    return json.dumps("" if value is None else str(value), ensure_ascii=False)


def slug(text: str, words: int = 6) -> str:
    plain = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    parts = re.findall(r"[a-z0-9]+", plain)[:words]
    return "-".join(parts) or "post"


def safe_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", str(value)).strip("-")[:80] or "case"


# A dry run (`run --dry-run`, `take --dry-run`) writes nothing: no record, no numbers, no case, no status, as the
# tool promises; only the log lines and the asks are printed. Set by the command before the reading is taken.
DRY = False


def write_new(path: Path, text: str) -> None:
    if DRY:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def parse_pace(value) -> timedelta:
    m = re.fullmatch(r"\s*(\d+)\s*([mhd])\s*", str(value or DEFAULT_PACE))
    if not m:
        raise RoundError(f"pace {value!r} is not like 30m, 4h or 1d")
    n, unit = int(m.group(1)), m.group(2)
    return timedelta(minutes=n) if unit == "m" else timedelta(hours=n) if unit == "h" else timedelta(days=n)


# ---------- the owner's Heim, the projects Hugin and Munin follow ----------

@dataclass
class Project:
    key: str
    repo: Path              # the Heim's checkout the project lies in
    folder: Path            # the project's folder
    marketing: Path         # its marketing/ folder: campaigns/, actions/, channels/ and posts/ (where-things-lie)
    match: list[str] = field(default_factory=list)


@dataclass
class Owner:
    floor: floor.Floor
    ravens: Path            # Hugin's and Munin's folder in the owner's Heim
    queue: Path             # the owner's queue.md
    instructions: dict
    projects: dict[str, Project]
    profiles: list[dict]
    pace: timedelta


def marketing_of(folder: Path) -> Path:
    """A project's marketing folder: `marketing:` in its feature.yaml, else in its own floor plan, else marketing/
    (where-things-lie section 1; a path from the project's folder, so it can be numbered, e.g. 03-social-media/)."""
    for plan in (folder / "feature.yaml", folder / ".heimai" / "heimai.yaml", folder / "heimai.yaml", folder / "heim.yaml"):
        if plan.is_file():
            value = floor.read_yaml(plan).get("marketing")
            if value:
                # A floor plan's paths are from its Heim's root: the folder a `.heimai/` holding it lies in.
                base = plan.parent.parent if plan.name != "feature.yaml" and plan.parent.name == ".heimai" else folder
                return (base / str(value)).resolve()
    return folder / "marketing"


def post_records(p: Project) -> list[Path]:
    """Every post record in the project's marketing/posts/<yyyy>/<mm>/<stem>.md, published, sent to Hugin or found; never
    anything in actions/ (an action and its versions per channel are no post), and no one-folder post (<name>/post.md)."""
    return sorted(f for f in p.marketing.glob(f"{POSTS}/[0-9][0-9][0-9][0-9]/[0-9][0-9]/*.md") if f.is_file())


def stem_dir(rec: Path) -> Path:
    """The folder named like the post's stem, beside the record: case files, receipts, subtitles (made only when needed)."""
    return rec.with_suffix("")


def csv_of(rec: Path) -> Path:
    """The post's CSV, beside the record, with the same stem."""
    return rec.with_suffix(".csv")


def is_post_record(p: Project, path: Path) -> bool:
    """path is marketing/posts/<yyyy>/<mm>/<stem>.md in the project."""
    try:
        parts = path.relative_to(p.marketing.resolve()).parts
    except ValueError:
        return False
    return (len(parts) == 4 and parts[0] == POSTS and parts[1].isdigit() and len(parts[1]) == 4
            and parts[2].isdigit() and len(parts[2]) == 2 and parts[3].endswith(".md"))


def is_case(p: Project, path: Path) -> bool:
    """path is a case in the project: marketing/posts/<yyyy>/<mm>/<stem>/<id>.md, beside its post's record (a mention too,
    in its found post)."""
    try:
        parts = path.relative_to(p.marketing.resolve()).parts
    except ValueError:
        return False
    return (len(parts) == 5 and parts[0] == POSTS and parts[1].isdigit() and len(parts[1]) == 4
            and parts[2].isdigit() and len(parts[2]) == 2 and parts[4].endswith(".md")
            and (path.parent.parent / f"{parts[3]}.md").is_file())


def channel_name(platform: str, account: str) -> str:
    """A channel's name, `<platform>-<account>` in lowercase (`linkedin-alex-berg`): its document in channels/."""
    return slug(f"{platform} {account}", words=99)


def stem_taken(rec: Path) -> bool:
    return rec.exists() or csv_of(rec).exists() or stem_dir(rec).exists()


def post_record(p: Project, day: str, platform: str, name: str) -> Path:
    """marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<name>.md, with -2, -3 and so on on the slug when the stem is
    taken (by a record, its CSV or its folder)."""
    base = f"{day}-{platform.lower()}-{name}"
    where = p.marketing / POSTS / day[:4] / day[5:7]
    rec, n = where / f"{base}.md", 2
    while stem_taken(rec):
        rec, n = where / f"{base}-{n}.md", n + 1
    return rec


def queue_of(f: floor.Floor) -> Path:
    """queue.md in the floor plan's tasks folder; a list of globs means the default folder (story 7.5)."""
    tasks = f.config.get("tasks")
    if isinstance(tasks, str) and tasks.strip() and not any(c in tasks for c in "*?"):
        base = f.root if f.format == 2 else f.heimdocs
        return (base / tasks).resolve() / "queue.md"
    return (f.root / ".heimai" / "tasks" if f.format == 2 else f.heimdocs / "tasks") / "queue.md"


def load_owner(heim: str | None, repos: str | None) -> Owner:
    try:
        f = floor.load(heim=heim)
    except floor.FloorError as e:
        raise RoundError(str(e)) from e
    base = f.root if f.format == 2 else f.heimdocs
    ravens = (base / str(f.config.get("ravens") or (".heimai/ravens/" if f.format == 2 else "ravens/"))).resolve()
    path = ravens / "instructions.md"
    if not path.is_file():
        raise RoundError(f"no instructions at {f.rel(path)}: Hugin and Munin follow nothing until the owner writes them")
    if yaml is None:
        raise RoundError("PyYAML is needed to read the ravens' instructions (pip install pyyaml)")
    data, _ = front(path)
    where = Path(repos).resolve() if repos else f.root.parent
    projects: dict[str, Project] = {}
    for p in data.get("projects") or []:
        key = str(p.get("key") or "").strip()
        if not key or not p.get("path"):
            raise RoundError(f"{f.rel(path)}: every project needs a key and a path")
        repo = f.root if not p.get("heim") or p.get("heim") in (f.root.name, f.name) else where / str(p["heim"])
        folder_ = (repo / str(p["path"])).resolve()
        projects[key] = Project(key, repo, folder_, marketing_of(folder_), [str(w) for w in p.get("match") or []])
    profiles = []
    for pr in data.get("profiles") or []:
        unknown = [k for k in pr.get("projects") or [] if k not in projects]
        if unknown:
            raise RoundError(f"{f.rel(path)}: the profile {pr.get('account')!r} names projects not listed: {', '.join(unknown)}")
        profiles.append(pr)
    return Owner(f, ravens, queue_of(f), data, projects, profiles, parse_pace(data.get("pace")))


def profile_of(owner: Owner, platform: str, account: str) -> dict | None:
    for pr in owner.profiles:
        if str(pr.get("platform", "")).lower() == platform.lower() and str(pr.get("account", "")) == account:
            return pr
    return None


def records(owner: Owner) -> dict[str, tuple[Project, Path]]:
    """Every post record in the projects Hugin and Munin follow, by its address."""
    out: dict[str, tuple[Project, Path]] = {}
    for p in owner.projects.values():
        for post in post_records(p):
            meta, _ = front(post)
            if meta.get("address"):
                out[str(meta["address"]).strip()] = (p, post)
    return out


def matches(project: Project, text: str) -> bool:
    low = (text or "").lower()
    for word in project.match:
        w = word.lower()
        if w.startswith("#") and w in low:
            return True
        if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low):
            return True
    return False


def place(owner: Owner, platform: str, account: str, text: str, address: str | None,
          known: dict[str, tuple[Project, Path]]) -> tuple[Project | None, str]:
    """The project a post or mention belongs to, or None and why (where-things-lie, munin-mandate)."""
    if address and address in known:
        return known[address][0], "its record"
    pr = profile_of(owner, platform, account)
    if not pr:
        return None, f"the profile {platform}/{account} is not in the instructions"
    keys = [k for k in pr.get("projects") or []]
    if len(keys) == 1:
        return owner.projects[keys[0]], "the profile's only project"
    hits = [owner.projects[k] for k in keys if matches(owner.projects[k], text)]
    if len(hits) == 1:
        return hits[0], "its words"
    if not hits:
        return None, "no project's words are in it"
    return None, "the words of several projects are in it: " + ", ".join(h.key for h in hits)


# ---------- what one round writes ----------

@dataclass
class Round:
    owner: Owner
    now: datetime
    source: str                                   # the reading's or the handed case's name, the receipt
    raven: str = "munin"                          # whose step this is: munin reads and places, hugin acts
    log: list[str] = field(default_factory=list)
    asks: list[tuple[str, str]] = field(default_factory=list)   # (key, line)
    touched: dict[Path, set[Path]] = field(default_factory=dict)
    counts: dict[str, int] = field(default_factory=lambda: {"posts": 0, "records": 0, "numbers": 0, "cases": 0, "asked": 0})

    def stamp(self) -> str:
        return self.now.strftime("%Y-%m-%d %H:%M")

    def wrote(self, repo: Path, path: Path) -> None:
        self.touched.setdefault(repo, set()).add(path)

    def note(self, project: str, where: Path | str, action: str) -> None:
        self.log.append(f"- {self.stamp()} · {project} · {self.rel(where)} · {action} · {self.source}")

    def rel(self, where: Path | str) -> str:
        if isinstance(where, str):
            return where
        for p in self.owner.projects.values():
            try:
                return f"{p.repo.name}:{where.resolve().relative_to(p.repo).as_posix()}"
            except ValueError:
                continue
        return str(where)

    def ask(self, key: str, what: str) -> None:
        line = f"- [ ] 👂 {self.raven.capitalize()} asks: {what} · {self.raven}:{key} · {self.stamp()}"
        self.asks.append((key, line))


def author_lines(platform: str, who: dict) -> list[str]:
    """A found post's author, the relation: the channel's own identity, as a case's `from:` (where-things-lie)."""
    lines = ["author:", f"  channel: {q(who.get('channel') or platform.lower())}"]
    for k in ("name", "handle", "address"):
        if who.get(k) or k == "name":
            lines.append(f"  {k}: {q(who.get(k))}")
    return lines


def new_record(p: Project, platform: str, account: str, post: dict, now: datetime) -> Path:
    """A found post of the profile's own, made outside Viska Studio: no record was written when it was posted."""
    day = str(post.get("published") or now.date().isoformat())[:10]
    rec = post_record(p, day, platform, slug(post.get("text", "")))
    write_new(rec, "\n".join([
        "---",
        f"address: {q(post.get('address'))}",
        f"channel: {q(channel_name(platform, account))}",
        f"platform: {q(platform.lower())}",
        f"account: {q(account)}",
        'campaign: ""',
        "origin: found",
        *author_lines(platform, {"name": account}),
        'approved_by: ""',
        'approved: ""',
        'posted_by: ""',
        "status: watching",
        "---",
        (post.get("text") or "").strip(),
        "",
        f"Found by Munin's round on {now.date().isoformat()}: no record was written when it was posted.",
        "",
    ]))
    ensure_csv(rec)
    return rec


def found_post(p: Project, platform: str, account: str, m: dict, now: datetime) -> Path:
    """Someone else's post that mentions or tags the profile: a found post, its author as a relation (where-things-lie)."""
    day = str(m.get("received") or now.date().isoformat())[:10]
    rec = post_record(p, day, platform, f"mention-{safe_id(m['id']).lower()}")
    write_new(rec, "\n".join([
        "---",
        f"address: {q(m.get('address'))}",
        f"channel: {q(channel_name(platform, account))}",
        f"platform: {q(platform.lower())}",
        f"account: {q(account)}",
        'campaign: ""',
        "origin: found",
        *author_lines(platform, m.get("from") or {}),
        "status: watching",
        "---",
        excerpt(m.get("context") or "", 400),
        "",
        f"Found by Munin's round on {now.date().isoformat()}: a post that mentions {account}; the mention is a case beside it.",
        "",
    ]))
    ensure_csv(rec)
    return rec


def csv_line(row: dict) -> str:
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow([row.get(k, "") for k in CSV_HEADER])
    return buf.getvalue()


def ensure_csv(rec: Path) -> None:
    """The post's CSV with its header, made once; never rewritten (append only)."""
    path = csv_of(rec)
    if DRY or path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as f:
        f.write(csv_line(dict(zip(CSV_HEADER, CSV_HEADER))))


def csv_rows(rec: Path) -> list[dict]:
    path = csv_of(rec)
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def append_rows(rec: Path, rows: list[dict]) -> None:
    """Rows appended to the post's CSV, in the order given, quoted by the csv module; the CSV is never rewritten."""
    if DRY or not rows:
        return
    ensure_csv(rec)
    with csv_of(rec).open("a", encoding="utf-8", newline="") as f:
        f.write("".join(csv_line(r) for r in rows))


def add_numbers(rec: Path, read_at: str, numbers: dict) -> bool:
    """A reading as rows of the post's CSV, unless a `views` row for this reading's time is already there: a `views` row
    with `count`, and (a reading holds no individual reactions, only their numbers) a `like`, `share` and `comment` row with
    `count` and no id for each number the reading has."""
    seen = read_at[:16]
    if any(r["kind"] == "views" and r["seen"] == seen for r in csv_rows(rec)):
        return False
    rows = [{"seen": seen, "kind": "views", "count": numbers.get("views", "")}]
    for kind, key in (("like", "likes"), ("share", "shares"), ("comment", "comments")):
        if key in numbers:
            rows.append({"seen": seen, "kind": kind, "count": numbers[key]})
    append_rows(rec, rows)
    return True


def case_text(platform: str, item: dict, context: str, account: str = "") -> str:
    who = item.get("from") or {}
    lines = ["---", "from:", f"  channel: {q(who.get('channel') or platform.lower())}"]
    for k in ("handle", "address"):
        if who.get(k):
            lines.append(f"  {k}: {q(who[k])}")
    lines += [
        f"  name: {q(who.get('name'))}",
        f"channel: {q(platform.lower())}",
        f"account: {q(account)}",
        f"kind: {item.get('kind') or 'comment'}",
        f"received: {q(item.get('received'))}",
        "status: new",
        "---",
        (item.get("text") or "").strip(),
        "",
        context,
        "",
        "## Proposal",
        "",
        "## Done",
        "",
    ]
    return "\n".join(lines)


def write_case(r: Round, p: Project, path: Path, platform: str, item: dict, context: str, account: str = "") -> None:
    if path.exists():  # a case is never rewritten: its status and proposal may already be the person's
        return
    write_new(path, case_text(platform, item, context, account))
    r.wrote(p.repo, path)
    r.counts["cases"] += 1
    r.note(p.key, path, f"{item.get('kind') or 'comment'} written as a case")
    rec = path.parent.parent / f"{path.parent.name}.md"   # the case's row `comment` goes to its post's CSV as well
    who = item.get("from") or {}
    if not any(c["kind"] == "comment" and c["id"] == str(item["id"]) for c in csv_rows(rec)):
        append_rows(rec, [{"seen": r.now.strftime("%Y-%m-%dT%H:%M"), "at": str(item.get("received") or ""), "kind": "comment",
                           "name": who.get("name") or "", "profile": who.get("address") or who.get("handle") or "",
                           "id": str(item["id"]), "text": (item.get("text") or "").strip(), "link": str(item.get("address") or "")}])
        r.wrote(p.repo, csv_of(rec))


def excerpt(text: str, n: int = 120) -> str:
    one = " ".join((text or "").split())
    return (one[: n - 1] + "…") if len(one) > n else one


def take_post(r: Round, platform: str, account: str, read_at: str, post: dict,
              known: dict[str, tuple[Project, Path]]) -> None:
    address = str(post.get("address") or "").strip()
    if not address:
        return
    r.counts["posts"] += 1
    p, why = place(r.owner, platform, account, post.get("text", ""), address, known)
    if not p:
        n = len(post.get("comments") or [])
        waiting = f", {n} comment{'s' if n != 1 else ''} waiting" if n else ""
        r.ask(f"{platform.lower()}:{address}",
              f"which project is this {platform} post on {account} for? \"{excerpt(post.get('text', ''))}\" {address}{waiting} ({why})")
        return
    if address in known:
        rec = known[address][1]
        text = rec.read_text(encoding="utf-8")
        meta, _ = front(rec)
        if meta.get("status") in ("posted", "approved"):
            if not DRY:
                rec.write_text(set_front_value(text, "status", "watching"), encoding="utf-8", newline="")
            r.wrote(p.repo, rec)
            r.note(p.key, rec, "watching")
    else:
        rec = new_record(p, platform, account, post, r.now)
        known[address] = (p, rec)
        r.wrote(p.repo, rec)
        r.wrote(p.repo, csv_of(rec))
        r.counts["records"] += 1
        r.note(p.key, rec, f"post found, record written ({why})")
    if post.get("numbers") and add_numbers(rec, read_at, post["numbers"]):
        r.wrote(p.repo, csv_of(rec))
        r.counts["numbers"] += 1
        nums = ", ".join(f"{k} {post['numbers'][k]}" for k in NUMBERS[1:] if k in post["numbers"])
        r.note(p.key, csv_of(rec), f"numbers read ({nums})")
    for c in post.get("comments") or []:
        if not c.get("id"):
            continue
        write_case(r, p, stem_dir(rec) / f"{safe_id(c['id'])}.md", platform, c,
                   f"**On:** [the post]({address})", account)


def take_mention(r: Round, platform: str, account: str, m: dict,
                 known: dict[str, tuple[Project, Path]]) -> None:
    if not m.get("id"):
        return
    item = {**m, "kind": m.get("kind") or "mention"}
    on = str(m.get("post") or "").strip()
    where = str(m.get("address") or "").strip()
    context = f"**Mentioned in:** {where}" if where else ""
    if m.get("context"):
        context = (context + "\n\n" if context else "") + f"> {excerpt(m['context'], 400)}"
    if on and on in known:  # a mention in a comment on one of the profile's own posts
        p, rec = known[on]
        write_case(r, p, stem_dir(rec) / f"{safe_id(m['id'])}.md", platform, item,
                   f"**On:** [the post]({on})" + (f"\n\n{context}" if context else ""), account)
        return
    if where and where in known:  # a post with a record already (a found post holding an earlier mention): placed by it
        p, rec = known[where]
        write_case(r, p, stem_dir(rec) / f"{safe_id(m['id'])}.md", platform, item, context, account)
        return
    p, why = place(r.owner, platform, account, f"{m.get('text', '')} {m.get('context', '')}", None, known)
    if not p:
        r.ask(f"{platform.lower()}:{m['id']}",
              f"which project is this {platform} mention of {account} for? \"{excerpt(m.get('text', ''))}\" {where} ({why})")
        return
    name = f"{safe_id(m['id'])}.md"
    if any(f.is_file() for f in p.marketing.glob(f"{POSTS}/*/*/*-mention-*/{name}")):
        return  # the same mention read again, on a found post with no address: never written twice
    rec = found_post(p, platform, account, m, r.now)
    r.wrote(p.repo, rec)
    r.wrote(p.repo, csv_of(rec))
    r.counts["records"] += 1
    r.note(p.key, rec, f"found post written for a mention ({why})")
    if where:
        known[where] = (p, rec)
    write_case(r, p, stem_dir(rec) / name, platform, item, context, account)


def take_reading(r: Round, reading: dict, known: dict[str, tuple[Project, Path]]) -> None:
    platform, account = str(reading.get("platform") or ""), str(reading.get("account") or "")
    if not platform or not account:
        raise RoundError(f"{r.source}: a reading needs its platform and account")
    read_at = str(reading.get("read_at") or r.now.isoformat(timespec="minutes"))
    for post in reading.get("posts") or []:
        take_post(r, platform, account, read_at, post, known)
    for m in reading.get("mentions") or []:
        take_mention(r, platform, account, m, known)


def clicked(meta: dict) -> bool:
    """A record approved by a Post click in Viska Studio (story 4.5): Hugin's to post, not one to ask about."""
    return meta.get("ordered_from") == "viska-studio" and bool(meta.get("approved_by")) and bool(meta.get("approved"))


def ask_missing(r: Round) -> None:
    """A record with no address is the first thing the round asks about (where-things-lie, step 4); a record from a
    Post click is not: Hugin posts it himself (`posts`, `posted`)."""
    for p in r.owner.projects.values():
        for rec in post_records(p):
            meta, _ = front(rec)
            if clicked(meta) and meta.get("status") == "approved":
                continue
            if not str(meta.get("address") or "").strip() and meta.get("status") in ("approved", "posted"):
                r.ask(f"address:{r.rel(rec)}",
                      f"where was this {meta.get('platform', '')} post of {p.key} posted? Its record has no address: {r.rel(rec)}")


def ask_voice(r: Round) -> None:
    """A project without social media instructions: Hugin proposes nothing for it, and Munin asks (where-things-lie, section 3)."""
    for p in r.owner.projects.values():
        if post_records(p) and not voice_of(p):
            r.ask(f"voice:{p.key}", f"{p.key} has no social media instructions, so I propose no answers there yet; Saga writes them")


def voice_of(p: Project) -> Path | None:
    """Where a project's voice is read from, in where-things-lie's order; None when nowhere."""
    for brief in sorted(p.folder.glob("brief.md")) + sorted(p.folder.glob("*brief*/*brief*.md")):
        if re.search(r"^##\s+Social media\s*$", brief.read_text(encoding="utf-8"), re.M | re.I):
            return brief
    if (p.marketing / "social.md").is_file():
        return p.marketing / "social.md"
    for name in ("communication", "kommunikation"):
        for d in p.folder.glob(f"*{name}*"):
            if d.is_dir() and (d / "social.md").is_file():
                return d / "social.md"
    return None


def finish(r: Round, *, summary: str, dry: bool = False, commit: bool = False) -> None:
    """The asks into the owner's queue (once each), the log lines, the summary, and a commit per repo."""
    o = r.owner
    if dry:
        for line in r.log + [line for _, line in r.asks]:
            print(line)
        return
    if r.asks:
        held = o.queue.read_text(encoding="utf-8") if o.queue.is_file() else ""
        new = list(dict.fromkeys(line for key, line in r.asks if f"· {r.raven}:{key} ·" not in held))
        if new:
            body = held.rstrip()
            o.queue.parent.mkdir(parents=True, exist_ok=True)
            o.queue.write_text((body + "\n" if body else "") + "\n".join(new) + "\n", encoding="utf-8", newline="\n")
            r.wrote(o.floor.root, o.queue)
            r.counts["asked"] += len(new)
            for line in new:
                r.note("-", o.floor.rel(o.queue), "asked the owner's queue: " + line.split(" asks: ", 1)[1].split(f" · {r.raven}:")[0][:160])
    if summary == "round done" or any(r.counts.values()):
        r.log.append(f"- {r.stamp()} · - · - · {summary}: " + ", ".join(f"{k} {v}" for k, v in r.counts.items()) + f" · {r.source}")
    path = o.ravens / "log" / f"{r.now.strftime('%Y-%m')}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    head = "" if path.is_file() else f"# Hugin's and Munin's log, {r.now.strftime('%Y-%m')}\n\nOne line per thing either did: time · project · case · action · receipt.\n\n"
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(head + "\n".join(r.log) + "\n")
    r.wrote(o.floor.root, path)
    print("\n".join(r.log))
    if commit:
        for repo, paths in r.touched.items():
            rels = sorted({p.resolve().relative_to(repo.resolve()).as_posix() for p in paths})
            subprocess.run(["git", "-C", str(repo), "add", "--", *rels], check=True)
            if subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"]).returncode:
                subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", f"{r.raven}: {summary}, {r.stamp()}", "--", *rels], check=True)
                print(f"committed in {repo.name}")


# ---------- the commands ----------

def last_round(owner: Owner) -> datetime | None:
    logs = sorted((owner.ravens / "log").glob("*.md"))
    for path in reversed(logs):
        for line in reversed(path.read_text(encoding="utf-8").splitlines()):
            if " · round done: " in line:
                try:
                    return datetime.strptime(line[2:18], "%Y-%m-%d %H:%M")
                except ValueError:
                    continue
    return None


def is_due(owner: Owner, now: datetime) -> bool:
    last = last_round(owner)
    return last is None or now - last >= owner.pace


def default_readings() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".local" / "share")
    return Path(base) / "heim" / "ravens" / "readings"


def cmd_run(a, owner: Owner, now: datetime) -> int:
    global DRY
    DRY = a.dry_run
    if not a.force and not is_due(owner, now):
        print(f"not due: the last round was at {last_round(owner):%Y-%m-%d %H:%M}, the pace is {owner.instructions.get('pace') or DEFAULT_PACE}")
        return 0
    folder = Path(a.readings) if a.readings else default_readings()
    files = sorted(folder.glob("*.json")) if folder.is_dir() else []
    r = Round(owner, now, source=f"round {now:%Y-%m-%d %H:%M}")
    ask_missing(r)
    known = records(owner)
    for path in files:
        r.source = path.name
        take_reading(r, json.loads(path.read_text(encoding="utf-8")), known)
    r.source = f"{len(files)} reading{'s' if len(files) != 1 else ''}"
    ask_voice(r)
    finish(r, summary="round done", dry=a.dry_run, commit=a.commit)
    if not a.dry_run:
        done = folder / "done"
        for path in files:
            done.mkdir(parents=True, exist_ok=True)
            path.replace(done / path.name)
    return 0


def cmd_take(a, owner: Owner, now: datetime) -> int:
    """A case a project's agent handed Munin by a Paperclip ping: the same shape as a reading, placed the same way."""
    global DRY
    DRY = a.dry_run
    path = Path(a.case)
    r = Round(owner, now, source=f"{a.issue} {path.name}" if a.issue else path.name)
    take_reading(r, json.loads(path.read_text(encoding="utf-8")), records(owner))
    finish(r, summary="handed case taken", dry=a.dry_run, commit=a.commit)
    return 0


def all_cases(owner: Owner) -> list[tuple[Project, Path, dict]]:
    out = []
    for p in owner.projects.values():
        for path in [c for rec in post_records(p) for c in sorted(stem_dir(rec).glob("*.md"))]:
            meta, _ = front(path)
            out.append((p, path, meta))
    return out


def cmd_cases(a, owner: Owner, now: datetime) -> int:
    rows = [(p, path, meta) for p, path, meta in all_cases(owner) if not a.status or meta.get("status") == a.status]
    r = Round(owner, now, source="")
    if a.json:
        print(json.dumps([{"project": p.key, "case": str(path), "status": meta.get("status"),
                           "voice": str(voice_of(p) or "")} for p, path, meta in rows], ensure_ascii=False, indent=2))
        return 0
    for p, path, meta in rows:
        voice = voice_of(p)
        print(f"{meta.get('status', '?'):9} {r.rel(path)}  voice: {r.rel(voice) if voice else '(none: propose nothing)'}")
    print(f"{len(rows)} case{'s' if len(rows) != 1 else ''}")
    return 0


def cmd_propose(a, owner: Owner, now: datetime) -> int:
    path = Path(a.case).resolve()
    project = next((p for p in owner.projects.values() if is_case(p, path)), None)
    if not project:
        raise RoundError(f"{a.case} is not a case in a project Hugin and Munin follow")
    meta, _ = front(path)
    if meta.get("status") not in ("new", "proposed"):
        raise RoundError(f"{a.case} is {meta.get('status')}: a case the person has decided is not proposed again")
    if not voice_of(project):
        raise RoundError(f"{project.key} has no social media instructions: no proposal without its voice")
    proposal = (Path(a.file).read_text(encoding="utf-8") if a.file else a.text or "").strip()
    if not proposal:
        raise RoundError("an empty proposal")
    text = path.read_text(encoding="utf-8")
    block = f"## Proposal\n\n*Hugin's proposal, {now:%Y-%m-%d %H:%M}.*\n\n{proposal}\n\n"
    text, n = re.subn(r"## Proposal\r?\n.*?(?=^## |\Z)", lambda _: block, text, count=1, flags=re.S | re.M)
    if not n:
        raise RoundError(f"{a.case} has no ## Proposal section")
    path.write_text(set_front_value(text, "status", "proposed"), encoding="utf-8", newline="")
    r = Round(owner, now, source="propose", raven="hugin")
    r.wrote(project.repo, path)
    r.note(project.key, path, "proposed")
    finish(r, summary="proposal written", dry=False, commit=a.commit)
    return 0


# Two Lighthouses read one plan, git (Mårten, 2026-12-20): a computer claims a record before posting it, and a claim
# older than this is free again, so a computer that stopped mid-post never holds a post for good.
CLAIM_HOLDS = timedelta(hours=2)


def this_computer(name: str | None = None) -> str:
    """The computer's name in a claim: --computer, else HEIM_COMPUTER, else the host's name, in lowercase."""
    import platform
    return (name or os.environ.get("HEIM_COMPUTER") or platform.node() or "unknown").strip().lower()


def blocked_on(meta: dict) -> list[str]:
    v = meta.get("blocked_on") or []
    return [str(x).strip().lower() for x in (v if isinstance(v, list) else str(v).split(","))] if v else []


def held_by_other(meta: dict, computer: str, now: datetime) -> str:
    """The other computer holding the record by a fresh claim, else empty."""
    by = str(meta.get("claimed_by") or "").strip().lower()
    if not by or by == computer:
        return ""
    try:
        at = datetime.fromisoformat(str(meta.get("claimed") or ""))
    except ValueError:
        return ""
    return by if now - at < CLAIM_HOLDS else ""


def waiting_posts(owner: Owner, now: datetime, due_only: bool, computer: str | None = None) -> list[tuple[Project, Path, dict]]:
    """The records a Post click approved that Hugin has not posted yet; with due_only, those whose time has come;
    with a computer, not those blocked on it nor those another computer claimed within CLAIM_HOLDS."""
    out = []
    for p in owner.projects.values():
        for rec in post_records(p):
            meta, _ = front(rec)
            if not clicked(meta) or meta.get("status") != "approved" or str(meta.get("address") or "").strip():
                continue
            if computer and (computer in blocked_on(meta) or held_by_other(meta, computer, now)):
                continue
            when = str(meta.get("when") or "now")
            if due_only and when != "now":
                try:
                    if datetime.fromisoformat(when) > now:
                        continue
                except ValueError:
                    continue
            out.append((p, rec, meta))
    return out


def cmd_posts(a, owner: Owner, now: datetime) -> int:
    rows = waiting_posts(owner, now, a.due, this_computer(a.computer) if a.computer or a.mine else None)
    r = Round(owner, now, source="")
    if a.json:
        print(json.dumps([{"project": p.key, "record": str(rec), "platform": meta.get("platform"), "account": meta.get("account"),
                           "when": meta.get("when"), "media": meta.get("media"), "drive_id": meta.get("drive_id"),
                           "approved_by": meta.get("approved_by"), "approved": meta.get("approved")}
                          for p, rec, meta in rows], ensure_ascii=False, indent=2))
        return 0
    for p, rec, meta in rows:
        print(f"{str(meta.get('when') or 'now'):16} {meta.get('platform')} {meta.get('account')}  {r.rel(rec)}  "
              f"approved by {meta.get('approved_by')} {str(meta.get('approved'))[:16]}")
    print(f"{len(rows)} post{'s' if len(rows) != 1 else ''} {'due' if a.due else 'waiting'}")
    return 0


def post_of(owner: Owner, record: str) -> tuple[Project, Path, dict]:
    path = Path(record).resolve()
    project = next((p for p in owner.projects.values() if is_post_record(p, path)), None)
    if not project:
        raise RoundError(f"{record} is not a post record in a project Hugin and Munin follow")
    meta, _ = front(path)
    if not clicked(meta) or meta.get("status") != "approved" or str(meta.get("address") or "").strip():
        raise RoundError(f"{record} is not a post waiting for Hugin (approved by a Post click, not posted)")
    return project, path, meta


def cmd_claim(a, owner: Owner, now: datetime) -> int:
    """Before posting: the record is this computer's, so the other Lighthouse leaves it. Commit and push at once; a push
    refused because the other computer pushed first means pull and claim again, which then refuses."""
    project, path, meta = post_of(owner, a.record)
    me = this_computer(a.computer)
    if me in blocked_on(meta):
        raise RoundError(f"{a.record} is blocked on {me}: {meta.get('blocked_why') or 'no access'}; the other Lighthouse posts it")
    other = held_by_other(meta, me, now)
    if other:
        raise RoundError(f"{a.record} is claimed by {other} since {meta.get('claimed')}: leave it")
    text = path.read_text(encoding="utf-8")
    for key, value in (("claimed_by", q(me)), ("claimed", q(now.strftime("%Y-%m-%dT%H:%M")))):
        text = set_front_value(text, key, value)
    path.write_text(text, encoding="utf-8", newline="")
    r = Round(owner, now, source=a.issue or "claim", raven="hugin")
    r.wrote(project.repo, path)
    r.note(project.key, path, f"claimed on {me}")
    finish(r, summary="post claimed", dry=False, commit=a.commit)
    return 0


def cmd_blocked(a, owner: Owner, now: datetime) -> int:
    """This computer cannot post the record (no sign-in, the platform refused): blocked here, the claim let go, and the
    owner warned once per platform and computer; the other Lighthouse's `posts --due` takes it at its next round."""
    project, path, meta = post_of(owner, a.record)
    me = this_computer(a.computer)
    on = blocked_on(meta)
    on = on + [me] if me not in on else on
    text = path.read_text(encoding="utf-8")
    for key, value in (("blocked_on", "[" + ", ".join(q(c) for c in on) + "]"), ("blocked_why", q(a.why)),
                       ("claimed_by", q("")), ("claimed", q(""))):
        text = set_front_value(text, key, value)
    path.write_text(text, encoding="utf-8", newline="")
    r = Round(owner, now, source=a.issue or "blocked", raven="hugin")
    r.wrote(project.repo, path)
    r.note(project.key, path, f"blocked on {me}: {a.why}")
    platform = str(meta.get("platform") or "the platform")
    r.ask(f"access:{platform}:{me}", f"I could not post on {platform} as {meta.get('account')} from {me} ({a.why}). "
          f"You: sign in to {platform} on {me}. The other Lighthouse posts {r.rel(path)} at its next round")
    finish(r, summary="post blocked on this computer", dry=False, commit=a.commit)
    return 0


def cmd_posted(a, owner: Owner, now: datetime) -> int:
    """The record at publish time (where-things-lie, step 3), written by Hugin right after the last click."""
    path = Path(a.record).resolve()
    project = next((p for p in owner.projects.values() if is_post_record(p, path)), None)
    if not project:
        raise RoundError(f"{a.record} is not a post record in a project Hugin and Munin follow")
    meta, _ = front(path)
    if not meta.get("approved_by") or not meta.get("approved"):
        raise RoundError(f"{a.record} has no approval: nothing is posted without the Post click or a case approved in the glass")
    if meta.get("status") != "approved" or str(meta.get("address") or "").strip():
        raise RoundError(f"{a.record} is {meta.get('status')}{', posted at ' + str(meta['address']) if meta.get('address') else ''}: "
                         "a record is never rewritten by a later poster")
    if not re.match(r"^https?://", a.address or ""):
        raise RoundError("the address is the post's URL, as the platform shows it after posting")
    text = path.read_text(encoding="utf-8")
    for key, value in (("address", q(a.address)), ("posted_by", q("hugin")), ("status", "posted"),
                       ("posted", q(now.strftime("%Y-%m-%dT%H:%M"))), ("posted_from", q(this_computer(a.computer)))):
        text = set_front_value(text, key, value)
    receipt = f"; the confirmation: {a.screenshot}" if a.screenshot else ""
    text = text.rstrip("\n") + f"\n\nPosted by Hugin on {now:%Y-%m-%d %H:%M}{receipt}.\n"
    path.write_text(text, encoding="utf-8", newline="")
    r = Round(owner, now, source=a.issue or "Post click", raven="hugin")
    path = rename_to_publishing_day(r, project, path, now)
    ensure_csv(path)
    r.wrote(project.repo, path)
    r.wrote(project.repo, csv_of(path))
    r.note(project.key, path, f"posted on {meta.get('platform')} {meta.get('account')}: {a.address}")
    finish(r, summary="post posted", dry=False, commit=a.commit)
    return 0


def rename_to_publishing_day(r: Round, project: Project, rec: Path, now: datetime) -> Path:
    """A planned post carries its planned date; the one who publishes renames it once (where-things-lie, *The format*): the
    record, its CSV and its folder go to the publishing date and its `<yyyy>/<mm>` (`-2`, `-3` on the slug when the stem is
    taken), and every link to it in the project's `actions/` is rewritten, all before the one commit."""
    m = re.match(r"^\d{4}-\d{2}-\d{2}-(.+)$", rec.stem)
    if not m:
        return rec
    base = f"{now:%Y-%m-%d}-{m.group(1)}"
    where = project.marketing / POSTS / f"{now:%Y}" / f"{now:%m}"
    new, n = where / f"{base}.md", 2
    while stem_taken(new) and new != rec:
        new, n = where / f"{base}-{n}.md", n + 1
    if new == rec:
        return rec
    new.parent.mkdir(parents=True, exist_ok=True)
    for old, to in ((rec, new), (csv_of(rec), csv_of(new)), (stem_dir(rec), stem_dir(new))):
        if old.exists():
            for f in ([old] if old.is_file() else [x for x in old.rglob("*") if x.is_file()]):
                r.wrote(project.repo, f)
            old.rename(to)
    for f in ([stem_dir(new)] if stem_dir(new).is_dir() else []):
        for x in f.rglob("*"):
            if x.is_file():
                r.wrote(project.repo, x)
    parent = rec.parent
    while parent != project.marketing / POSTS and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent
    old_ref = f"{POSTS}/{rec.parent.parent.name}/{rec.parent.name}/{rec.stem}"
    new_ref = f"{POSTS}/{new.parent.parent.name}/{new.parent.name}/{new.stem}"
    for doc in sorted((project.marketing / "actions").rglob("*.md")):
        was = doc.read_text(encoding="utf-8")
        now_text = re.sub(rf"{re.escape(old_ref)}(?![\w-])", lambda _: new_ref, was)
        if now_text != was:
            doc.write_text(now_text, encoding="utf-8", newline="")
            r.wrote(project.repo, doc)
    r.note(project.key, new, f"renamed to the publishing day from {rec.stem}")
    return new


# ---------- carrying out a case approved in the glass ----------

WAYS = ("api", "browser")
# What each platform's own interface can carry out, from the research (heimdocs/04-projects/ravens/research.md): Instagram
# has no like, YouTube no like of a comment, TikTok neither for a personal account. A way the table lacks is refused.
API_CAN = {"linkedin": {"answer", "like"}, "facebook": {"answer", "like"}, "instagram": {"answer"},
           "youtube": {"answer"}, "tiktok": set()}
CARRY_MARK = "*Approved by "


def proposal_of(text: str) -> str:
    """The words under `## Proposal`, without its marker line, as the person approved them."""
    m = re.search(r"^## Proposal[ \t]*\r?\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return ""
    lines = [ln for ln in m.group(1).replace("\r\n", "\n").strip().split("\n")]
    if lines and re.fullmatch(r"\*.*\*", lines[0].strip()):
        lines = lines[1:]
    return "\n".join(lines).strip()


def act_of(words: str) -> str:
    """`like`, `none` or `answer`: what the approved proposal asks to be carried out (one act per case)."""
    one = words.strip()
    if re.fullmatch(r"(?i)(like|👍)[.!]?", one):
        return "like"
    if re.match(r"(?i)\*?no answer\b", one):
        return "none"
    return "answer"


def git(repo: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        raise RoundError(f"git {' '.join(args[:2])} in {repo.name}: {out.stderr.strip()}")
    return out.stdout


def approval_of(path: Path) -> dict:
    """The commit that set `status: approved` in the case (the glass's Approve), its author and time, and the
    proposal as it stood then. The newest run of committed versions that are approved; its oldest is the approval."""
    top = Path(git(path.parent, "rev-parse", "--show-toplevel").strip())
    rel = path.resolve().relative_to(top.resolve()).as_posix()
    found = None
    for line in git(top, "log", "--format=%H%x09%an%x09%aI", "--", rel).splitlines():
        sha, who, when = line.split("\t")
        try:
            was = git(top, "show", f"{sha}:{rel}")
        except RoundError:
            break
        m = re.match(r"^---\r?\n(.*?)\r?\n---", was, re.S)
        if not m or not re.search(r"^status:\s*approved\s*$", m.group(1), re.M):
            break
        found = {"sha": sha, "who": who, "when": when, "proposal": proposal_of(was)}
    if not found:
        raise RoundError(f"{path.name}: no committed approval; Hugin acts only on an approval he can show (the glass's commit)")
    return found


def target_of(body: str) -> str:
    """Where the act is carried out: the post a comment is on, or where a mention was made."""
    m = re.search(r"\*\*Mentioned in:\*\*\s*(\S+)", body) or re.search(r"\*\*On:\*\*\s*\[[^\]]*\]\(([^)]+)\)", body)
    return m.group(1) if m else ""


def platform_of(meta: dict) -> str:
    """A case's platform: `platform:`, else its `channel:` (the platform, or a channel name `<platform>-<account>`)."""
    return str(meta.get("platform") or str(meta.get("channel") or "").split("-", 1)[0]).lower()


def account_of(owner: Owner, project: Project, path: Path, meta: dict) -> str:
    """The account the act is done as: the case's own, else its post record's, else the one profile on that channel
    that lists the project."""
    if meta.get("account"):
        return str(meta["account"])
    rec = path.parent.parent / f"{path.parent.name}.md"
    if rec.is_file():
        acc = front(rec)[0].get("account")
        if acc:
            return str(acc)
    channel = platform_of(meta)
    found = [pr for pr in owner.profiles if str(pr.get("platform", "")).lower() == channel and project.key in (pr.get("projects") or [])]
    return str(found[0].get("account")) if len(found) == 1 else ""


def plan_of(owner: Owner, path: Path) -> dict:
    """Everything Hugin needs to carry out one approved case, or a RoundError saying why he may not."""
    path = path.resolve()
    project = next((p for p in owner.projects.values() if is_case(p, path)), None)
    if not project:
        raise RoundError(f"{path.name} is not a case in a project Hugin and Munin follow")
    meta, body = front(path)
    if meta.get("status") != "approved":
        raise RoundError(f"{path.name} is {meta.get('status')}: Hugin carries out only a case approved in the glass")
    approval = approval_of(path)
    words = proposal_of(path.read_text(encoding="utf-8"))
    if words != approval["proposal"]:
        raise RoundError(f"{path.name}: the proposal changed after the approval of {approval['when'][:16]}; a change needs a new one")
    if not words:
        raise RoundError(f"{path.name}: the approved proposal is empty, so nothing was approved to carry out")
    act = act_of(words)
    platform = platform_of(meta)
    account = account_of(owner, project, path, meta)
    plan = {"project": project.key, "case": str(path), "act": act, "platform": platform, "account": account,
            "target": target_of(body), "comment": path.stem,
            "text": words if act == "answer" else "", "way": "",
            "approved_by": approval["who"], "approved": approval["when"], "approval": approval["sha"][:7]}
    if act == "none":
        return plan
    if not account:
        raise RoundError(f"{path.name}: which {platform} account answers is not known; the profile goes in the ravens' instructions")
    pr = profile_of(owner, platform, account) or {}
    way = str(pr.get("way") or "")
    if way not in WAYS:
        raise RoundError(f"{path.name}: the profile {platform}/{account} has no way (`way: api` or `way: browser` in the instructions)")
    if way == "api" and act not in API_CAN.get(platform, set()):
        raise RoundError(f"{path.name}: {platform}'s own interface cannot {act} (the research); only the browser can")
    if way == "browser" and not pr.get("risk_accepted"):
        raise RoundError(f"{path.name}: the signed-in browser is against {platform}'s terms (the research); it needs the owner's "
                         f"yes to that risk, `risk_accepted:` with its date on the profile")
    if not plan["target"]:
        raise RoundError(f"{path.name}: the case names no post or address to carry it out on")
    plan["way"] = way
    return plan


def describe(plan: dict) -> str:
    what = {"like": "a like", "answer": "an answer", "none": "no answer"}[plan["act"]]
    if plan["act"] == "none":
        return what
    on = f"comment {plan['comment']} on {plan['target']}" if plan["comment"] else plan["target"]
    return f"{what} on {plan['platform']} as {plan['account']} through the {plan['way']}, on {on}"


def add_done(text: str, line: str) -> str:
    """A line added at the end of the case's `## Done` (the section is last; one is made when missing)."""
    body = text.rstrip("\n")
    if not re.search(r"^## Done\s*$", body, re.M):
        body += "\n\n## Done"
    return body + f"\n\n{line}\n"


def cmd_approved(a, owner: Owner, now: datetime) -> int:
    rows = []
    for p, path, meta in all_cases(owner):
        if meta.get("status") != "approved":
            continue
        try:
            rows.append((path, plan_of(owner, path), ""))
        except RoundError as e:
            rows.append((path, None, str(e).split(": ", 1)[-1]))
    r = Round(owner, now, source="")
    if a.json:
        print(json.dumps([plan or {"case": str(path), "refused": why} for path, plan, why in rows], ensure_ascii=False, indent=2))
        return 0
    for path, plan, why in rows:
        print(f"{r.rel(path)}\n  {describe(plan) if plan else 'not carried out: ' + why}")
    print(f"{len(rows)} approved case{'s' if len(rows) != 1 else ''}")
    return 0


# The platforms as a chain's account cell names them (`Coastwind, YouTube, inlägg`).
CELL_PLATFORMS = {"youtube": "youtube", "linkedin": "linkedin", "facebook": "facebook", "instagram": "instagram",
                  "tiktok": "tiktok", "meta": "facebook"}


def cell_account(cell: str) -> tuple[str, str]:
    """A chain step's account cell as (platform, account): the first part is the account, the first part naming a
    platform the platform; ("", cell) when none does."""
    parts = [x.strip() for x in cell.split(",") if x.strip()]
    for x in parts[1:]:
        key = CELL_PLATFORMS.get(x.lower().split()[0]) if x else None
        if key:
            return key, parts[0]
    return "", cell.strip()


def started_actions(owner: Owner) -> list[tuple[Project, Path]]:
    """Every action in the followed projects whose chain was started (issue #127)."""
    out = []
    for p in owner.projects.values():
        for path in sorted((p.marketing / "actions").glob("*.md")):
            fm, _ = front(path)
            if str(fm.get("started") or "").strip():
                out.append((p, path))
    return out


def work_of(owner: Owner, now: datetime, computer: str | None) -> dict:
    """Everything Hugin may do now, in one list (issue #124): the ready steps of every started chain, the due posts a
    Post click approved and the approved cases, each placed under the browser profile its account's profile in the
    instructions names (`browser:`), so each browser is opened once; what he may not do, or cannot place, is `left`
    with why. Read only."""
    groups: dict[str, list[dict]] = {}
    left: list[dict] = []

    def place(item: dict) -> None:
        pr = profile_of(owner, item["platform"], item["account"]) if item["platform"] and item["account"] else None
        browser = str((pr or {}).get("browser") or "").strip()
        if not browser:
            left.append({**item, "why": f"no browser profile for {item['platform'] or '?'} / {item['account']} "
                                        "(`browser:` on its profile in the ravens' instructions)"})
            return
        groups.setdefault(browser, []).append(item)

    for p, path in started_actions(owner):
        c = chainmod.Chain(path)
        for st in chainmod.state_of(c.steps()):
            if st["state"] != "ready" or not st["ravens"]:
                continue
            platform, account = cell_account(st["account"])
            item = {"kind": "step", "project": p.key, "action": str(path), "n": st["n"], "issue": st["issue"],
                    "platform": platform, "account": account, "what": st["what"]}
            if chainmod.changed_since_start(c, st):
                left.append({**item, "why": "changed since the chain was started: it needs a new start"})
            else:
                place(item)
    for p, rec, meta in waiting_posts(owner, now, True, computer):
        place({"kind": "post", "project": p.key, "record": str(rec), "platform": str(meta.get("platform") or ""),
               "account": str(meta.get("account") or ""), "what": f"post, approved by {meta.get('approved_by')}"})
    for p, path, meta in all_cases(owner):
        if meta.get("status") != "approved":
            continue
        try:
            plan = plan_of(owner, path)
        except RoundError as e:
            left.append({"kind": "case", "project": p.key, "case": str(path), "platform": "", "account": "",
                         "what": "approved case", "why": str(e).split(": ", 1)[-1]})
            continue
        place({"kind": "case", "project": p.key, "case": str(path), "platform": plan["platform"],
               "account": plan["account"], "what": describe(plan)})
    return {"profiles": [{"browser": b, "items": items} for b, items in groups.items()], "left": left}


def cmd_work(a, owner: Owner, now: datetime) -> int:
    w = work_of(owner, now, this_computer(a.computer) if a.computer or a.mine else None)
    if a.json:
        print(json.dumps(w, ensure_ascii=False, indent=2))
        return 0
    r = Round(owner, now, source="")
    for g in w["profiles"]:
        print(f"{g['browser']}: {len(g['items'])}")
        for it in g["items"]:
            ref = f"#{it['issue']}" if it.get("issue") else r.rel(Path(it.get("record") or it.get("case") or it.get("action")))
            print(f"  {it['kind']:4} {it['platform']}/{it['account']}: {it['what'][:70]}  {ref}")
    for it in w["left"]:
        print(f"left {it['kind']} {it.get('platform') or '?'}/{it.get('account')}: {it['why']}")
    n = sum(len(g["items"]) for g in w["profiles"])
    print(f"{n} to do in {len(w['profiles'])} profile{'s' if len(w['profiles']) != 1 else ''}, {len(w['left'])} left")
    return 0


def cmd_carry(a, owner: Owner, now: datetime) -> int:
    """Before acting: the approval's source written in the case (the mandate), then what to do printed."""
    path = Path(a.case).resolve()
    plan = plan_of(owner, path)
    text = path.read_text(encoding="utf-8")
    if CARRY_MARK + plan["approved_by"] not in text.split("## Done", 1)[-1]:
        line = (f"{CARRY_MARK}{plan['approved_by']} in the glass, {plan['approved'][:16].replace('T', ' ')} "
                f"(commit {plan['approval']}): {describe(plan)}.*")
        path.write_text(add_done(text, line), encoding="utf-8", newline="\n")
        r = Round(owner, now, source=a.issue or f"approved {plan['approval']}", raven="hugin")
        r.wrote(owner.projects[plan["project"]].repo, path)
        r.note(plan["project"], path, f"to carry out: {describe(plan)}")
        finish(r, summary="case taken to carry out", dry=False, commit=a.commit)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


def cmd_carried(a, owner: Owner, now: datetime) -> int:
    """Right after the last click: the receipt kept beside the case, the case done, the queue's 💬 line ticked, a log line."""
    path = Path(a.case).resolve()
    plan = plan_of(owner, path)
    text = path.read_text(encoding="utf-8")
    if CARRY_MARK not in text.split("## Done", 1)[-1]:
        raise RoundError(f"{path.name}: the approval's source is not written in the case; `carry` comes before acting")
    project = owner.projects[plan["project"]]
    r = Round(owner, now, source=a.issue or f"approved {plan['approval']}", raven="hugin")
    if plan["act"] == "none":
        line = f"Nothing carried out, {now:%Y-%m-%d %H:%M}: approved as no answer."
    else:
        receipt = Path(a.receipt or "")
        if not a.receipt or not receipt.is_file():
            raise RoundError("the receipt is the screenshot of the platform's confirmation, a file that exists")
        if a.address and not re.match(r"^https?://", a.address):
            raise RoundError("the address is the answer's URL, as the platform shows it")
        kept = path.parent / "receipts" / f"{path.stem}-{now:%Y%m%d-%H%M}{receipt.suffix.lower()}"
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_bytes(receipt.read_bytes())
        r.wrote(project.repo, kept)
        at = f" at {a.address}" if a.address else ""
        line = (f"Carried out by Hugin, {now:%Y-%m-%d %H:%M}: {describe(plan)}{at}; "
                f"the receipt: [{kept.name}](receipts/{kept.name}).")
    path.write_text(set_front_value(add_done(text, line), "status", "done"), encoding="utf-8", newline="\n")
    r.wrote(project.repo, path)
    if plan["act"] != "none":   # our own reaction: the `done` row, with its id and link (where-things-lie, *The post's CSV*)
        rec = path.parent.parent / f"{path.parent.name}.md"
        append_rows(rec, [{"seen": now.strftime("%Y-%m-%dT%H:%M"), "kind": "like" if plan["act"] == "like" else "reply",
                           "by": plan["account"], "id": a.address or path.stem, "state": "done",
                           "text": plan["text"], "link": a.address or ""}])
        r.wrote(project.repo, csv_of(rec))
    r.note(project.key, path, ("done: " + describe(plan)) + (f" {a.address}" if a.address else ""))
    rel = path.relative_to(project.repo.resolve()).as_posix()
    if owner.queue.is_file():
        held = owner.queue.read_text(encoding="utf-8")
        ticked = re.sub(rf"^- \[ \] (💬 Approved for Hugin:.*{re.escape(rel)}.*)$", r"- [x] \1", held, flags=re.M)
        if ticked != held:
            owner.queue.write_text(ticked, encoding="utf-8", newline="\n")
            r.wrote(owner.floor.root, owner.queue)
    finish(r, summary="case carried out", dry=False, commit=a.commit)
    return 0


def cmd_due(a, owner: Owner, now: datetime) -> int:
    due = is_due(owner, now)
    print("due" if due else "not due")
    return 0 if due else 1


def main(argv: list[str] | None = None) -> int:
    floor.utf8_stdout()
    ap = argparse.ArgumentParser(description="The ravens' round: Munin's due, run, take, cases; Hugin's propose, posts, posted, approved, carry, carried (see tool.md).")
    ap.add_argument("--heim", help="the owner's Heim (default: the Heim at or above the current folder)")
    ap.add_argument("--repos", help="the folder the Heims' checkouts lie in (default: the owner's Heim's parent)")
    ap.add_argument("--now", help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("run", help="a round over the readings waiting")
    s.add_argument("--readings", help="the folder the readers leave readings in")
    s.add_argument("--force", action="store_true", help="run even when the pace says not yet")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--commit", action="store_true", help="commit what was written, one commit per repo")
    s = sub.add_parser("take", help="a case handed by a Paperclip ping")
    s.add_argument("case")
    s.add_argument("--issue", default="")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--commit", action="store_true")
    s = sub.add_parser("cases", help="the cases in the projects Hugin and Munin follow")
    s.add_argument("--status", choices=CASE_STATUSES)
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("propose", help="write Hugin's proposal in a case")
    s.add_argument("case")
    s.add_argument("--text")
    s.add_argument("--file")
    s.add_argument("--commit", action="store_true")
    s = sub.add_parser("posts", help="the posts a Post click approved that are not posted yet")
    s.add_argument("--due", action="store_true", help="only those whose time has come")
    s.add_argument("--computer", help="only those this computer may post: not blocked on it, not claimed by the other")
    s.add_argument("--mine", action="store_true", help="as --computer, with this computer's own name")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("claim", help="before posting: the record is this computer's, so the other Lighthouse leaves it")
    s.add_argument("record")
    s.add_argument("--computer")
    s.add_argument("--issue", default="")
    s.add_argument("--commit", action="store_true")
    s = sub.add_parser("blocked", help="this computer cannot post it: blocked here, the owner warned, the other Lighthouse takes it")
    s.add_argument("record")
    s.add_argument("--why", required=True, help="why, in a few words: no sign-in to YouTube Studio, the platform refused …")
    s.add_argument("--computer")
    s.add_argument("--issue", default="")
    s.add_argument("--commit", action="store_true")
    s = sub.add_parser("posted", help="write the record at publish time: the address, posted_by hugin, status posted")
    s.add_argument("record")
    s.add_argument("--address", required=True)
    s.add_argument("--screenshot", default="", help="the confirmation screenshot's file name")
    s.add_argument("--computer")
    s.add_argument("--issue", default="")
    s.add_argument("--commit", action="store_true")
    s = sub.add_parser("approved", help="the cases approved in the glass, each with what carrying it out means")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("work", help="everything Hugin may do now, grouped by browser profile, and what is left with why (#124)")
    s.add_argument("--computer")
    s.add_argument("--mine", action="store_true", help="only what this computer may do")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("carry", help="before acting: write the approval's source in the case and print what to do")
    s.add_argument("case")
    s.add_argument("--issue", default="")
    s.add_argument("--commit", action="store_true")
    s = sub.add_parser("carried", help="after acting: keep the receipt, mark the case done, tick the queue line, log")
    s.add_argument("case")
    s.add_argument("--receipt", default="", help="the screenshot of the platform's confirmation")
    s.add_argument("--address", default="", help="the answer's URL, when the platform gives one")
    s.add_argument("--issue", default="")
    s.add_argument("--commit", action="store_true")
    sub.add_parser("due", help="exit 0 when a round is due by the pace")
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now()
    try:
        owner = load_owner(a.heim, a.repos)
        return {"run": cmd_run, "take": cmd_take, "cases": cmd_cases, "propose": cmd_propose, "posts": cmd_posts,
                "claim": cmd_claim, "blocked": cmd_blocked, "posted": cmd_posted, "approved": cmd_approved, "work": cmd_work, "carry": cmd_carry, "carried": cmd_carried,
                "due": cmd_due}[a.cmd](a, owner, now)
    except (RoundError, floor.FloorError, json.JSONDecodeError) as e:
        print(f"social-round: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
