"""Viska's answer in Viska Studio: a reply line in the film's review/events-viska.jsonl, which the page shows in the chat.

    python agents/heim/apps/viska-studio/reply.py --film <film folder> [--quote "what you answer"] "The answer"

The page picks it up within 20 seconds. Commit the film's review/ folder with the rest of the work; the studio never
runs git.
"""
import argparse, datetime as dt, json, sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("--film", type=Path, required=True, help="the film's folder, the one with film.yaml")
    ap.add_argument("--quote", default="")
    ap.add_argument("--version", help="the version the answer is about, if any")
    a = ap.parse_args()
    if not (a.film / "film.yaml").exists():
        sys.exit(f"No film.yaml in {a.film}")
    e = {"time": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "by": "viska", "type": "reply", "text": a.text}
    if a.quote:
        e["quote"] = a.quote
    if a.version:
        e["version"] = a.version
    f = a.film / "review" / "events-viska.jsonl"
    f.parent.mkdir(exist_ok=True)
    with open(f, "a", encoding="utf-8") as h:
        h.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
