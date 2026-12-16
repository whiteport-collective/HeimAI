"""Microsoft 365 via Microsoft Graph: Outlook mail, calendar and Teams chats.

Signs in with the OAuth 2.0 device code flow and keeps only the refresh token,
in a Bitwarden secure note. Access tokens live in memory for one run.
Needs BW_SESSION in the environment (from `bw unlock`), passed per command.

    python ms365.py login                     # once, and again if the refresh token dies
    python ms365.py me
    python ms365.py mail [--query TEXT] [--top N] [--folder inbox]
    python ms365.py read MESSAGE_ID
    python ms365.py draft --to a@b.se [--cc c@d.se] --subject S --body TEXT
    python ms365.py calendar [--days N]
    python ms365.py chats [--top N]
    python ms365.py chat CHAT_ID [--top N]

Never sends mail: drafts only (Mail.ReadWrite, no Mail.Send).
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time

import requests

# Microsoft Graph Command Line Tools, Microsoft's own public client.
CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"
TENANT = "organizations"
SCOPES = "offline_access User.Read Mail.ReadWrite Calendars.Read Chat.Read"
LOGIN = f"https://login.microsoftonline.com/{TENANT}/oauth2/v2.0"
GRAPH = "https://graph.microsoft.com/v1.0"


def _me_value(key):
    """A `key: value` line from ~/.heimai/me.md, or None."""
    try:
        with open(os.path.join(os.path.expanduser("~"), ".heimai", "me.md"), encoding="utf-8") as f:
            for line in f:
                if line.startswith(key + ":"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


# The Bitwarden secure note holding the refresh token; its name is `ms365_token_item:` in ~/.heimai/me.md.
BW_ITEM = _me_value("ms365_token_item")
if not BW_ITEM and "--help" not in sys.argv and "-h" not in sys.argv:
    sys.exit("ms365_token_item: (the Bitwarden secure note for the refresh token) is not set in ~/.heimai/me.md.")


# --- Bitwarden ----------------------------------------------------------------

def bw(*args, stdin=None):
    exe = shutil.which("bw.cmd") or shutil.which("bw")
    if not exe:
        sys.exit("Bitwarden CLI (bw) saknas.")
    if not os.environ.get("BW_SESSION"):
        sys.exit("Kör `bw unlock` och skicka BW_SESSION i miljön.")
    r = subprocess.run([exe, *args], input=stdin, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    return r.stdout


def bw_item():
    items = json.loads(bw("list", "items", "--search", BW_ITEM))
    return next((i for i in items if i["name"] == BW_ITEM), None)


def save_refresh_token(token):
    item = bw_item()
    if item is None:
        item = json.loads(bw("get", "template", "item"))
        item.update(type=2, name=BW_ITEM, notes=token, secureNote={"type": 0}, login=None)
        bw("create", "item", bw("encode", stdin=json.dumps(item)).strip())
    else:
        item["notes"] = token
        bw("edit", "item", item["id"], bw("encode", stdin=json.dumps(item)).strip())


def load_refresh_token():
    item = bw_item()
    if not item or not item.get("notes"):
        sys.exit(f"Ingen inloggning sparad i Bitwarden ('{BW_ITEM}'). Kör: python ms365.py login")
    return item["notes"].strip()


# --- Sign-in --------------------------------------------------------------------

def login():
    """Authorization code flow with PKCE: the browser signs in, a localhost listener takes the code.

    The default, since many tenants block the device code flow. Some tenants block both.
    """
    import base64
    import hashlib
    import http.server
    import secrets
    import socketserver
    import urllib.parse
    import webbrowser

    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" not in q and "error" not in q:
                self.send_response(404); self.end_headers(); return
            result.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            msg = "Inloggad. Du kan stänga fliken." if "code" in q else f"Fel: {html.escape(q['error'][0])}"
            self.wfile.write(f"<p style='font-family:sans-serif'>{msg}</p>".encode())

        def log_message(self, *args):
            pass

    with socketserver.TCPServer(("127.0.0.1", 0), Handler) as srv:
        redirect = f"http://localhost:{srv.server_address[1]}"
        url = f"{LOGIN}/authorize?" + urllib.parse.urlencode({
            "client_id": CLIENT_ID, "response_type": "code", "redirect_uri": redirect,
            "response_mode": "query", "scope": SCOPES, "state": state,
            "code_challenge": challenge, "code_challenge_method": "S256", "prompt": "select_account",
        })
        print(f"Logga in i webbläsaren som öppnas. Öppnas den inte, gå till:\n{url}", flush=True)
        webbrowser.open(url)
        srv.timeout = 600
        while not result:
            srv.handle_request()

    if "error" in result:
        sys.exit(f"Inloggningen misslyckades: {result['error']}: {result.get('error_description', '')[:300]}")
    if result.get("state") != state:
        sys.exit("Fel state i svaret, avbryter.")
    t = requests.post(f"{LOGIN}/token", data={
        "grant_type": "authorization_code", "client_id": CLIENT_ID, "code": result["code"],
        "redirect_uri": redirect, "code_verifier": verifier, "scope": SCOPES,
    }, timeout=30).json()
    if "error" in t:
        sys.exit(f"Inloggningen misslyckades: {t['error']}: {t.get('error_description', '')[:300]}")
    save_refresh_token(t["refresh_token"])
    print("Inloggad. Refresh-token sparad i Bitwarden.")


def login_device():
    r = requests.post(f"{LOGIN}/devicecode", data={"client_id": CLIENT_ID, "scope": SCOPES}, timeout=30)
    r.raise_for_status()
    dc = r.json()
    print(dc["message"], flush=True)
    interval = int(dc.get("interval", 5))
    deadline = time.time() + int(dc.get("expires_in", 900))
    while time.time() < deadline:
        time.sleep(interval)
        t = requests.post(f"{LOGIN}/token", data={
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            "client_id": CLIENT_ID,
            "device_code": dc["device_code"],
        }, timeout=30).json()
        err = t.get("error")
        if err == "authorization_pending":
            continue
        if err == "slow_down":
            interval += 5
            continue
        if err:
            sys.exit(f"Inloggningen misslyckades: {err}: {t.get('error_description', '')[:300]}")
        save_refresh_token(t["refresh_token"])
        print("Inloggad. Refresh-token sparad i Bitwarden.")
        return
    sys.exit("Koden gick ut innan inloggningen var klar. Kör login igen.")


def access_token():
    t = requests.post(f"{LOGIN}/token", data={
        "grant_type": "refresh_token",
        "client_id": CLIENT_ID,
        "refresh_token": load_refresh_token(),
        "scope": SCOPES,
    }, timeout=30).json()
    if "error" in t:
        sys.exit(f"Refresh-token fungerar inte ({t['error']}). Kör: python ms365.py login")
    # The refresh token rotates on every use; keep the newest one.
    if t.get("refresh_token"):
        save_refresh_token(t["refresh_token"])
    return t["access_token"]


# --- Graph -----------------------------------------------------------------------

class Graph:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {access_token()}"

    def get(self, path, **params):
        r = self.s.get(GRAPH + path, params=params, timeout=60)
        if not r.ok:
            sys.exit(f"Graph {r.status_code}: {r.text[:400]}")
        return r.json()

    def post(self, path, body):
        r = self.s.post(GRAPH + path, json=body, timeout=60)
        if not r.ok:
            sys.exit(f"Graph {r.status_code}: {r.text[:400]}")
        return r.json()


def text_of(body):
    """Graph bodies are often HTML; keep readable text."""
    content = (body or {}).get("content", "")
    if (body or {}).get("contentType") == "html":
        content = re.sub(r"(?is)<(script|style).*?</\1>", "", content)
        content = re.sub(r"(?i)<br\s*/?>|</p>|</div>", "\n", content)
        content = html.unescape(re.sub(r"<[^>]+>", "", content))
    return re.sub(r"\n{3,}", "\n\n", content).strip()


def who(addr):
    e = (addr or {}).get("emailAddress", {})
    return f"{e.get('name', '')} <{e.get('address', '')}>".strip()


def cmd_me(g, a):
    me = g.get("/me", **{"$select": "displayName,mail,userPrincipalName,jobTitle"})
    print(json.dumps(me, ensure_ascii=False, indent=2))


def cmd_mail(g, a):
    params = {"$top": a.top, "$select": "id,subject,from,receivedDateTime,isRead,bodyPreview"}
    if a.query:
        params["$search"] = f'"{a.query}"'
    else:
        params["$orderby"] = "receivedDateTime desc"
    path = f"/me/mailFolders/{a.folder}/messages" if a.folder else "/me/messages"
    for m in g.get(path, **params).get("value", []):
        flag = " " if m.get("isRead") else "*"
        print(f"{flag} {m['receivedDateTime'][:16]}  {who(m.get('from'))}\n  {m.get('subject')}\n  id: {m['id']}")


def cmd_read(g, a):
    m = g.get(f"/me/messages/{a.id}", **{"$select": "subject,from,toRecipients,ccRecipients,receivedDateTime,body"})
    print(f"Ämne: {m.get('subject')}\nFrån: {who(m.get('from'))}")
    print("Till: " + ", ".join(who(x) for x in m.get("toRecipients", [])))
    if m.get("ccRecipients"):
        print("Kopia: " + ", ".join(who(x) for x in m["ccRecipients"]))
    print(f"Datum: {m.get('receivedDateTime')}\n\n{text_of(m.get('body'))}")


def cmd_draft(g, a):
    rcpt = lambda xs: [{"emailAddress": {"address": x}} for x in xs or []]
    m = g.post("/me/messages", {
        "subject": a.subject,
        "body": {"contentType": "text", "content": a.body},
        "toRecipients": rcpt(a.to),
        "ccRecipients": rcpt(a.cc),
    })
    print(f"Utkast skapat i Outlook (Utkast): {m.get('subject')}\nid: {m['id']}\n{m.get('webLink', '')}")


def cmd_calendar(g, a):
    start = dt.datetime.now(dt.timezone.utc)
    end = start + dt.timedelta(days=a.days)
    g.s.headers["Prefer"] = 'outlook.timezone="W. Europe Standard Time"'
    events = g.get("/me/calendarView", startDateTime=start.isoformat(), endDateTime=end.isoformat(),
                   **{"$orderby": "start/dateTime", "$top": 100,
                      "$select": "subject,start,end,location,organizer,isOnlineMeeting"})
    for e in events.get("value", []):
        s, en = e["start"]["dateTime"][:16].replace("T", " "), e["end"]["dateTime"][11:16]
        loc = (e.get("location") or {}).get("displayName") or ("Teams" if e.get("isOnlineMeeting") else "")
        print(f"{s}–{en}  {e.get('subject')}" + (f"  ({loc})" if loc else ""))


def cmd_chats(g, a):
    chats = g.get("/me/chats", **{"$top": a.top, "$expand": "lastMessagePreview", "$orderby": "lastMessagePreview/createdDateTime desc"})
    for c in chats.get("value", []):
        p = c.get("lastMessagePreview") or {}
        sender = ((p.get("from") or {}).get("user") or {}).get("displayName", "")
        print(f"{(p.get('createdDateTime') or '')[:16]}  {c.get('topic') or c.get('chatType')}  {sender}: "
              f"{text_of(p.get('body'))[:80]}\n  id: {c['id']}")


def cmd_chat(g, a):
    msgs = g.get(f"/me/chats/{a.id}/messages", **{"$top": a.top}).get("value", [])
    for m in reversed(msgs):
        if m.get("messageType") != "message":
            continue
        sender = ((m.get("from") or {}).get("user") or {}).get("displayName", "")
        print(f"[{m['createdDateTime'][:16]}] {sender}: {text_of(m.get('body'))}")


def main():
    p = argparse.ArgumentParser(description="Microsoft 365 via Graph (Outlook, kalender, Teams)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login")
    sub.add_parser("login-device")
    sub.add_parser("me")
    m = sub.add_parser("mail"); m.add_argument("--query"); m.add_argument("--top", type=int, default=15); m.add_argument("--folder")
    r = sub.add_parser("read"); r.add_argument("id")
    d = sub.add_parser("draft")
    d.add_argument("--to", nargs="+", required=True); d.add_argument("--cc", nargs="*")
    d.add_argument("--subject", required=True); d.add_argument("--body", required=True)
    c = sub.add_parser("calendar"); c.add_argument("--days", type=int, default=7)
    cs = sub.add_parser("chats"); cs.add_argument("--top", type=int, default=20)
    ch = sub.add_parser("chat"); ch.add_argument("id"); ch.add_argument("--top", type=int, default=30)
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "login":
        return login()
    if a.cmd == "login-device":
        return login_device()
    globals()[f"cmd_{a.cmd}"](Graph(), a)


if __name__ == "__main__":
    main()
