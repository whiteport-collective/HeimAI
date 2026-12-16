"""Send the person a message on Telegram from any agent, through the Lighthouse.

  python notify.py --from <agent> --text "…" [--link <url>] [--file <path>] [--silent] [--dry-run]
  python notify.py --from <agent> --text "…?" --ask [--where <handover>]   a question; prints its id
  python notify.py wait <id> [--minutes 30]                                 the person's answer, when it comes
  python notify.py answer <id> --text "…"                                   the own agent: route the answer back
  python notify.py questions                                                questions not yet answered

The way back (Mårten, 2026-11-18): a question gets an id in its header line (`… reply to this message within 30 min (#a3f2):`). The person answers it in
Telegram by replying to the message; the person's own agent, who reads the bot, sees the quoted header and runs
`answer`. Questions and answers are files in the Heim repo (`.heim/lighthouse/questions/<id>.md`,
`answers/<id>.md`), written and read through a bare clone of its own in ~/.heimai/lighthouse/, so the tool
never touches anyone's working copy and works from every computer. The repo is `lighthouse_repo:` in
~/.heimai/me.md (or LIGHTHOUSE_REPO).

Step 1 (Mårten, 2026-11-18): everything goes through the person's own agent's Telegram bot, with the agent's name
first, so he sees who is writing. Two ways, chosen by themselves:

  - On the Lighthouse, where OpenClaw runs: `openclaw message send` on the bot's channel. No key needed;
    OpenClaw holds the bot token.
  - On any other computer: Telegram's Bot API over HTTPS with the same bot. The token comes from the
    environment (TELEGRAM_BOT_TOKEN), handed over by bw.ps1 run for this run only:

      & $bw run -Name '<telegram_bot_item from ~/.heimai/me.md>' -Env TELEGRAM_BOT_TOKEN -- python notify.py --from Mimir --text "…"

Who to send to is read from ~/.heimai/me.md (`telegram_chat:`), or TELEGRAM_CHAT in the environment.
The script never prints the token.
"""
import argparse, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

QDIR, ADIR = ".heim/lighthouse/questions", ".heim/lighthouse/answers"


def me(key):
    """A `key: value` line from ~/.heimai/me.md, the per-computer file every agent reads at start."""
    p = Path.home() / ".heimai" / "me.md"
    if p.exists():
        m = re.search(rf"^{re.escape(key)}:\s*(.+?)\s*$", p.read_text(encoding="utf-8-sig"), re.M)
        if m:
            return m.group(1).strip().strip('"')
    return None


class Store:
    """Questions and answers as files in the Heim repo, through a bare clone in ~/.heimai/lighthouse/.

    A commit is built with a temporary index on top of the remote branch and pushed straight to it,
    so no working copy is touched: not the person's, not the own agent's on the Lighthouse."""

    def __init__(self):
        self.url = os.environ.get("LIGHTHOUSE_REPO") or me("lighthouse_repo")
        if not self.url:
            sys.exit("No Heim repo for questions: add `lighthouse_repo: <git url>` to ~/.heimai/me.md on this computer.")
        name = re.sub(r"(\.git)?/*$", "", self.url).rsplit("/", 1)[-1]
        self.dir = Path.home() / ".heimai" / "lighthouse" / (name + ".git")
        if not (self.dir / "HEAD").exists():
            self.dir.parent.mkdir(parents=True, exist_ok=True)
            r = subprocess.run(["git", "clone", "--bare", "--quiet", self.url, str(self.dir)], capture_output=True, text=True)
            if r.returncode:
                sys.exit("Could not clone the Heim repo: " + r.stderr.strip()[-300:])
        self.branch = self.git("symbolic-ref", "--short", "HEAD").strip() or "main"

    def git(self, *args, data=None, env=None, check=True):
        r = subprocess.run(["git", "--git-dir", str(self.dir), *args], input=data, capture_output=True,
                           env={**os.environ, **(env or {})})
        if check and r.returncode:
            raise RuntimeError(r.stderr.decode("utf-8", "replace").strip()[-300:])
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None

    def fetch(self):
        self.git("fetch", "--quiet", "origin", f"+refs/heads/{self.branch}:refs/heads/{self.branch}")

    def get(self, path, fetch=True):
        if fetch:
            self.fetch()
        return self.git("show", f"{self.branch}:{path}", check=False)

    def ls(self, folder):
        out = self.git("ls-tree", "--name-only", f"{self.branch}:{folder}", check=False) or ""
        return [n[:-3] for n in out.split() if n.endswith(".md")]

    def put(self, path, text, message):
        blob = self.git("hash-object", "-w", "--stdin", data=text.encode("utf-8")).strip()
        for _ in range(3):   # someone else may push in between: build on the new tip and try again
            self.fetch()
            fd, index = tempfile.mkstemp(prefix="lighthouse-index-")
            os.close(fd)
            os.remove(index)
            try:
                env = {"GIT_INDEX_FILE": index}
                self.git("read-tree", self.branch, env=env)
                self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
                tree = self.git("write-tree", env=env).strip()
            finally:
                if os.path.exists(index):
                    os.remove(index)
            commit = self.git("commit-tree", tree, "-p", self.branch, "-m", message).strip()
            if self.git("push", "--quiet", "origin", f"{commit}:refs/heads/{self.branch}", check=False) is not None:
                self.git("update-ref", f"refs/heads/{self.branch}", commit)
                return
        raise RuntimeError("the push was rejected three times")


def now():
    return datetime.now().astimezone().isoformat(timespec="minutes")


def front(text):
    """The `key: value` lines between the --- fences, and the body after them."""
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text or "", re.S)
    if not m:
        return {}, (text or "").strip()
    meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    return {k.strip(): v.strip() for k, v in meta.items()}, m.group(2).strip()


def norm_id(s):
    return s.strip().lstrip("#").lower()


def cmd_wait(argv):
    p = argparse.ArgumentParser(prog="notify.py wait", description="Wait for the person's answer to a question.")
    p.add_argument("id")
    p.add_argument("--minutes", type=float, default=30, help="How long to wait (0: look once)")
    p.add_argument("--interval", type=float, default=60, help="Seconds between looks")
    a = p.parse_args(argv)
    qid, store = norm_id(a.id), Store()
    end = time.time() + a.minutes * 60
    while True:
        try:
            text = store.get(f"{ADIR}/{qid}.md")
        except RuntimeError as e:
            text = None
            print("Could not read the Heim repo:", e, file=sys.stderr)
        if text is not None:
            meta, body = front(text)
            print(f"Answer to #{qid} ({meta.get('answered', '')}):", file=sys.stderr)
            return print(re.split(r"\n## (?:The question|Frågan)\n", body)[0].strip())   # Frågan: answers saved before 2026-12-15
        if time.time() + a.interval > end:
            print(f"No answer to #{qid} within {a.minutes:g} minutes. Leave the question in your handover.", file=sys.stderr)
            sys.exit(2)
        time.sleep(a.interval)


def cmd_answer(argv):
    p = argparse.ArgumentParser(prog="notify.py answer", description="Route the person's answer back to the agent that asked.")
    p.add_argument("id")
    p.add_argument("--text", required=True, help="The person's answer, as they wrote it")
    p.add_argument("--to", help="The agent that asked, when there is no question file")
    p.add_argument("--from", dest="sender", default="Lighthouse", help="Who routes it (the person's own agent)")
    a = p.parse_args(argv)
    qid, store = norm_id(a.id), Store()
    qmeta, qbody = front(store.get(f"{QDIR}/{qid}.md"))
    to = qmeta.get("from") or a.to
    if not to:
        sys.exit(f"No question #{qid} in the Heim repo. Give the agent with --to.")
    doc = (f"---\nid: {qid}\nto: {to}\nanswered: {now()}\nrouted_by: {a.sender}\n---\n\n{a.text.strip()}\n"
           + (f"\n## The question\n\n{qbody}\n" if qbody else ""))
    store.put(f"{ADIR}/{qid}.md", doc, f"lighthouse: answer to #{qid} for {to}")
    print(f"Answer to #{qid} saved for {to}.")


def cmd_questions(argv):
    p = argparse.ArgumentParser(prog="notify.py questions", description="Questions not yet answered.")
    p.add_argument("--minutes", type=float, help="Only questions asked within this many minutes")
    a = p.parse_args(argv)
    store = Store()
    store.fetch()
    answered = set(store.ls(ADIR))
    rows = []
    for qid in (q for q in store.ls(QDIR) if q not in answered):
        meta, body = front(store.get(f"{QDIR}/{qid}.md", fetch=False))
        try:
            age = (datetime.now().astimezone() - datetime.fromisoformat(meta.get("asked", ""))).total_seconds() / 60
        except ValueError:
            age = float("inf")
        if a.minutes is None or age <= a.minutes:
            rows.append((age, f"#{qid}  {meta.get('asked', '')}  [{meta.get('from', '?')}] {body.splitlines()[0] if body else ''}"))
    if not rows:
        return print("No open questions.")
    for _, line in sorted(rows):
        print(line)


def openclaw_cmd():
    oc = shutil.which("openclaw")
    if not oc:
        return None
    d = os.path.dirname(oc)   # node with openclaw.mjs directly: through the .cmd launcher a newline ends the argument
    node = os.path.join(d, "node.exe") if os.path.exists(os.path.join(d, "node.exe")) else "node"
    mjs = os.path.join(d, "node_modules", "openclaw", "openclaw.mjs")
    return [node, mjs] if os.path.exists(mjs) else [oc]


def via_openclaw(cmd, chat, text, file, silent, dry):
    args = cmd + ["message", "send", "--channel", "telegram", "--target", chat, "--message", text, "--json"]
    if file:
        args += ["--media", file, "--force-document"]
    if silent:
        args.append("--silent")
    if dry:
        args.append("--dry-run")
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", timeout=120)
    if r.returncode == 0 and ('"ok": true' in r.stdout or dry):
        return True, "OpenClaw (Lighthouse)"
    return False, (r.stderr or r.stdout)[-300:]


def via_bot_api(token, chat, text, file, silent, dry):
    if dry:
        return True, "Bot API (dry run)"
    base = f"https://api.telegram.org/bot{token}/"
    if file:
        boundary = "----heim" + os.urandom(8).hex()
        name = Path(file).name
        parts = []
        for k, v in (("chat_id", chat), ("caption", text[:1024]), ("disable_notification", "true" if silent else "false")):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{name}"\r\n'
                     f'Content-Type: application/octet-stream\r\n\r\n'.encode() + Path(file).read_bytes() + b"\r\n")
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(base + "sendDocument", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        body = urllib.parse.urlencode({"chat_id": chat, "text": text, "disable_notification": silent}).encode()
        req = urllib.request.Request(base + "sendMessage", body)
    try:
        r = json.load(urllib.request.urlopen(req, timeout=60))
        return (True, "Bot API") if r.get("ok") else (False, r.get("description", "not ok"))
    except Exception as e:   # never echo the URL: it holds the token
        return False, type(e).__name__ + ": " + str(getattr(e, "reason", "") or getattr(e, "code", ""))


def main():
    sub = {"wait": cmd_wait, "answer": cmd_answer, "questions": cmd_questions}
    if len(sys.argv) > 1 and sys.argv[1] in sub:
        return sub[sys.argv[1]](sys.argv[2:])

    p = argparse.ArgumentParser(description="Send the person a Telegram message through the Lighthouse.")
    p.add_argument("--from", dest="sender", required=True, help="The agent writing: Mimir, Saga, Freya, Idun …")
    p.add_argument("--text", required=True)
    p.add_argument("--link", help="A link to put on its own line, e.g. the finished video on Google Drive")
    p.add_argument("--file", help="A file to attach (sent as a document, uncompressed)")
    p.add_argument("--silent", action="store_true", help="Deliver without a notification sound")
    p.add_argument("--ask", action="store_true", help="A question: give it an id so the answer can come back")
    p.add_argument("--where", help="With --ask: where the work waits if no answer comes (the handover)")
    p.add_argument("--within", type=float, default=30, help="With --ask: the minutes you will wait, named in the message")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    chat = os.environ.get("TELEGRAM_CHAT") or me("telegram_chat")
    if not chat:
        sys.exit("No Telegram chat: add `telegram_chat: <id>` to ~/.heimai/me.md on this computer.")
    qid = None
    if a.ask:
        store = Store()
        store.fetch()
        taken = set(store.ls(QDIR))
        qid = next(i for i in (os.urandom(2).hex() for _ in range(100)) if i not in taken)
        if not a.dry_run:   # the question is in the repo before the person can answer it
            doc = (f"---\nid: {qid}\nfrom: {a.sender}\nasked: {now()}\ncomputer: {socket.gethostname()}\n"
                   + (f"waits_in: {a.where}\n" if a.where else "") + f"---\n\n{a.text.strip()}\n")
            try:
                store.put(f"{QDIR}/{qid}.md", doc, f"lighthouse: question #{qid} from {a.sender}")
            except RuntimeError as e:   # the reply still carries the id; the own agent can route it with --to
                print("The question was not saved in the Heim repo:", e)
    # A header line says who writes and from where, the message comes on the next line (Mårten, 2026-11-18)
    where = me("computer") or socket.gethostname()
    head = f"A message from {a.sender} on {where}"
    head += f", reply to this message within {a.within:g} min (#{qid}):" if qid else ":"
    text = f"{head}\n{a.text}" + (f"\n{a.link}" if a.link else "")
    done = (lambda how: print(f"Dry run through {how}: nothing sent." if a.dry_run else
                              f"Sent through {how}." + (f" Question #{qid}: wait with `notify.py wait {qid}`." if qid else "")))

    # HEIM_NOTIFY_VIA=bot skips OpenClaw, to test the way other computers send
    cmd = None if os.environ.get("HEIM_NOTIFY_VIA") == "bot" else openclaw_cmd()
    if cmd:
        ok, how = via_openclaw(cmd, chat, text, a.file, a.silent, a.dry_run)
        if ok:
            return done(how)
        print("OpenClaw did not send:", how)
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        item = me("telegram_bot_item") or "<telegram_bot_item>"
        sys.exit(f"Not sent. Off the Lighthouse, run through bw.ps1 run -Name '{item}' -Env TELEGRAM_BOT_TOKEN.")
    ok, how = via_bot_api(token, chat, text, a.file, a.silent, a.dry_run)
    if not ok:
        sys.exit(f"Not sent: {how}")
    done(how)


if __name__ == "__main__":
    main()
