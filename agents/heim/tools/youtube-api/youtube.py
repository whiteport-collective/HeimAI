"""YouTube Data API v3, read-only, with an API key: a video's numbers and its comments.

  python youtube.py video <video id or address>
  python youtube.py comments <video id or address> [--since <iso time>] [--max-pages N]

The key comes from the environment (YOUTUBE_API_KEY), set for this run only by the Bitwarden tool's `run`, or by the
keys tool's `run` from the device key `heim/youtube-data-api`, which this script starts by itself when the key is on the
device. Never pass it as an argument; it is never printed. `--fixtures <folder>` (or YOUTUBE_API_FIXTURES) reads
recorded API responses instead of the network, for the tests and a dry run. See tool.md beside this file.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True

API = "https://www.googleapis.com/youtube/v3/"
KEY_ENV = "YOUTUBE_API_KEY"
FIXTURES_ENV = "YOUTUBE_API_FIXTURES"
DEVICE_KEY = "heim/youtube-data-api"
BITWARDEN_ITEM = "YouTube Data API key (Heim)"
KEYS_PY = Path(__file__).resolve().parent.parent / "keys" / "keys.py"


class YouTubeError(Exception):
    pass


# ---------- the video id ----------

def video_id(value: str) -> str:
    """The 11-character id from an id or any YouTube address (watch?v=, youtu.be/, shorts/, live/, embed/)."""
    value = (value or "").strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
        return value
    u = urllib.parse.urlparse(value)
    if u.netloc.endswith("youtu.be"):
        cand = u.path.strip("/").split("/")[0]
    else:
        cand = urllib.parse.parse_qs(u.query).get("v", [""])[0]
        if not cand:
            m = re.search(r"/(?:shorts|live|embed)/([A-Za-z0-9_-]{11})", u.path)
            cand = m.group(1) if m else ""
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", cand or ""):
        raise YouTubeError(f"not a YouTube video id or address: {value!r}")
    return cand


def comment_link(vid: str, comment_id: str) -> str:
    """The address that opens one comment under its video on YouTube."""
    return f"https://www.youtube.com/watch?v={vid}&lc={comment_id}"


# ---------- calls ----------

class Client:
    """Calls the API, or reads recorded responses from a fixtures folder. Counts the quota units spent."""

    def __init__(self, fixtures: str | Path | None = None, key: str | None = None):
        self.fixtures = Path(fixtures) if fixtures else None
        self.key = key
        self.units = 0
        if not self.fixtures and not self.key:
            raise YouTubeError(f"{KEY_ENV} is not set: start this through the Bitwarden tool's `run` with the item "
                               f"'{BITWARDEN_ITEM}', or store it on the device as {DEVICE_KEY} (tool.md, The key)")

    def get(self, endpoint: str, params: dict) -> dict:
        self.units += 1  # every list call this tool makes costs 1 unit (tool.md, Quota)
        if self.fixtures:
            return self._fixture(endpoint, params)
        query = urllib.parse.urlencode({**params, "key": self.key})
        req = urllib.request.Request(API + endpoint + "?" + query, headers={"User-Agent": "heim-youtube-api/1"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise YouTubeError(api_error(e.code, e.read())) from None
        except urllib.error.URLError as e:
            raise YouTubeError(f"no answer from the YouTube API: {e.reason}") from None

    def _fixture(self, endpoint: str, params: dict) -> dict:
        ident = params.get("id") or params.get("videoId") or params.get("parentId") or ""
        name = f"{endpoint}.{ident}" + (f".{params['pageToken']}" if params.get("pageToken") else "") + ".json"
        path = self.fixtures / name
        if not path.is_file():
            raise YouTubeError(f"no recorded response {name} in {self.fixtures}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if "error" in data:
            raise YouTubeError(api_error(data["error"].get("code", 400), json.dumps(data).encode()))
        return data


def api_error(code: int, body: bytes) -> str:
    """One line from the API's error body; the key is never in it (the URL is not printed)."""
    try:
        err = json.loads(body.decode("utf-8", "replace")).get("error", {})
        reason = ((err.get("errors") or [{}])[0].get("reason")) or err.get("status") or ""
        message = err.get("message") or ""
    except (ValueError, AttributeError):
        reason, message = "", body[:200].decode("utf-8", "replace")
    message = re.sub(r"key=[^&\s]+", "key=REDACTED", message)
    return f"YouTube API {code} {reason}: {message}".strip()


# ---------- what the commands read ----------

def num(value) -> int | str:
    """A count as a number; a count the owner hides (likes) is empty."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return ""


def get_video(client: Client, value: str) -> dict:
    vid = video_id(value)
    data = client.get("videos", {"part": "snippet,statistics", "id": vid})
    items = data.get("items") or []
    if not items:
        raise YouTubeError(f"no public video {vid}: deleted, private, or the id is wrong")
    sn, st = items[0].get("snippet", {}), items[0].get("statistics", {})
    return {
        "id": vid,
        "address": f"https://www.youtube.com/watch?v={vid}",
        "title": sn.get("title", ""),
        "published": sn.get("publishedAt", ""),
        "channel_id": sn.get("channelId", ""),
        "channel": sn.get("channelTitle", ""),
        "views": num(st.get("viewCount")),
        "likes": num(st.get("likeCount")),
        "comments": num(st.get("commentCount")),
    }


def author(sn: dict) -> dict:
    url = sn.get("authorChannelUrl") or ""
    m = re.search(r"/(@[^/?#]+)", url)
    cid = (sn.get("authorChannelId") or {}).get("value", "")
    out = {"name": sn.get("authorDisplayName", ""), "channel_id": cid}
    if m:
        out["handle"] = urllib.parse.unquote(m.group(1))
    if cid:
        out["address"] = f"https://www.youtube.com/channel/{cid}"
    return out


def one_comment(vid: str, c: dict) -> dict:
    sn = c.get("snippet", {})
    return {
        "id": c.get("id", ""),
        "author": author(sn),
        "text": sn.get("textOriginal") or sn.get("textDisplay") or "",
        "published": sn.get("publishedAt", ""),
        "updated": sn.get("updatedAt", ""),
        "likes": num(sn.get("likeCount")),
        "link": comment_link(vid, c.get("id", "")),
    }


def later(stamp: str, since: str | None) -> bool:
    """Is an API time (2026-12-08T20:00:00Z) at or after `since` (any ISO time; compared as UTC text, to the minute)."""
    if not since:
        return True
    norm = lambda s: re.sub(r"[^0-9]", "", s)[:12]  # yyyymmddhhmm
    return norm(stamp) >= norm(since)


def get_comments(client: Client, value: str, since: str | None = None, max_pages: int = 50) -> dict:
    """Top-level comments with their replies. With `since`: the threads with a comment or a reply at or after it, each
    with its top-level comment (marked `new` or not) and only the replies since. Every page is read: YouTube orders
    threads by the top-level comment's time, so a new reply to an old thread can be on any page."""
    vid = video_id(value)
    threads, token, pages, disabled = [], None, 0, False
    while pages < max_pages:
        params = {"part": "snippet,replies", "videoId": vid, "maxResults": 100, "order": "time", "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        try:
            data = client.get("commentThreads", params)
        except YouTubeError as e:
            if "commentsDisabled" in str(e):
                disabled = True
                break
            raise
        pages += 1
        for t in data.get("items") or []:
            top = one_comment(vid, t.get("snippet", {}).get("topLevelComment", {}))
            total = int(t.get("snippet", {}).get("totalReplyCount") or 0)
            replies = [one_comment(vid, r) for r in (t.get("replies") or {}).get("comments") or []]
            if total > len(replies):  # the thread carries only some replies; the rest come from comments.list
                replies = all_replies(client, vid, t.get("id", ""))
            for r in replies:
                r["parent"] = top["id"]
            replies.sort(key=lambda r: r["published"])
            new_replies = [r for r in replies if later(r["published"], since)]
            top_new = later(top["published"], since)
            if top_new or new_replies:
                threads.append({**top, "new": top_new, "replies": new_replies, "reply_count": total})
        token = data.get("nextPageToken")
        if not token:
            break
    out = {"video": vid, "since": since or "", "comments": threads, "pages": pages, "more": bool(token)}
    if disabled:
        out["disabled"] = True
    return out


def all_replies(client: Client, vid: str, parent: str) -> list[dict]:
    out, token = [], None
    while True:
        params = {"part": "snippet", "parentId": parent, "maxResults": 100, "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        data = client.get("comments", params)
        out += [one_comment(vid, c) for c in data.get("items") or []]
        token = data.get("nextPageToken")
        if not token:
            return out


# ---------- the key ----------

def client_from(fixtures: str | None) -> Client:
    fixtures = fixtures or os.environ.get(FIXTURES_ENV)
    return Client(fixtures=fixtures) if fixtures else Client(key=os.environ.get(KEY_ENV))


def rerun_with_device_key(argv: list[str]) -> int | None:
    """When the key is not in the environment but is on this device (the keys tool), run this command again through
    `keys.py run`, which gives it the key for that run only. None when that is not possible."""
    if os.environ.get(KEY_ENV) or os.environ.get("HEIM_YOUTUBE_RERUN") or not KEYS_PY.is_file():
        return None
    try:
        has = subprocess.run([sys.executable, str(KEYS_PY), "has", DEVICE_KEY], capture_output=True).returncode
    except OSError:
        return None
    if has != 0:
        return None
    env = {**os.environ, "HEIM_YOUTUBE_RERUN": "1"}
    return subprocess.run([sys.executable, str(KEYS_PY), "run", DEVICE_KEY, "--env", KEY_ENV, "--",
                           sys.executable, str(Path(__file__).resolve()), *argv], env=env).returncode


def utf8_stdout() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description="YouTube Data API v3, read-only (see tool.md).")
    ap.add_argument("--fixtures", help="read recorded API responses from this folder instead of the network")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("video", help="a video's title, published time, views, likes and comment count")
    s.add_argument("video")
    s = sub.add_parser("comments", help="the top-level comments and their replies")
    s.add_argument("video")
    s.add_argument("--since", help="only threads with a comment or reply at or after this ISO time")
    s.add_argument("--max-pages", type=int, default=50, help="at most this many pages of 100 threads (default 50)")
    a = ap.parse_args(argv)
    if not (a.fixtures or os.environ.get(FIXTURES_ENV)):
        code = rerun_with_device_key(argv)
        if code is not None:
            return code
    try:
        client = client_from(a.fixtures)
        out = get_video(client, a.video) if a.cmd == "video" else get_comments(client, a.video, a.since, a.max_pages)
    except YouTubeError as e:
        print(f"youtube-api: {e}", file=sys.stderr)
        return 2 if KEY_ENV in str(e) else 1
    out["units"] = client.units
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
