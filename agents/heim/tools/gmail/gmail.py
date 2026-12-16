"""Gmail and Google Calendar straight from the computer, with no server in between.

A module and a command line. The rounds import it (`call()` answers like the old Supabase tool-gmail,
so a script only swaps its transport); a person or an agent runs it from a terminal.

    python gmail.py status                          where the login comes from, and the account
    python gmail.py search "<query>" [--max 20]     messages: id, thread_id, date, from, to, subject, snippet
    python gmail.py count "<query>"                 how many messages match, paged through (a true count)
    python gmail.py read <message id>               one message with its body and attachment list
    python gmail.py attachment <id> <attachment id> --out <file>
    python gmail.py modify <id> [--add LABEL …] [--remove LABEL …]
    python gmail.py calendar [--days 7]             the primary calendar's events from now
    python gmail.py store                           save the login from the environment (see below)
    python gmail.py auth                            a new refresh token through a local sign-in (loopback)

The login is the OAuth client and a refresh token. It is read, in order, from:
1. the environment, GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET and GMAIL_REFRESH_TOKEN, as `bw.ps1 run` gives it;
2. the device's own store, `heim/gmail`, which `store` writes: Windows Credential Manager (a generic credential,
   encrypted with the Windows user's key, DPAPI), or on a Mac the login Keychain through the keys tool
   (`../keys/keys.py`). A round that runs with nobody at the computer reads it there.
Nothing is written to a file and no secret is printed. Python 3.8+, the standard library only.
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

TARGET = "heim/gmail"
TOKEN_URL = "https://oauth2.googleapis.com/token"
GMAIL = "https://gmail.googleapis.com/gmail/v1/users/me/"
CAL = "https://www.googleapis.com/calendar/v3/calendars/primary/"
SCOPES = "https://www.googleapis.com/auth/gmail.modify https://www.googleapis.com/auth/calendar"
ENV = ("GMAIL_CLIENT_ID", "GMAIL_CLIENT_SECRET", "GMAIL_REFRESH_TOKEN")
STORE = "the Keychain" if sys.platform == "darwin" else "Credential Manager"


# ── Windows Credential Manager ──
def _cred_api():
    import ctypes
    from ctypes import wintypes

    class CREDENTIAL(ctypes.Structure):
        _fields_ = [
            ("Flags", wintypes.DWORD), ("Type", wintypes.DWORD), ("TargetName", wintypes.LPWSTR),
            ("Comment", wintypes.LPWSTR), ("LastWritten", wintypes.FILETIME),
            ("CredentialBlobSize", wintypes.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
            ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD), ("Attributes", ctypes.c_void_p),
            ("TargetAlias", wintypes.LPWSTR), ("UserName", wintypes.LPWSTR),
        ]

    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    adv.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(ctypes.POINTER(CREDENTIAL))]
    adv.CredWriteW.argtypes = [ctypes.POINTER(CREDENTIAL), wintypes.DWORD]
    adv.CredFree.argtypes = [ctypes.c_void_p]
    return ctypes, CREDENTIAL, adv


def _keys():
    # The Mac's login Keychain through the keys tool beside this one (same value: the login as JSON).
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "keys"))
    import keys
    return keys


def cred_read():
    if sys.platform == "darwin":
        v = _keys().read(TARGET)
        return json.loads(v) if v else None
    if os.name != "nt":
        return None
    ctypes, CREDENTIAL, adv = _cred_api()
    p = ctypes.POINTER(CREDENTIAL)()
    if not adv.CredReadW(TARGET, 1, 0, ctypes.byref(p)):  # 1 = CRED_TYPE_GENERIC
        return None
    try:
        c = p.contents
        return json.loads(bytes(c.CredentialBlob[: c.CredentialBlobSize]).decode("utf-8"))
    finally:
        adv.CredFree(p)


def cred_write(login):
    if sys.platform == "darwin":
        return _keys().write(TARGET, json.dumps(login), "Heim gmail tool: OAuth client and refresh token (source: Bitwarden)")
    if os.name != "nt":
        sys.exit("store needs Windows Credential Manager or a Mac's Keychain; elsewhere, run through bw.ps1 run.")
    ctypes, CREDENTIAL, adv = _cred_api()
    blob = json.dumps(login).encode("utf-8")
    buf = (ctypes.c_ubyte * len(blob)).from_buffer_copy(blob)
    c = CREDENTIAL()
    c.Type, c.TargetName, c.Persist = 1, TARGET, 2  # generic, CRED_PERSIST_LOCAL_MACHINE: this computer only
    c.Comment = "Heim gmail tool: OAuth client and refresh token (source: Bitwarden)"
    c.UserName = login.get("account") or "gmail"
    c.CredentialBlobSize, c.CredentialBlob = len(blob), ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))
    if not adv.CredWriteW(ctypes.byref(c), 0):
        sys.exit(f"Credential Manager refused the write (error {ctypes.get_last_error()}).")


# ── Login ──
def login():
    if all(os.environ.get(k) for k in ENV):
        return {"client_id": os.environ[ENV[0]], "client_secret": os.environ[ENV[1]],
                "refresh_token": os.environ[ENV[2]], "source": "environment"}
    stored = cred_read()
    if stored:
        stored["source"] = ("Keychain " if sys.platform == "darwin" else "Credential Manager ") + TARGET
        return stored
    sys.exit("No Gmail login: run through bw.ps1 run (GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, GMAIL_REFRESH_TOKEN), "
             "or save it once with `gmail.py store`. See tool.md.")


_token = {"value": None, "until": 0}


def access_token():
    if _token["value"] and time.time() < _token["until"] - 60:
        return _token["value"]
    lg = login()
    body = urllib.parse.urlencode({"client_id": lg["client_id"], "client_secret": lg["client_secret"],
                                   "refresh_token": lg["refresh_token"], "grant_type": "refresh_token"}).encode()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(TOKEN_URL, body), timeout=30))
    except urllib.error.HTTPError as e:
        err = json.loads(e.read() or b"{}")
        if err.get("error") == "invalid_grant":
            sys.exit("Google refused the refresh token (invalid_grant): it is revoked or expired. Run `gmail.py auth`.")
        sys.exit(f"Google's token endpoint answered {e.code}: {err.get('error', '')} {err.get('error_description', '')}")
    _token["value"], _token["until"] = r["access_token"], time.time() + int(r.get("expires_in", 3600))
    return _token["value"]


def api(url, method="GET", data=None, tries=4):
    for attempt in range(tries):
        req = urllib.request.Request(url, method=method, headers={"Authorization": "Bearer " + access_token()})
        if data is not None:
            req.data = json.dumps(data).encode()
            req.add_header("Content-Type", "application/json")
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(2 ** attempt)  # Gmail's rate limits answer 429; back off and try again
                continue
            detail = (e.read() or b"")[:300].decode("utf-8", "replace")
            raise RuntimeError(f"{method} {url.split('?')[0]} answered {e.code}: {detail}") from None


# ── Gmail ──
def _headers(payload):
    return {h["name"].lower(): h["value"] for h in payload.get("headers", [])}


def _summary(m):
    h = _headers(m.get("payload", {}))
    return {"id": m["id"], "thread_id": m.get("threadId"), "date": h.get("date", ""), "from": h.get("from", ""),
            "to": h.get("to", ""), "cc": h.get("cc", ""), "subject": h.get("subject", ""),
            "snippet": m.get("snippet", ""), "labels": m.get("labelIds", []),
            "list_unsubscribe": h.get("list-unsubscribe", ""), "list_unsubscribe_post": h.get("list-unsubscribe-post", ""),
            "internal_date": int(m.get("internalDate", 0)) // 1000}


def ids(query, max_results=100000):
    """The ids of the messages matching a query, paged through. len() of it is a true count:
    Gmail's resultSizeEstimate sticks around 201 (2026-10-13)."""
    out, page = [], None
    while len(out) < max_results:
        q = {"q": query, "maxResults": min(500, max_results - len(out))}
        if page:
            q["pageToken"] = page
        r = api(GMAIL + "messages?" + urllib.parse.urlencode(q))
        out += [m["id"] for m in r.get("messages", [])]
        page = r.get("nextPageToken")
        if not page:
            break
    return out


def count(query):
    return len(ids(query))


def search(query, max_results=20):
    """Messages matching a Gmail query, newest first, as summaries (no body)."""
    found = ids(query, max_results)
    fields = "&".join("metadataHeaders=" + h for h in ("From", "To", "Cc", "Subject", "Date", "List-Unsubscribe", "List-Unsubscribe-Post"))
    return [_summary(api(f"{GMAIL}messages/{i}?format=metadata&{fields}")) for i in found]


def _decode(data):
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", "replace")


def _walk(part, out):
    mime = part.get("mimeType", "")
    body = part.get("body", {})
    if part.get("filename"):
        out["attachments"].append({"id": body.get("attachmentId", ""), "filename": part["filename"],
                                   "mime_type": mime, "size": body.get("size", 0)})
    elif mime == "text/html" and body.get("data"):
        out["html"].append(_decode(body["data"]))
    elif mime == "text/plain" and body.get("data"):
        out["text"].append(_decode(body["data"]))
    for p in part.get("parts", []) or []:
        _walk(p, out)


def read(message_id):
    """One message: the summary fields plus body (HTML when there is any, else plain text) and attachments."""
    m = api(f"{GMAIL}messages/{message_id}?format=full")
    out = {"html": [], "text": [], "attachments": []}
    _walk(m.get("payload", {}), out)
    msg = _summary(m)
    msg["body"] = "\n".join(out["html"]) or "\n".join(out["text"])
    msg["body_text"] = "\n".join(out["text"])
    msg["attachments"] = out["attachments"]
    return msg


def attachment(message_id, attachment_id):
    """An attachment's bytes."""
    r = api(f"{GMAIL}messages/{message_id}/attachments/{attachment_id}")
    data = r.get("data", "")
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))


def modify(message_id, add=(), remove=()):
    return api(f"{GMAIL}messages/{message_id}/modify", "POST", {"addLabelIds": list(add), "removeLabelIds": list(remove)})


def profile():
    return api(GMAIL + "profile")


# ── Calendar ──
def events(days=7, start=None):
    t0 = start or time.time()
    iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
    q = {"timeMin": iso(t0), "timeMax": iso(t0 + days * 86400), "singleEvents": "true", "orderBy": "startTime", "maxResults": 250}
    r = api(CAL + "events?" + urllib.parse.urlencode(q))
    return [{"id": e["id"], "summary": e.get("summary", ""), "start": e.get("start", {}), "end": e.get("end", {}),
             "location": e.get("location", ""), "attendees": [a.get("email") for a in e.get("attendees", [])],
             "link": e.get("htmlLink", "")} for e in r.get("items", [])]


# ── The old tool-gmail's answers, so a round swaps only its transport ──
def call(action, **kw):
    if action == "search":
        return {"messages": search(kw["query"], int(kw.get("max_results", 20)))}
    if action == "read":
        return {"message": read(kw["message_id"])}
    if action == "download-attachment":
        raw = attachment(kw["message_id"], kw["attachment_id"])
        return {"data_base64": base64.urlsafe_b64encode(raw).decode()}
    if action == "modify":
        return modify(kw["message_id"], kw.get("add_labels", ()), kw.get("remove_labels", ()))
    if action in ("cache-stats", "sync"):
        return {"note": "no cache: the tool reads Gmail directly"}
    raise ValueError(f"gmail.call: unknown action {action}")


# ── Renewal: a local sign-in ──
def auth():
    """Opens Google's consent page and catches the answer on 127.0.0.1. Needs the OAuth client to allow a
    loopback redirect (a Desktop client does by default; a Web client needs http://127.0.0.1 listed)."""
    import http.server
    import secrets
    import webbrowser

    lg = login()
    state = secrets.token_urlsafe(16)
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.end_headers()
            self.wfile.write("Klart. Du kan stänga fliken. / Done, you can close the tab.".encode("utf-8"))

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": lg["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": SCOPES,
        "access_type": "offline", "prompt": "consent", "state": state})
    print("Sign in in the browser that opens. Waiting …", flush=True)
    webbrowser.open(url)
    while "code" not in got and "error" not in got:
        srv.handle_request()
    if got.get("state") != state or "error" in got:
        sys.exit(f"The sign-in did not complete: {got.get('error', 'state mismatch')}")
    body = urllib.parse.urlencode({"code": got["code"], "client_id": lg["client_id"], "client_secret": lg["client_secret"],
                                   "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request(TOKEN_URL, body), timeout=30))
    if "refresh_token" not in r:
        sys.exit("Google gave no refresh token. Remove the app's access at myaccount.google.com/permissions and try again.")
    cred_write({"client_id": lg["client_id"], "client_secret": lg["client_secret"], "refresh_token": r["refresh_token"]})
    print(f"A new refresh token is saved in {STORE} as {TARGET}. Put it in Bitwarden too: "
          "`gmail.py auth` does not reach the vault (see tool.md, Renewal).")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--max", type=int, default=20)
    s = sub.add_parser("count"); s.add_argument("query")
    s = sub.add_parser("read"); s.add_argument("id")
    s = sub.add_parser("attachment"); s.add_argument("id"); s.add_argument("attachment_id"); s.add_argument("--out", required=True)
    s = sub.add_parser("modify"); s.add_argument("id"); s.add_argument("--add", nargs="*", default=[]); s.add_argument("--remove", nargs="*", default=[])
    s = sub.add_parser("calendar"); s.add_argument("--days", type=int, default=7)
    sub.add_parser("store")
    sub.add_parser("auth")
    a = p.parse_args()
    out = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1))
    if a.cmd == "status":
        lg = login()
        out({"login": lg["source"], "account": profile().get("emailAddress"), "stored": cred_read() is not None})
    elif a.cmd == "search":
        out(search(a.query, a.max))
    elif a.cmd == "count":
        print(count(a.query))
    elif a.cmd == "read":
        out(read(a.id))
    elif a.cmd == "attachment":
        open(a.out, "wb").write(attachment(a.id, a.attachment_id))
        print(a.out)
    elif a.cmd == "modify":
        out(modify(a.id, a.add, a.remove))
    elif a.cmd == "calendar":
        out(events(a.days))
    elif a.cmd == "store":
        if not all(os.environ.get(k) for k in ENV):
            sys.exit("store reads the login from the environment: run it through bw.ps1 run (see tool.md).")
        lg = {"client_id": os.environ[ENV[0]], "client_secret": os.environ[ENV[1]], "refresh_token": os.environ[ENV[2]]}
        _token["value"] = None
        account = profile().get("emailAddress")  # proves the login works before it is saved
        lg["account"] = account
        cred_write(lg)
        print(f"Saved in {STORE} as {TARGET}, for {account}.")
    elif a.cmd == "auth":
        auth()


if __name__ == "__main__":
    main()
