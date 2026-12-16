"""Fireflies: list meetings and download a meeting's audio and video.

The API key comes from the environment (FIREFLIES_API_KEY), set for this run only by
the Bitwarden tool's `run`. Never pass it as an argument. See tool.md beside this file.

  python fireflies.py list [--days N]
  python fireflies.py transcript <transcript-id> [--out FILE]
  python fireflies.py download <transcript-id> [--out DIR] [--audio-only | --video-only]

Downloads go to ~/Videos/Heim Recordings/<YYYY-MM-DD_HH-MM>-fireflies-<title>/ by default:
recordings stay on the computer, never in a synced folder (Heim's recording guardrail).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

API = "https://api.fireflies.ai/graphql"
CHUNK = 1024 * 1024


def gql(query, variables=None):
    key = os.environ.get("FIREFLIES_API_KEY")
    if not key:
        sys.exit("FIREFLIES_API_KEY is not set; start this through the Bitwarden tool's `run`.")
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": "heim-fireflies/1",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit("Fireflies error: " + "; ".join(e.get("message", str(e)) for e in data["errors"]))
    return data["data"]


def local_time(ms):
    return dt.datetime.fromtimestamp(ms / 1000).astimezone()


def cmd_list(args):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    q = """query($from: DateTime, $limit: Int) {
      transcripts(fromDate: $from, limit: $limit) {
        id title date duration participants audio_url video_url
      }
    }"""
    rows = gql(q, {"from": since, "limit": 50})["transcripts"] or []
    if not rows:
        print(f"No meetings in the last {args.days} days.")
    for t in rows:
        when = local_time(t["date"]).strftime("%Y-%m-%d %H:%M")
        media = ("audio " if t.get("audio_url") else "") + ("video" if t.get("video_url") else "")
        print(f'{t["id"]}  {when}  {t.get("duration") or 0:5.1f} min  [{media.strip() or "no media"}]  {t["title"]}')
        if t.get("participants"):
            print(f'    {", ".join(t["participants"])}')


def slug(text):
    s = text.lower().translate(str.maketrans("åäö", "aao"))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "meeting"


def download(url, target_stem):
    req = urllib.request.Request(url, headers={"User-Agent": "heim-fireflies/1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        ctype = r.headers.get("Content-Type", "")
        ext = {"audio/mpeg": ".mp3", "audio/mp4": ".m4a", "audio/wav": ".wav", "audio/x-wav": ".wav",
               "video/mp4": ".mp4", "video/webm": ".webm", "audio/webm": ".webm"}.get(ctype.split(";")[0].strip())
        if not ext:
            m = re.search(r"\.(mp3|m4a|wav|mp4|webm|mkv)(\?|$)", url)
            ext = "." + m.group(1) if m else ".bin"
        path = target_stem.with_suffix(ext)
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        tmp = path.with_suffix(ext + ".part")
        with open(tmp, "wb") as f:
            while chunk := r.read(CHUNK):
                f.write(chunk)
                done += len(chunk)
        if total and done != total:
            sys.exit(f"Incomplete download of {path.name}: {done} of {total} bytes")
        tmp.replace(path)
    print(f"  {path}  ({done / CHUNK:.1f} MB)")
    return path


def cmd_download(args):
    q = """query($id: String!) { transcript(id: $id) { id title date duration audio_url video_url } }"""
    t = gql(q, {"id": args.id})["transcript"]
    if not t:
        sys.exit(f"No transcript with id {args.id}")
    start = local_time(t["date"])
    name = f'{start:%Y-%m-%d_%H-%M}-fireflies-{slug(t["title"])}'
    out = Path(args.out) if args.out else Path.home() / "Videos" / "Heim Recordings" / name
    out.mkdir(parents=True, exist_ok=True)
    print(f'{t["title"]}  {start:%Y-%m-%d %H:%M}  {t.get("duration") or 0:.1f} min -> {out}')
    got = 0
    for kind, field in (("audio", "audio_url"), ("video", "video_url")):
        if (kind == "audio" and args.video_only) or (kind == "video" and args.audio_only):
            continue
        url = t.get(field)
        if not url:
            print(f"  no {kind} (plan, or video recording not enabled in Fireflies)")
            continue
        download(url, out / f"{name}-{kind}")
        got += 1
    if not got:
        sys.exit(1)


def cmd_transcript(args):
    q = """query($id: String!) { transcript(id: $id) {
      title date duration speakers { name }
      sentences { speaker_name text start_time }
    } }"""
    t = gql(q, {"id": args.id})["transcript"]
    if not t:
        sys.exit(f"No transcript with id {args.id}")
    start = local_time(t["date"])
    lines = [f'# {t["title"]}, {start:%Y-%m-%d}', "",
             f'{start:%H:%M} · {t.get("duration") or 0:.0f} min · Talare: '
             + ", ".join(s["name"] for s in (t.get("speakers") or []) if s.get("name")), "",
             "Fireflies utskrift (maskinell): namn och facktermer kan vara fel, och talarna kan vara förväxlade. "
             "Tiden är minuter:sekunder från inspelningens start.", "", "---", ""]
    for s in t.get("sentences") or []:
        sec = int(s.get("start_time") or 0)
        lines.append(f'[{sec // 60:02d}:{sec % 60:02d}] {s.get("speaker_name") or "?"}: {s["text"].strip()}')
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f'{args.out}  ({len(t.get("sentences") or [])} sentences)')
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("list")
    pl.add_argument("--days", type=int, default=2)
    pt = sub.add_parser("transcript")
    pt.add_argument("id")
    pt.add_argument("--out")
    pd = sub.add_parser("download")
    pd.add_argument("id")
    pd.add_argument("--out")
    g = pd.add_mutually_exclusive_group()
    g.add_argument("--audio-only", action="store_true")
    g.add_argument("--video-only", action="store_true")
    args = p.parse_args()
    {"list": cmd_list, "download": cmd_download, "transcript": cmd_transcript}[args.cmd](args)


if __name__ == "__main__":
    main()
