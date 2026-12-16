"""Higgsfield: generate images through Higgsfield's REST API and save them where the work lives.

Standard library only. The key comes from the environment as HF_KEY ("key-id:key-secret"), given for one run by
Heim's Bitwarden tool or keys tool (tool.md); it is never read from a file, printed or passed as an argument.

  python higgsfield.py jobs <jobs.json> --out <folder>      run every job in the file, skip what is already saved
  python higgsfield.py one --model <id> --prompt "<text>" --out <folder> --name <name> [--arg key=value ...]

A jobs file is a list of {"name": "...", "model": "...", "prompt": "...", "args": {...}}. Each image is saved as
<name>.<ext> (or <name>-<n>.<ext> when a job returns several), and a line per job goes to <folder>/higgsfield-log.jsonl
with the model, the arguments, the request id and the status, so every picture can be traced and remade.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

BASE = "https://api.higgsfield.ai"
TERMINAL = {"completed", "failed", "nsfw", "canceled", "cancelled"}


def key():
    k = os.environ.get("HF_KEY", "")
    if ":" not in k:
        sys.exit("HF_KEY is missing or not in key-id:key-secret form; run through the Bitwarden or keys tool (tool.md).")
    return k


def call(method, url, body=None, idem=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Key " + key())
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if idem:
        req.add_header("Idempotency-Key", idem)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:400]
        raise RuntimeError(f"{method} {url.split('?')[0]} -> {e.code}: {detail}") from None


def run_job(job, out):
    name, model = job["name"], job["model"]
    body = {"prompt": job["prompt"], **job.get("args", {})}
    done = [f for f in os.listdir(out) if f.split(".")[0] == name or f.startswith(name + "-")]
    if done:
        print(f"skip  {name} (already saved: {', '.join(sorted(done))})")
        return "skipped"
    sub = call("POST", f"{BASE}/{model}", body, idem=str(uuid.uuid4()))
    rid = sub.get("request_id")
    status_url = sub.get("status_url") or f"{BASE}/requests/{rid}/status"
    status, res, t0 = sub.get("status"), sub, time.time()
    while status not in TERMINAL:
        if time.time() - t0 > 600:
            status = "timeout"
            break
        time.sleep(3)
        res = call("GET", status_url)
        status = res.get("status")
    saved = []
    if status == "completed":
        urls = [i["url"] for i in res.get("images", []) if i.get("url")]
        for n, u in enumerate(urls, 1):
            ext = os.path.splitext(u.split("?")[0])[1] or ".png"
            fn = f"{name}{'' if len(urls) == 1 else '-' + str(n)}{ext}"
            urllib.request.urlretrieve(u, os.path.join(out, fn))
            saved.append(fn)
    line = {"name": name, "model": model, "args": body, "request_id": rid, "status": status,
            "files": saved, "error": res.get("error"), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(os.path.join(out, "higgsfield-log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    print(f"{status:9} {name} {' '.join(saved) if saved else res.get('error') or ''}")
    return status


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    j = s.add_parser("jobs")
    j.add_argument("file")
    j.add_argument("--out", required=True)
    o = s.add_parser("one")
    o.add_argument("--model", required=True)
    o.add_argument("--prompt", required=True)
    o.add_argument("--name", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--arg", action="append", default=[], help="key=value, sent as a string unless it parses as JSON")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.cmd == "jobs":
        with open(a.file, encoding="utf-8") as f:
            jobs = json.load(f)
    else:
        args = {}
        for kv in a.arg:
            k, v = kv.split("=", 1)
            try:
                args[k] = json.loads(v)
            except ValueError:
                args[k] = v
        jobs = [{"name": a.name, "model": a.model, "prompt": a.prompt, "args": args}]
    results = []
    for job in jobs:
        try:
            results.append(run_job(job, a.out))
        except RuntimeError as e:
            print(f"error     {job['name']} {e}")
            results.append("error")
    ok = sum(r in ("completed", "skipped") for r in results)
    print(f"{ok} of {len(jobs)} done")
    sys.exit(0 if ok == len(jobs) else 1)


if __name__ == "__main__":
    main()
