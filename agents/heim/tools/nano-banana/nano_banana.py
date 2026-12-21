"""Nano Banana: images from Google's Gemini API, called over HTTP, saved numbered where the work lives.

Usage:
  python nano_banana.py models
  python nano_banana.py jobs <jobs.json> --out <folder> [--max-usd 1.00] [--dry]
  python nano_banana.py one --prompt "<text>" --name <name> --out <folder> [--model ...] [--aspect 1:1] [--size 2K]
                            [--transparent] [--ref <image> ...] [--count 1] [--max-usd 1.00] [--dry]

A job: {"name", "prompt", "model"?, "aspect"?, "size"?, "transparent"?, "refs"?: [paths], "count"?}. Each image is one
call and is saved as <name>-<nn>.png, never over a file there (the next number is taken); a job whose count of files is
already there is skipped, so a run can be repeated after a failure without paying twice. Every image writes a line to
<folder>/nano-banana-log.jsonl: the model, the prompt, the settings, the tokens and the cost as priced here.
The key comes as GEMINI_API_KEY for this run only (Bitwarden), never an argument or a file.
Exit 0 done, 1 an image failed, 2 bad arguments, no key, or over --max-usd.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta"
UA = "heim-nano-banana/0.1"
DEFAULT_MODEL = "gemini-nano-banana-3"
# USD per image, standard paid tier, read 2026-12-18 from ai.google.dev/gemini-api/docs/pricing (batch is half).
PRICES = {
    "gemini-nano-banana-3": {"1K": 0.0336, "2K": 0.0504, "4K": 0.113, "8K": 0.3402},
    "gemini-nano-banana-2.1": {"1K": 0.0336, "2K": 0.0504, "4K": 0.113},
    "gemini-3.1-flash-image": {"0.5K": 0.045, "1K": 0.067, "2K": 0.101, "4K": 0.151},
    "gemini-3.1-flash-lite-image": {"1K": 0.0336},
    "gemini-3-pro-image": {"1K": 0.134, "2K": 0.134, "4K": 0.24},
    "gemini-2.5-flash-image": {"1K": 0.039},
}
ASPECTS = {"1:1", "1:4", "1:8", "2:3", "3:2", "3:4", "4:1", "4:3", "4:5", "5:4", "8:1", "9:16", "16:9", "21:9"}
TRANSPARENT_MODELS = {"gemini-nano-banana-3"}


def key() -> str:
    k = os.environ.get("GEMINI_API_KEY", "")
    if not k:
        print("GEMINI_API_KEY is not set: run through bw.ps1 run -Env GEMINI_API_KEY", file=sys.stderr)
        sys.exit(2)
    return k


def call(path: str, body: dict | None = None, timeout: int = 300) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"{API}/{path}", data=data, method="POST" if data else "GET",
                                 headers={"x-goog-api-key": key(), "Content-Type": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:  # the API's own message, never the key
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}") from None


def price(model: str, size: str) -> float | None:
    return PRICES.get(model, {}).get(size)


def mime_of(p: Path) -> str:
    return {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".png": "image/png"}.get(p.suffix.lower(), "image/png")


def body_for(job: dict) -> dict:
    parts: list[dict] = [{"text": job["prompt"]}]
    for r in job.get("refs") or []:
        p = Path(r)
        parts.append({"inlineData": {"mimeType": mime_of(p), "data": base64.b64encode(p.read_bytes()).decode()}})
    image = {"aspectRatio": job.get("aspect", "1:1"), "imageSize": job.get("size", "2K")}
    if job.get("transparent"):
        image["background"] = "TRANSPARENT"
    return {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": image}}


def image_of(res: dict) -> tuple[bytes, str] | None:
    """The answer's image: the last inline image part that is not a thought."""
    found = None
    for c in res.get("candidates") or []:
        for part in (c.get("content") or {}).get("parts") or []:
            d = part.get("inlineData") or part.get("inline_data")
            if d and not part.get("thought"):
                found = (base64.b64decode(d["data"]), d.get("mimeType") or d.get("mime_type") or "image/png")
    return found


def problems(job: dict) -> list[str]:
    out = []
    if not job.get("name") or not job.get("prompt"):
        out.append("name and prompt are required")
    model = job.get("model", DEFAULT_MODEL)
    if model not in PRICES:
        out.append(f"unknown model {model}")
    elif price(model, job.get("size", "2K")) is None:
        out.append(f"{model} has no size {job.get('size', '2K')}")
    if job.get("aspect", "1:1") not in ASPECTS:
        out.append(f"aspect {job.get('aspect')} not one of {sorted(ASPECTS)}")
    if job.get("transparent") and model not in TRANSPARENT_MODELS:
        out.append(f"a transparent background only on {sorted(TRANSPARENT_MODELS)}")
    for r in job.get("refs") or []:
        if not Path(r).is_file():
            out.append(f"no reference image {r}")
    if len(job.get("refs") or []) > 14:
        out.append("at most 14 reference images")
    return out


def existing(folder: Path, name: str) -> list[Path]:
    return sorted(p for p in folder.glob(f"{name}-[0-9][0-9].png"))


def next_path(folder: Path, name: str) -> Path:
    n = 1
    while (folder / f"{name}-{n:02d}.png").exists():
        n += 1
    return folder / f"{name}-{n:02d}.png"


def run_jobs(jobs: list[dict], out: Path, max_usd: float, dry: bool) -> int:
    bad = {j.get("name", "?"): problems(j) for j in jobs if problems(j)}
    if bad:
        print(json.dumps({"bad": bad}, ensure_ascii=False), file=sys.stderr)
        return 2
    todo = []
    for j in jobs:
        n = int(j.get("count", 1))
        have = len(existing(out, j["name"])) if out.exists() else 0
        if have >= n:
            print(json.dumps({"name": j["name"], "skipped": f"{have} already in the folder"}, ensure_ascii=False))
            continue
        todo.append((j, n - have))
    cost = sum(price(j.get("model", DEFAULT_MODEL), j.get("size", "2K")) * n for j, n in todo)
    print(json.dumps({"images": sum(n for _, n in todo), "usd": round(cost, 4)}))
    if cost > max_usd:
        print(f"{cost:.2f} USD is over --max-usd {max_usd:.2f}: ask before spending more", file=sys.stderr)
        return 2
    if dry:
        for j, n in todo:
            print(json.dumps({"name": j["name"], "count": n, "body": {**body_for({**j, "refs": []}), "refs": j.get("refs") or []}}, ensure_ascii=False))
        return 0
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    log = out / "nano-banana-log.jsonl"
    for j, n in todo:
        model = j.get("model", DEFAULT_MODEL)
        for _ in range(n):
            started = time.time()
            try:
                res = call(f"models/{model}:generateContent", body_for(j))
                got = image_of(res)
                if not got:
                    reason = ((res.get("candidates") or [{}])[0].get("finishReason")) or (res.get("promptFeedback") or {}).get("blockReason")
                    raise RuntimeError(f"no image in the answer ({reason})")
                data, mime = got
                p = next_path(out, j["name"])
                p.write_bytes(data)
                line = {"file": p.name, "name": j["name"], "model": model, "prompt": j["prompt"], "aspect": j.get("aspect", "1:1"),
                        "size": j.get("size", "2K"), "transparent": bool(j.get("transparent")), "refs": j.get("refs") or [],
                        "mime": mime, "usage": res.get("usageMetadata"), "usd": price(model, j.get("size", "2K")),
                        "seconds": round(time.time() - started, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
            except Exception as e:
                failed = True
                line = {"name": j["name"], "model": model, "error": str(e)[:400], "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
            with log.open("a", encoding="utf-8") as f:
                f.write(json.dumps(line, ensure_ascii=False) + "\n")
            print(json.dumps({k: v for k, v in line.items() if k not in ("prompt", "usage")}, ensure_ascii=False))
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models", help="the image models the key can use (costs nothing)")
    j = sub.add_parser("jobs")
    j.add_argument("file", type=Path)
    o = sub.add_parser("one")
    o.add_argument("--prompt", required=True)
    o.add_argument("--name", required=True)
    o.add_argument("--model", default=DEFAULT_MODEL)
    o.add_argument("--aspect", default="1:1")
    o.add_argument("--size", default="2K")
    o.add_argument("--transparent", action="store_true")
    o.add_argument("--ref", action="append", default=[])
    o.add_argument("--count", type=int, default=1)
    for p in (j, o):
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--max-usd", type=float, default=1.0, help="refuse a run that would cost more (default 1.00 USD)")
        p.add_argument("--dry", action="store_true", help="say what would be sent and what it costs, send nothing")
    a = ap.parse_args()
    if a.cmd == "models":
        res = call("models?pageSize=1000")
        for m in res.get("models", []):
            name = m["name"].removeprefix("models/")
            if "image" in name or "banana" in name:
                print(name, "|", m.get("displayName", ""), "|", ",".join(m.get("supportedGenerationMethods", [])))
        return 0
    if a.cmd == "jobs":
        jobs = json.loads(a.file.read_text(encoding="utf-8-sig"))
    else:
        jobs = [{"name": a.name, "prompt": a.prompt, "model": a.model, "aspect": a.aspect, "size": a.size,
                 "transparent": a.transparent, "refs": a.ref, "count": a.count}]
    return run_jobs(jobs, a.out, a.max_usd, a.dry)


if __name__ == "__main__":
    sys.exit(main())
