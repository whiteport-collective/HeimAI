"""The Post button (Agents Quarters story 4.5): a finished production posted through Hugin.

The person chooses the account and the time on a finished production and clicks Post. That click is the approval of
that post, on that account, at that time (hugin-mandate). The studio then:

1. writes the post record in the production's project, `marketing/posts/<yyyy>/<mm>/<date>-<platform>-<slug>.md`
   with its `.csv` beside it (the header only; the post format of 2026-12-21, HEI-374; the date is the planned one, and
   Hugin's `posted` renames both to the publishing day; the platform's name in lowercase; the marketing folder `marketing:` in the project's feature.yaml or floor plan, else `marketing/`),
   naming its `channel:` (`<platform>-<account>` in lowercase, its document in `marketing/channels/`), with
   `status: approved` and no address (where-things-lie, the record at publish time), found through the ravens'
   instructions in the owner's Heim, which name the projects Hugin and Munin follow and the profiles each can be
   posted on;
2. commits those two files and pushes them, so Hugin on the Lighthouse reads it;
3. pings Hugin through Paperclip with an issue naming the record. Hugin posts it when its time comes and writes the
   address in the record (social-round `posts` and `posted`); Munin watches it from there. A ping that fails is not
   lost: Hugin's round takes every approved record that is due (his run file, `.heimai/paperclip/hugin.md`).

The studio writes nothing else and runs git only for this file. Who the owner's Heim is: this Heim when it has the
ravens' instructions, else `ravens_heim:` in the customization's settings.yaml or in ~/.heimai/me.md, else `--ravens-heim`.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent.parent / "tools" / "social-round" / "round.py"
OPEN = ("proposed", "approved", "posted", "watching")   # a record in these is the same post again


def _round():
    """social-round's round.py, which reads the ravens' instructions the same way their round does."""
    spec = importlib.util.spec_from_file_location("social_round", ROUND)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["social_round"] = mod   # its dataclasses look their module up there
    spec.loader.exec_module(mod)
    return mod


R = _round()


class PostError(Exception):
    def __init__(self, status: int, text: str):
        super().__init__(text)
        self.status = status


def owner_of(studio_root: Path, ravens_heim: str | None):
    """The owner's Heim with the ravens' instructions: this Heim when it has them, else the one configured."""
    tried = []
    for heim in [studio_root, *([Path(ravens_heim).expanduser()] if ravens_heim else [])]:
        try:
            return R.load_owner(str(heim), None), None
        except (R.RoundError, R.floor.FloorError) as e:
            tried.append(str(e))
    why = tried[-1] if ravens_heim else "this Heim has no instructions for Hugin and Munin, and no ravens_heim: names the owner's Heim"
    return None, why


def project_of(owner, project_dir: Path):
    """The project in the ravens' instructions whose folder is this one, or None."""
    here = project_dir.resolve()
    return next((p for p in owner.projects.values() if p.folder.resolve() == here), None)


def accounts_of(owner, key: str) -> list[dict]:
    return [{"platform": str(pr.get("platform", "")).lower(), "account": str(pr.get("account", ""))}
            for pr in owner.profiles if key in (pr.get("projects") or [])]



def records_of(project, production: str | None = None) -> list[dict]:
    """The post records in the project's marketing/posts/, those of one production when it is given."""
    out = []
    marketing = project.marketing
    for rec in R.post_records(project):
        meta, _ = R.front(rec)
        if production and str(meta.get("production") or "") != production:
            continue
        out.append({"folder": rec.with_suffix("").relative_to(marketing).as_posix(), "channel": str(meta.get("channel") or ""),
                    "platform": str(meta.get("platform") or ""), "account": str(meta.get("account") or ""),
                    "status": str(meta.get("status") or ""), "address": str(meta.get("address") or ""),
                    "when": str(meta.get("when") or ""), "approved_by": str(meta.get("approved_by") or ""),
                    "approved": str(meta.get("approved") or ""), "production": str(meta.get("production") or "")})
    return out


def options(studio_root: Path, project_dir: Path, production: str, ravens_heim: str | None) -> dict:
    """What the Post dialog offers: the accounts this project may be posted on, the posts already made, or why none."""
    owner, why = owner_of(studio_root, ravens_heim)
    if not owner:
        return {"accounts": [], "posts": [], "reason": why}
    p = project_of(owner, project_dir)
    if not p:
        return {"accounts": [], "posts": [], "reason": f"Hugin and Munin do not follow this project: add it to the projects in "
                                                      f"{owner.floor.rel(owner.ravens / 'instructions.md')} in {owner.floor.root.name}"}
    acc = accounts_of(owner, p.key)
    return {"project": p.key, "accounts": acc, "posts": records_of(p, production),
            "reason": None if acc else f"no profile in the ravens' instructions lists {p.key}"}


def parse_when(value, now: dt.datetime) -> str:
    """'now', or a local time to come as YYYY-MM-DDTHH:MM."""
    v = str(value or "").strip()
    if v == "now":
        return v
    try:
        t = dt.datetime.fromisoformat(v)
    except ValueError:
        raise PostError(400, "when must be now or a time like 2026-12-10T09:00")
    if t.tzinfo:
        t = t.astimezone().replace(tzinfo=None)
    if t <= now.replace(tzinfo=None):
        raise PostError(400, "that time has passed: choose now or a time to come")
    return t.strftime("%Y-%m-%dT%H:%M")


def record_text(*, platform, account, campaign, user, approved, when, production, prod: dict, text) -> str:
    q = R.q
    lines = [
        "---",
        'address: ""',
        f"channel: {q(R.channel_name(platform, account))}",
        f"platform: {q(platform)}",
        f"account: {q(account)}",
        f"campaign: {q(campaign)}",
        f"approved_by: {q(user)}",
        f"approved: {q(approved)}",
        'posted_by: ""',
        "status: approved",
        f"when: {q(when)}",
        f"production: {q(production)}",
        f"title: {q(prod.get('title'))}",
        f"film: {q(prod.get('film'))}",
        f"version: {q(prod.get('version'))}",
        f"media: {q(prod.get('file'))}",
        f"drive_id: {q(prod.get('drive_id'))}",
        "ordered_from: viska-studio",
        "---",
        text.strip(),
        "",
        f"Approved with the Post button in Viska Studio by {user} on {approved[:16].replace('T', ' ')}, "
        f"for {'at once' if when == 'now' else when.replace('T', ' ')}. Hugin posts it and writes the address above.",
        "",
    ]
    return "\n".join(lines)


def git(repo: Path, *args, timeout=60):
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).strip()


def commit_and_push(repo: Path, path: Path | list[Path], message: str) -> str | None:
    """Commit these files (a record and its CSV) and push; None when pushed, else why not (the commit stays)."""
    rels = [q.resolve().relative_to(repo.resolve()).as_posix() for q in (path if isinstance(path, list) else [path])]
    code, out = git(repo, "add", "--", *rels)
    if code:
        return f"git add failed: {out[:200]}"
    code, out = git(repo, "commit", "-q", "-m", message, "--", *rels)
    if code:
        return f"git commit failed: {out[:200]}"
    code, out = git(repo, "push", "-q", timeout=120)
    return None if code == 0 else f"committed, but the push failed: {out[:200]}"


def paperclip_ping(title: str, description: str, *, api: str, company: str) -> str:
    """An issue for Hugin in Paperclip; its identifier. Raises PostError when Paperclip or Hugin is not there."""
    def call(method, path, body=None):
        req = urllib.request.Request(api.rstrip("/") + path, method=method, headers={"Content-Type": "application/json"},
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            raise PostError(502, f"Paperclip answered {e.code}")
        except (urllib.error.URLError, OSError) as e:
            raise PostError(502, f"Paperclip does not answer at {api} ({getattr(e, 'reason', e)})")

    items = lambda d: d if isinstance(d, list) else (d or {}).get("items", [])
    c = next((x for x in items(call("GET", "/companies")) if x["name"].lower() == company.lower()), None)
    if not c:
        raise PostError(502, f"no company named {company} in Paperclip")
    hugin = next((a for a in items(call("GET", f"/companies/{c['id']}/agents")) if a["name"].lower() == "hugin"), None)
    if not hugin:
        raise PostError(502, f"{company} has no agent named Hugin in Paperclip yet")
    issue = call("POST", f"/companies/{c['id']}/issues", {"title": title[:111], "description": description,
                                                            "status": "todo", "assigneeAgentId": hugin["id"]})
    return str((issue or {}).get("identifier") or "")


def approve(*, studio_root: Path, project_dir: Path, production: str, prod: dict, body: dict, user: str,
            ravens_heim: str | None, ping=None, push=commit_and_push, now: dt.datetime | None = None) -> dict:
    """The Post click: the record in the project, its commit and push, the ping. Raises PostError on a refusal."""
    now = now or dt.datetime.now().astimezone()
    if not prod.get("finished"):
        raise PostError(409, "only a finished production is posted: approve it first")
    owner, why = owner_of(studio_root, ravens_heim)
    if not owner:
        raise PostError(409, why)
    p = project_of(owner, project_dir)
    if not p:
        raise PostError(409, "Hugin and Munin do not follow this project")
    platform, account = str(body.get("platform") or "").lower(), str(body.get("account") or "")
    if {"platform": platform, "account": account} not in accounts_of(owner, p.key):
        raise PostError(400, f"{platform} {account} is not a profile this project is posted on")
    text = str(body.get("text") or "").strip()
    if not text:
        raise PostError(400, "write the post's text first")
    when = parse_when(body.get("when"), now)
    for r in records_of(p, production):
        if r["platform"] == platform and r["account"] == account and r["status"] in OPEN:
            raise PostError(409, f"already approved for {platform} {account}: {p.marketing.name}/{r['folder']}")
    day = now.date().isoformat() if when == "now" else when[:10]
    approved = now.isoformat(timespec="minutes")
    path = R.post_record(p, day, platform, R.slug(prod.get('title') or production))
    R.write_new(path, record_text(platform=platform, account=account, campaign=str(prod.get("campaign") or p.key), user=user,
                                  approved=approved, when=when, production=production, prod=prod, text=text))
    R.ensure_csv(path)
    rel = path.resolve().relative_to(p.repo.resolve()).as_posix()
    out = {"record": f"{p.repo.name}:{rel}", "when": when, "platform": platform, "account": account, "pushed": False, "issue": "", "ping": ""}
    unpushed = push(p.repo, [path, R.csv_of(path)], f"viska-studio: Post approved, {prod.get('title') or production} on {platform} {account}")
    if unpushed:
        out["ping"] = unpushed
        return out
    out["pushed"] = True
    title = f"Post: {prod.get('title') or production} on {platform} {account}" + ("" if when == "now" else f" at {when.replace('T', ' ')}")
    desc = (f"{user} clicked Post in Viska Studio on {approved[:16].replace('T', ' ')}: the approval of this post, on this "
            f"account, at this time (hugin-mandate). Post it {'at once' if when == 'now' else 'at ' + when.replace('T', ' ')}, "
            f"write the address in the record and watch it, as `.heimai/paperclip/hugin.md` says (A Post).\n\n"
            f"**The record:** `{p.repo.name}:{rel}`, on `origin` of {p.repo.name}.")
    try:
        out["issue"] = (ping or default_ping)(title, desc)
    except PostError as e:
        out["ping"] = str(e)
    return out


def default_ping(title: str, desc: str) -> str:
    """Paperclip at PAPERCLIP_API, else paperclip_api: in settings.yaml or ~/.heimai/me.md, else on this computer."""
    api = os.environ.get("PAPERCLIP_API") or SETTINGS.get("paperclip_api") or _me("paperclip_api") or "http://127.0.0.1:3100/api"
    company = SETTINGS.get("paperclip_company") or _me("paperclip_company") or "HeimAI-Dev"
    return paperclip_ping(title, desc, api=str(api), company=str(company))


SETTINGS: dict = {}   # the customization's settings.yaml, set by the server at start


def _me(key: str) -> str | None:
    p = Path.home() / ".heimai" / "me.md"
    if p.exists():
        m = re.search(rf"^{re.escape(key)}:\s*([^#\n]+?)\s*(?:#.*)?$", p.read_text(encoding="utf-8", errors="replace"), re.M)
        if m:
            return m.group(1).strip().strip('"')
    return None


def ravens_heim_setting(arg: str | None) -> str | None:
    """--ravens-heim, else ravens_heim: in settings.yaml, else in ~/.heimai/me.md."""
    return arg or SETTINGS.get("ravens_heim") or _me("ravens_heim")
