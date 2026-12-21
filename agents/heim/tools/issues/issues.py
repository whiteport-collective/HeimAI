"""The development plan as GitHub issues (decision 66): an issue short enough to read on a phone, a parent with its pieces
as sub-issues, each on the project board; an issue made from a thread's point marks the point with its number.

  python issues.py board  [--owner whiteport-collective] [--title "Heim development"]
  python issues.py new    --repo <owner/repo> --title "…" --why "…" --done "…" [--done "…"] [--type Task|Bug|Feature]
                          [--label <product>] [--parent <n>] [--link <url>] [--thread <file> --point "<words>"]
                          [--board "Heim development"] [--dry-run]

The agent writes the title, the why and the done-means; the script only makes what it is given, so an issue never
carries a story's paragraphs. Every write goes through the GitHub CLI (gh), signed in as the person.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
BOARD = "Heim development"
OWNER = "whiteport-collective"
TYPES = ("Task", "Bug", "Feature")


class IssueError(Exception):
    pass


def gh(*args: str, data: str | None = None) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", input=data)
    if r.returncode != 0:
        raise IssueError(f"gh {' '.join(args[:3])}: {(r.stderr or r.stdout).strip()[:400]}")
    return r.stdout


def body_of(why: str, done: list[str], links: list[str], point: str | None) -> str:
    """The issue's text: why, done means as a checklist, links; nothing more."""
    parts = [f"**Why:** {why.strip()}", "", "**Done means:**", *[f"- [ ] {d.strip()}" for d in done]]
    if links or point:
        parts += ["", "**Rests on:**", *[f"- {l}" for l in links], *([f"- the thread's point: {point}"] if point else [])]
    return "\n".join(parts) + "\n"


def board_number(owner: str, title: str, make: bool) -> int | None:
    out = json.loads(gh("project", "list", "--owner", owner, "--format", "json", "--limit", "100"))
    for p in out.get("projects", []):
        if p.get("title") == title:
            return int(p["number"])
    if not make:
        return None
    made = json.loads(gh("project", "create", "--owner", owner, "--title", title, "--format", "json"))
    return int(made["number"])


def ensure_label(repo: str, label: str) -> None:
    gh("label", "create", label, "-R", repo, "--force", "--color", "5b6cff", "--description", f"the product {label}")


def set_type(repo: str, number: int, kind: str) -> None:
    owner, name = repo.split("/")
    q = ("query($o:String!,$n:String!,$i:Int!){repository(owner:$o,name:$n){issue(number:$i){id} "
         "issueTypes(first:20){nodes{id name}}}}")
    d = json.loads(gh("api", "graphql", "-f", f"query={q}", "-F", f"o={owner}", "-F", f"n={name}", "-F", f"i={number}"))
    repo_d = d["data"]["repository"]
    tid = next((t["id"] for t in repo_d["issueTypes"]["nodes"] if t["name"].lower() == kind.lower()), None)
    if not tid:
        return
    m = "mutation($i:ID!,$t:ID!){updateIssueIssueType(input:{issueId:$i,issueTypeId:$t}){issue{number}}}"
    gh("api", "graphql", "-f", f"query={m}", "-F", f"i={repo_d['issue']['id']}", "-F", f"t={tid}")


def add_sub_issue(repo: str, parent: int, child: int) -> None:
    child_id = json.loads(gh("api", f"repos/{repo}/issues/{child}"))["id"]
    gh("api", "-X", "POST", f"repos/{repo}/issues/{parent}/sub_issues", "-F", f"sub_issue_id={child_id}")


def mark_point(thread: Path, words: str, url: str, number: int) -> None:
    """The thread's point keeps one line with the issue's number (decision 66), and a dated history row."""
    text = thread.read_text(encoding="utf-8")
    lines = text.split("\n")
    inside, hit = False, None
    for i, line in enumerate(lines):
        if line.startswith("## "):
            inside = line.strip() == "## Points"
            continue
        if inside and line.startswith("|") and words.lower() in line.split("|")[1].lower():
            hit = i
            break
    if hit is None:
        raise IssueError(f"no point in {thread} holds the words {words!r}")
    cells = re.split(r"(?<!\\)\|", lines[hit].strip()[1:-1])
    cells[-1] = f" issue [#{number}]({url}) "
    lines[hit] = "|" + "|".join(cells) + "|"
    thread.write_text("\n".join(lines), encoding="utf-8", newline="")
    tool = Path(__file__).resolve().parent.parent / "thread" / "thread.py"
    field = thread.parent.name
    subprocess.run([sys.executable, str(tool), "history", field, thread.stem, f"The point became issue #{number} ({url})",
                    "--note", "Idun", "--heim", str(heim_root(thread))], check=True, capture_output=True)


def heim_root(path: Path) -> Path:
    p = path.resolve()
    for up in [p, *p.parents]:
        if (up / ".heimai").is_dir() or (up / "heim.yaml").is_file():
            return up
    return p.parent


def cmd_board(a) -> int:
    n = board_number(a.owner, a.title, make=True)
    print(f"https://github.com/orgs/{a.owner}/projects/{n}")
    return 0


def cmd_new(a) -> int:
    if a.type not in TYPES:
        raise IssueError(f"--type is one of {', '.join(TYPES)}")
    if not a.done:
        raise IssueError("--done at least once: what done means, as a short line")
    if len(a.title) > 90:
        raise IssueError("the title is the outcome in plain words, under 90 characters")
    if bool(a.thread) != bool(a.point):
        raise IssueError("--thread and --point go together")
    body = body_of(a.why, a.done, a.link, a.point)
    if a.dry_run:
        print(f"would make in {a.repo}: [{a.type}] {a.title}" + (f" (label {a.label})" if a.label else "")
              + (f", under #{a.parent}" if a.parent else "") + f", on the board {a.board!r}\n\n{body}")
        return 0
    args = ["issue", "create", "-R", a.repo, "--title", a.title, "--body-file", "-"]
    if a.label:
        ensure_label(a.repo, a.label)
        args += ["--label", a.label]
    url = gh(*args, data=body).strip().splitlines()[-1]
    number = int(url.rstrip("/").rsplit("/", 1)[-1])
    set_type(a.repo, number, a.type)
    if a.parent:
        add_sub_issue(a.repo, a.parent, number)
    if a.board:
        owner = a.repo.split("/")[0]
        n = board_number(owner, a.board, make=True)
        try:
            gh("project", "item-add", str(n), "--owner", owner, "--url", url)
        except IssueError as e:   # the board took it already (its auto-add, or another run): not a failure
            if "already exists" not in str(e):
                raise
    if a.thread:
        mark_point(Path(a.thread), a.point, url, number)
    print(f"#{number} {url}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="The development plan as GitHub issues (decision 66).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("board", help="the project board, made when it is missing; prints its address")
    s.add_argument("--owner", default=OWNER)
    s.add_argument("--title", default=BOARD)
    s = sub.add_parser("new", help="an issue: title, why, done means; a label, a parent, the board, a thread's point")
    s.add_argument("--repo", required=True)
    s.add_argument("--title", required=True)
    s.add_argument("--why", required=True, help="why, the person's words with their date")
    s.add_argument("--done", action="append", default=[], help="one line of done means; give it once per line")
    s.add_argument("--type", default="Task")
    s.add_argument("--label")
    s.add_argument("--parent", type=int)
    s.add_argument("--link", action="append", default=[])
    s.add_argument("--thread")
    s.add_argument("--point")
    s.add_argument("--board", default=BOARD)
    s.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    try:
        return {"board": cmd_board, "new": cmd_new}[a.cmd](a)
    except IssueError as e:
        print(f"issues: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
