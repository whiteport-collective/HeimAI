"""YouTube Reader's fixed steps: which posts are due by their watch plan, what is new on them, and writing it down.

  python reader.py plan  --project <folder> --rules <file> --account <channel> --posts due|<post>[,<post>…]
  python reader.py read  --project … --rules … --account … --posts … [--out <reading.json>] [--fixtures <folder>]
  python reader.py write <reading.json> --project … --rules … --account … [--check] [--commit]

A project's posts lie in `marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md`, each with its CSV (`marketing:` in the project's feature.yaml,
else its floor plan, default `marketing/`); the Reader's are those whose record names the order's channel (`channel: youtube-<account>`,
or in a record without it, `platform: youtube` and `account:`). `read` writes a reading in the shape social-round takes, with every new comment and reply listed
and the fields the worker judges left empty (type, summary, topics, keywords). The worker fills them; `write` checks
them, adds the light proposal the account's rules give, and writes the files in social-round's shapes: one row in
the post's CSV (views, likes and comments rows; a comment row per new comment or reply), a case per new comment in the
post's folder, a reply as a line in its comment's timeline. Nothing is written twice. See tool.md
beside this file.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "social-round"))
sys.path.insert(0, str(HERE.parent / "heim-floor"))
import youtube  # noqa: E402
import round as er  # noqa: E402  social-round's small file helpers and the post's CSV writer, so the shapes stay one
import floor  # noqa: E402

PLATFORM = "youtube"
WORKER = "YouTube Reader"
ACTIONS = ("like", "ignore", "coordinator")
PHASES = (("daily", 1), ("weekly", 7), ("monthly", 30))  # a phase's name and the days between readings in it
DEFAULT_MARKETING = "marketing"


class ReaderError(Exception):
    pass


# ---------- the account's rules ----------

def load_rules(path: Path, account: str) -> dict:
    """The account's rules file: its watch plan default, its types with an action each, and its sender rules."""
    if not path.is_file():
        raise ReaderError(f"no rules file at {path}")
    meta, _ = er.front(path)
    errs = []
    if str(meta.get("platform") or "").lower() != PLATFORM:
        errs.append(f"platform is {meta.get('platform')!r}, not youtube")
    if str(meta.get("account") or "") != account:
        errs.append(f"the rules are for {meta.get('account')!r}, the order is for {account!r}")
    try:
        watch_plan(meta.get("watch"))
    except ReaderError as e:
        errs.append(f"watch: {e}")
    types = meta.get("types") or {}
    if not isinstance(types, dict) or not types:
        errs.append("types: a map of the comment types, each with `what` and `action`")
        types = {}
    for name, t in types.items():
        if name == "unknown":
            errs.append("types: `unknown` is not a rule; it is what has none")
        if not isinstance(t, dict) or not t.get("what") or t.get("action") not in ACTIONS:
            errs.append(f"types.{name}: needs `what` and `action` ({', '.join(ACTIONS)})")
    for s in meta.get("senders") or []:
        if not (s.get("channel_id") or s.get("handle")) or s.get("type") not in types:
            errs.append(f"senders: {s} needs `channel_id` or `handle`, and a `type` from types")
    if errs:
        raise ReaderError(f"{path.name}: " + "; ".join(errs))
    return meta


def watch_plan(value) -> dict | str:
    """`stop`, or the phases as {name: the age in days it lasts to}, in order and growing."""
    if isinstance(value, str) and value.strip().lower() == "stop":
        return "stop"
    if not isinstance(value, dict) or not value:
        raise ReaderError("a map like {daily: 14, weekly: 60}, or stop")
    names = [n for n, _ in PHASES]
    unknown = [k for k in value if k not in names]
    if unknown:
        raise ReaderError(f"unknown phases {unknown}; the phases are {', '.join(names)}")
    last = 0
    for n in names:
        if n in value:
            if not isinstance(value[n], int) or isinstance(value[n], bool) or value[n] <= last:
                raise ReaderError(f"{n}: a whole number of days, larger than the phase before")
            last = value[n]
    return value


def sender_type(rules: dict, who: dict) -> str:
    for s in rules.get("senders") or []:
        if (s.get("channel_id") and s["channel_id"] == who.get("channel_id")) or \
           (s.get("handle") and str(s["handle"]).lower() == str(who.get("handle") or "").lower()):
            return s["type"]
    return ""


# ---------- the project and its posts ----------

@dataclass
class Project:
    key: str
    repo: Path        # the git checkout the project lies in
    folder: Path      # the project's folder
    posts: Path       # its marketing/posts/ folder: <yyyy>/<mm>/<stem>.md and .csv per post, on every channel
    written: set = field(default_factory=set)
    created: set = field(default_factory=set)   # the cases written in this run
    reopened: list = field(default_factory=list)  # (case, status): a reply on a decided case, for the coordinator

    def rel(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.folder.resolve()).as_posix()
        except ValueError:
            return str(path)


def repo_of(folder: Path) -> Path:
    for p in [folder, *folder.parents]:
        if (p / ".git").exists():
            return p
    return folder


def marketing_of(folder: Path) -> Path:
    """A project's marketing folder: `marketing:` in its feature.yaml, else in its own floor plan, else marketing/
    (where-things-lie section 1; a path from the project's folder, so it can be numbered, e.g. 03-social-media/)."""
    for plan in (folder / "feature.yaml", folder / ".heimai" / "heimai.yaml", folder / "heimai.yaml", folder / "heim.yaml"):
        if plan.is_file():
            value = floor.read_yaml(plan).get("marketing")
            if value:
                return (folder / str(value)).resolve()
    return folder / DEFAULT_MARKETING


def project_of(path: str) -> Project:
    folder = Path(path).resolve()
    if not folder.is_dir():
        raise ReaderError(f"no project folder at {path}")
    return Project(folder.name, repo_of(folder), folder, marketing_of(folder) / er.POSTS)


def is_readers(meta: dict, account: str) -> bool:
    """A post record of this order: its `channel:` is youtube-<the order's channel>; a record with no `channel:` (one
    written before 2026-12-14) is on YouTube by `platform:` and of the order's channel by `account:`."""
    if meta.get("channel"):
        return str(meta["channel"]) == er.channel_name(PLATFORM, account)
    return er.platform_of(meta) == PLATFORM and str(meta.get("account") or "") == account


def post_records(project: Project, account: str, posts) -> tuple[list[Path], bool]:
    """The post records the order names, or every YouTube post of the channel when it says `due`; and whether `due`.
    A named post is its stem (`2026-12-01-youtube-wheel-basics`, with or without `.md`), `<yyyy>/<mm>/<stem>`, or a path."""
    names = posts if isinstance(posts, list) else [p.strip() for p in str(posts or "").split(",") if p.strip()]
    if names == ["due"]:
        found = []
        for rec in sorted(project.posts.glob("[0-9][0-9][0-9][0-9]/[0-9][0-9]/*.md")):
            meta, _ = er.front(rec)
            if is_readers(meta, account):
                found.append(rec)
        return found, True
    out = []
    for n in names:
        bare = n[:-3] if n.endswith(".md") else n
        if Path(n).is_absolute():
            rec = Path(bare + ".md")
        elif "/" in bare:
            rec = project.posts / (bare + ".md")
        else:
            rec = next(iter(sorted(project.posts.glob(f"[0-9][0-9][0-9][0-9]/[0-9][0-9]/{bare}.md"))), project.posts / (bare + ".md"))
        if not rec.is_file():
            raise ReaderError(f"no post record {n} in {project.rel(project.posts)}")
        meta, _ = er.front(rec)
        if not is_readers(meta, account):
            raise ReaderError(f"{n} is a post of {meta.get('platform') or meta.get('channel')!r} {meta.get('account')!r}, "
                              f"not of youtube {account!r}")
        out.append(rec)
    if not out:
        raise ReaderError("posts: `due`, or the post records to read")
    return out, False


def key_of(project: Project, rec: Path) -> str:
    """The post's name in a reading: `<yyyy>/<mm>/<stem>` from posts/."""
    return rec.resolve().relative_to(project.posts.resolve()).with_suffix("").as_posix()


def published_of(rec: Path, meta: dict) -> date:
    for value in (meta.get("posted"), rec.stem):
        try:
            return date.fromisoformat(str(value or "")[:10])
        except ValueError:
            continue
    raise ReaderError(f"{rec.stem}: no `posted` time and no date in the record's name")


def last_reading(rec: Path) -> str:
    """The time of the latest `views` row in the post's CSV, else empty."""
    seen = [r["seen"] for r in er.csv_rows(rec) if r["kind"] == "views" and r["seen"]]
    return max(seen) if seen else ""


def is_due(rec: Path, meta: dict, rules: dict, today: date, listed: bool) -> tuple[bool, str]:
    """Read today? A post past its plan is never read; a listed post inside its plan is read; under `due`, a post is
    read when its phase's days have passed since its last reading."""
    try:
        plan = watch_plan(meta["watch"]) if meta.get("watch") not in (None, "", "default") else watch_plan(rules.get("watch"))
    except ReaderError as e:
        raise ReaderError(f"{rec.stem}: watch: {e}") from None
    if plan == "stop":
        return False, "its watch plan says stop"
    age = (today - published_of(rec, meta)).days
    phase = next(((n, every) for n, every in PHASES if n in plan and age <= plan[n]), None)
    if not phase:
        return False, f"let go: {age} days old, past its plan ({', '.join(f'{k} to {v}' for k, v in plan.items())})"
    last = last_reading(rec)
    if listed:
        return True, f"listed in the order; {phase[0]}, {age} days old"
    if not last:
        return True, f"{phase[0]}, {age} days old, never read"
    since = (today - date.fromisoformat(last[:10])).days
    if since >= phase[1]:
        return True, f"{phase[0]}, {age} days old, last read {last[:10]}"
    return False, f"{phase[0]}, read {last[:10]}; next in {phase[1] - since} day{'s' if phase[1] - since != 1 else ''}"


# ---------- read: what is new, as a reading in social-round's shape ----------

def who_of(a: dict) -> dict:
    out = {"channel": PLATFORM, "name": a.get("name", "")}
    for k in ("handle", "address", "channel_id"):
        if a.get(k):
            out[k] = a[k]
    return out


def item_of(c: dict, parent: str = "") -> dict:
    item = {"id": c["id"], "from": who_of(c["author"]), "received": c["published"], "text": c["text"],
            "likes": c.get("likes", ""), "original": c["link"], "summary": ""}
    if parent:
        item["parent"] = parent
    return item


def read_post(client: youtube.Client, project: Project, rec: Path, meta: dict, rules: dict) -> tuple[dict, list[str]]:
    """One post's reading: its numbers, and every comment with no case yet and every reply not yet in its case."""
    address = str(meta.get("address") or "").strip()
    if not address:
        raise ReaderError(f"{rec.stem}: the record has no address yet")
    video = youtube.get_video(client, address)
    last = last_reading(rec)
    since = None
    if last:  # a day's margin for the time zone; what is already written is known by its id, never by its time
        since = (datetime.fromisoformat(last[:16]) - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    threads = youtube.get_comments(client, address, since)
    own = str(rules.get("channel_id") or "")
    items, notes = [], []
    for t in threads["comments"]:
        case = er.stem_dir(rec) / f"{er.safe_id(t['id'])}.md"
        held = case.read_text(encoding="utf-8") if case.is_file() else ""
        if not held:
            if own and t["author"].get("channel_id") == own:
                notes.append(f"{rec.stem}: comment {t['id']} is the account's own, not a case")
                continue  # its replies are not cases either
            item = item_of(t)
            item.update({"type": sender_type(rules, t["author"]), "topics": [], "keywords": []})
            if item["type"]:
                item["typed_by"] = "sender rule"
            items.append(item)
        for r in t["replies"]:
            if r["id"] not in held:
                items.append(item_of(r, parent=t["id"]))
    if threads.get("disabled"):
        notes.append(f"{rec.stem}: comments are turned off on the video")
    if threads.get("more"):
        notes.append(f"{rec.stem}: more comment pages than were read (--max-pages)")
    post = {"address": address, "folder": key_of(project, rec), "published": video["published"][:10], "text": video["title"],
            "numbers": {"views": video["views"], "likes": video["likes"], "comments": video["comments"]},
            "comments": items}
    return post, notes


# ---------- write: check the judged reading, then write it in social-round's shapes ----------

def check_reading(reading: dict, rules: dict, account: str) -> list[str]:
    errs = []
    if str(reading.get("platform") or "").lower() != PLATFORM:
        errs.append("the reading is not a youtube reading")
    if str(reading.get("account") or "") != account:
        errs.append(f"the reading is of {reading.get('account')!r}, the order is for {account!r}")
    types = rules.get("types") or {}
    for post in reading.get("posts") or []:
        for c in post.get("comments") or []:
            where = f"{post.get('folder', '?')} comment {c.get('id', '?')}"
            if not str(c.get("summary") or "").strip():
                errs.append(f"{where}: no summary (its meaning, in one line written to be found)")
            elif len(str(c["summary"])) > 200:
                errs.append(f"{where}: the summary is over 200 characters")
            if c.get("parent"):
                continue
            if c.get("type") not in [*types, "unknown"]:
                errs.append(f"{where}: type {c.get('type')!r} is not one of the rules' types ({', '.join(types)}) or unknown")
            for key, most in (("topics", 5), ("keywords", 10)):
                vals = c.get(key)
                if not isinstance(vals, list) or not vals or not all(isinstance(v, str) and v.strip() for v in vals):
                    errs.append(f"{where}: {key} is a list of at least one word or phrase")
                elif len(vals) > most:
                    errs.append(f"{where}: at most {most} {key}")
    return errs


def add_proposals(reading: dict, rules: dict, today: date) -> None:
    """The light proposal a rule gives (a like, or no answer); a real answer is never the Reader's, it is Hugin's."""
    types = rules.get("types") or {}
    for post in reading.get("posts") or []:
        for c in post.get("comments") or []:
            if c.get("parent") or c.get("type") == "unknown":
                continue
            action = types[c["type"]]["action"]
            by = f"Proposed by {WORKER} from the account's rule for {c['type']}, {today.isoformat()}."
            if action == "like":
                c["proposal"], c["proposal_by"] = "Like", by
            elif action == "ignore":
                c["proposal"], c["proposal_by"] = f"No answer: {c['type']}, by the account's rule.", by


def yaml_list(values) -> str:
    return "[" + ", ".join(er.q(v) for v in values or []) + "]"


def timeline_line(item: dict) -> str:
    """One message in a case's `## Timeline`: date, channel, sender, its meaning, a link to the original."""
    who = item.get("from") or {}
    when = str(item.get("received") or "")[:16].replace("T", " ")
    meaning = " ".join(str(item.get("summary") or "").split())
    return f"- {when} · {PLATFORM} · {who.get('name') or who.get('handle') or '?'} · {meaning} · [original]({item['original']})"


def case_text(item: dict, account: str, post_address: str) -> str:
    """A case in social-round's shape (where-things-lie, the case), with what a reader judges: type, summary, topics,
    keywords, the original's link, and a `## Timeline` before the proposal."""
    who = item.get("from") or {}
    lines = ["---", "from:", f"  channel: {er.q(PLATFORM)}"]
    for k in ("handle", "address"):
        if who.get(k):
            lines.append(f"  {k}: {er.q(who[k])}")
    proposal = str(item.get("proposal") or "").strip()
    lines += [
        f"  name: {er.q(who.get('name'))}",
        f"channel: {er.q(PLATFORM)}",
        f"account: {er.q(account)}",
        "kind: comment",
        f"type: {item['type']}",
        f"summary: {er.q(' '.join(str(item['summary']).split()))}",
        f"topics: {yaml_list(item['topics'])}",
        f"keywords: {yaml_list(item['keywords'])}",
        f"original: {er.q(item['original'])}",
        f"received: {er.q(item.get('received'))}",
        f"status: {'proposed' if proposal else 'new'}",
        "---",
        (item.get("text") or "").strip(),
        "",
        f"**On:** [the post]({post_address})" + (f"\n\n**Reply to:** comment {item['parent']}" if item.get("parent") else ""),
        "",
        "## Timeline",
        "",
        timeline_line(item),
        "",
        "## Proposal",
        "",
    ]
    if proposal:
        lines += [f"*{item['proposal_by']}*", "", proposal, ""]
    lines += ["## Done", ""]
    return "\n".join(lines)


def attach_reply(case: Path, item: dict) -> tuple[str, str]:
    """A reply added as one line to its comment's case `## Timeline`, once. Only a line is added: nothing else in the
    case changes, its status included, so a decided case stays decided and the reply is reported instead."""
    text = case.read_text(encoding="utf-8")
    if str(item["id"]) in text:
        return "", ""
    line = timeline_line(item)
    m = re.search(r"^## Timeline[ \t]*\r?\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if m:
        block = m.group(1).rstrip("\n")
        new = text[:m.start(1)] + (block + "\n" if block else "\n") + line + "\n\n" + text[m.end(1):]
    else:  # a case written before cases had a timeline gets one before its proposal
        new = re.sub(r"^## Proposal", lambda _: f"## Timeline\n\n{line}\n\n## Proposal", text, count=1, flags=re.M)
    case.write_text(new, encoding="utf-8", newline="")
    status = str(er.front(case)[0].get("status") or "")
    decided = status not in ("new", "proposed")
    return "reply added to the timeline" + (f"; the case is {status}, so the coordinator looks again" if decided else ""), \
        (status if decided else "")


def csv_comment(project: Project, rec: Path, c: dict, read_at: str) -> None:
    """The comment's (or reply's) row in the post's CSV, once; its case file, when it has one, stays beside the post."""
    if any(r["id"] == str(c["id"]) and r["kind"] in ("comment", "reply") for r in er.csv_rows(rec)):
        return
    who = c.get("from") or {}
    er.append_rows(rec, [{"seen": read_at[:16], "at": str(c.get("received") or "")[:16], "kind": "reply" if c.get("parent") else "comment",
                          "name": who.get("name") or "", "profile": who.get("address") or who.get("handle") or "",
                          "id": str(c["id"]), "text": (c.get("text") or "").strip(), "link": str(c.get("original") or "")}])
    project.written.add(er.csv_of(rec))


def write_post(project: Project, post: dict, account: str, read_at: str, log: list[str], counts: dict) -> None:
    rec = project.posts / f"{post['folder']}.md"
    folder = er.stem_dir(rec)
    meta, _ = er.front(rec)
    if str(meta.get("address") or "").strip() != str(post.get("address") or "").strip():
        raise ReaderError(f"{post['folder']}: the record's address is not the reading's")
    if meta.get("status") in ("posted", "approved"):  # as social-round's round does: watched from its first reading
        rec.write_text(er.set_front_value(rec.read_text(encoding="utf-8"), "status", "watching"), encoding="utf-8", newline="")
        project.written.add(rec)
        log.append(f"{project.rel(rec)} · watching")
    if post.get("numbers") and er.add_numbers(rec, read_at, post["numbers"]):
        project.written.add(er.csv_of(rec))
        counts["numbers"] += 1
        n = post["numbers"]
        log.append(f"{project.rel(er.csv_of(rec))} · numbers read (views {n.get('views')}, likes {n.get('likes')}, comments {n.get('comments')})")
    for c in post.get("comments") or []:
        parent = folder / f"{er.safe_id(c['parent'])}.md" if c.get("parent") else None
        if parent and parent.is_file():
            what, decided = attach_reply(parent, c)
            if what:
                csv_comment(project, rec, c, read_at)
                if decided:
                    project.reopened.append((parent, decided, c))
                project.written.add(parent)
                counts["replies"] += 1
                log.append(f"{project.rel(parent)} · {what}")
            continue
        path = folder / f"{er.safe_id(c['id'])}.md"
        if path.exists():  # a case is never rewritten: its status and proposal may already be the person's
            continue
        if parent:  # a reply whose comment has no case: kept as its own case, so nothing is lost
            c = {**c, "type": c.get("type") or "unknown", "topics": c.get("topics") or ["reply"],
                 "keywords": c.get("keywords") or ["reply"]}
        er.write_new(path, case_text(c, account, post["address"]))
        csv_comment(project, rec, c, read_at)
        project.written.add(path)
        project.created.add(path)
        counts["cases"] += 1
        log.append(f"{project.rel(path)} · comment written as a case ({c['type']}{', proposed' if c.get('proposal') else ''})")


def for_coordinator(reading: dict, rules: dict, project: Project) -> list[str]:
    types = rules.get("types") or {}
    out = []
    for post in reading.get("posts") or []:
        for c in post.get("comments") or []:
            if c.get("parent"):
                continue
            case = project.posts / str(post.get("folder")) / f"{er.safe_id(c['id'])}.md"
            if case not in project.created:
                continue
            path = project.rel(case)
            text = er.excerpt(c.get("text", ""), 80)
            if c.get("type") == "unknown":
                out.append(f"- unknown: no rule fits; propose a rule for the account, and an answer · {path} · \"{text}\"")
            elif types[c["type"]]["action"] == "coordinator":
                out.append(f"- {c['type']}: an answer to propose · {path} · \"{text}\"")
    for case, status, c in project.reopened:
        out.append(f"- a reply on a {status} case: look again · {project.rel(case)} · \"{er.excerpt(c.get('text', ''), 80)}\"")
    return out


def commit(project: Project, account: str, now: datetime) -> str:
    repo = project.repo
    if not (repo / ".git").exists():
        return f"not committed: {repo.name} is not a git checkout"
    rels = sorted({p.resolve().relative_to(repo.resolve()).as_posix() for p in project.written})
    if not rels:
        return ""
    subprocess.run(["git", "-C", str(repo), "add", "--", *rels], check=True)
    if subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet", "--", *rels]).returncode:
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m",
                        f"youtube-reader: {account}, {now:%Y-%m-%d %H:%M}", "--", *rels], check=True)
        return f"committed in {repo.name}"
    return ""


# ---------- the commands ----------

def cmd_plan(a, project, rules, today, now) -> int:
    recs, due_mode = post_records(project, a.account, a.posts)
    rows = []
    for rec in recs:
        meta, _ = er.front(rec)
        read, why = is_due(rec, meta, rules, today, listed=not due_mode)
        rows.append({"post": rec.stem, "read": read, "why": why})
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return 0


def cmd_read(a, project, rules, today, now) -> int:
    recs, due_mode = post_records(project, a.account, a.posts)
    client = youtube.client_from(a.fixtures)
    posts, skipped = [], []
    for rec in recs:
        meta, _ = er.front(rec)
        read, why = is_due(rec, meta, rules, today, listed=not due_mode)
        if not read:
            skipped.append(f"{rec.stem}: {why}")
            continue
        post, notes = read_post(client, project, rec, meta, rules)
        posts.append(post)
        skipped += notes
    reading = {"platform": PLATFORM, "account": a.account, "read_at": now.strftime("%Y-%m-%dT%H:%M"),
               "reader": "youtube-reader", "project": str(project.folder), "rules": str(Path(a.rules).resolve()),
               "posts": posts, "skipped": skipped, "units": client.units,
               "to_judge": sum(1 for p in posts for c in p["comments"])}
    text = json.dumps(reading, ensure_ascii=False, indent=2)
    if not a.out:
        print(text)
        return 0
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text + "\n", encoding="utf-8")
    print(f"wrote {a.out}: {len(posts)} post{'s' if len(posts) != 1 else ''} read, {reading['to_judge']} "
          f"comment{'s' if reading['to_judge'] != 1 else ''} and replies to judge, {client.units} quota units")
    for s in skipped:
        print(f"skipped {s}")
    return 0


def cmd_write(a, project, rules, today, now) -> int:
    reading = json.loads(Path(a.reading).read_text(encoding="utf-8"))
    errs = check_reading(reading, rules, a.account)
    for post in reading.get("posts") or []:
        if not (project.posts / f"{post.get('folder') or ''}.md").is_file():
            errs.append(f"{post.get('folder')}: no post record in {project.rel(project.posts)}")
    if errs:
        raise ReaderError("the reading is not ready to write, nothing written:\n  " + "\n  ".join(errs))
    if a.check:
        print("the reading is ready to write")
        return 0
    add_proposals(reading, rules, today)
    log, counts = [], {"numbers": 0, "cases": 0, "replies": 0}
    read_at = str(reading.get("read_at") or now.strftime("%Y-%m-%dT%H:%M"))
    for post in reading.get("posts") or []:
        write_post(project, post, a.account, read_at, log, counts)
    stamp = now.strftime("%Y-%m-%d %H:%M")
    print("\n".join(f"- {stamp} · {project.key} · {line}" for line in log) if log else "nothing new to write")
    print("written: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    asks = for_coordinator(reading, rules, project)
    if asks:
        print("for the coordinator:\n" + "\n".join(asks))
    for s in reading.get("skipped") or []:
        print(f"skipped {s}")
    if a.commit:
        done = commit(project, a.account, now)
        if done:
            print(done)
    return 0


def main(argv: list[str] | None = None) -> int:
    youtube.utf8_stdout()
    ap = argparse.ArgumentParser(description="YouTube Reader's fixed steps (see tool.md).")
    ap.add_argument("--today", help=argparse.SUPPRESS)
    ap.add_argument("--now", help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def order_args(s):
        s.add_argument("--project", required=True, help="the project folder the posts lie in")
        s.add_argument("--rules", required=True, help="the account's rules file")
        s.add_argument("--account", required=True, help="the channel, as the rules and the post records name it")

    s = sub.add_parser("plan", help="which posts are read today, by their watch plan")
    order_args(s)
    s.add_argument("--posts", required=True, help="due, or the post records (their stems), comma-separated")
    s = sub.add_parser("read", help="read what is new on the posts due, as a reading to judge")
    order_args(s)
    s.add_argument("--posts", required=True)
    s.add_argument("--out", help="write the reading here (default: print it)")
    s.add_argument("--fixtures", help="recorded API responses instead of the network")
    s = sub.add_parser("write", help="check the judged reading and write it")
    s.add_argument("reading")
    order_args(s)
    s.add_argument("--check", action="store_true", help="only check that the reading is judged and fits the rules")
    s.add_argument("--commit", action="store_true", help="commit the files written, in the project's repo")
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now()
    today = date.fromisoformat(a.today) if a.today else now.date()
    try:
        project = project_of(a.project)
        rules = load_rules(Path(a.rules), a.account)
        return {"plan": cmd_plan, "read": cmd_read, "write": cmd_write}[a.cmd](a, project, rules, today, now)
    except (ReaderError, er.RoundError, youtube.YouTubeError, floor.FloorError, json.JSONDecodeError) as e:
        print(f"youtube-reader: {e}", file=sys.stderr)
        return 2 if youtube.KEY_ENV in str(e) else 1


if __name__ == "__main__":
    sys.exit(main())
