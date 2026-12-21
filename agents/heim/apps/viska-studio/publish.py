"""Publish for review (open-glass story 3.13 AC 4, story 7.8): a film's versions, or a project's lightbox, put in the
repo's R2 folder, so Viska Studio's view mode at heim.heimai.org can show them on any device.

    python agents/heim/apps/viska-studio/publish.py --film <project>/<film> [--version N ...] [--dry]
    python agents/heim/apps/viska-studio/publish.py --lightbox <project> [--dry]
        [--heim <a Heim>] [--renders <folder> ...] [--media <folder>] [--repo <owner/repo>] [--storage <address>]

What goes up is only what this script makes, never an original and never raw footage (decision 34):
- a film's version: a review copy (H.264 and AAC, at most 1920 wide, made with ffmpeg from the render) and its poster,
  at <film>/review/v<N>.mp4 and v<N>.jpg, and the film's list <film>/review/published.json;
- a lightbox: each item's thumbnail at <project>/lightbox/thumbs/<id>.jpg, a photo's review copy (at most 1920 wide) at
  <project>/lightbox/review/<id>.jpg, a video's low-resolution preview (360 lines, made from its local: copy, else
  its file) at <project>/lightbox/review/<id>.mp4, and the list <project>/lightbox/published.json. The original stays
  in the drive; the preview is what the studio plays of a video too large for it (Agents Quarters story 4.3).
Every path is the path in the repo, so the R2 folder mirrors it; the bucket keeps each repo under <owner>/<repo>/.

The links come one of two ways, and the files go straight to R2 either way:
- the repo's storage Worker (--storage, else storage.previews: in the floor plan), with the person's GitHub token from
  GITHUB_TOKEN or the GitHub CLI (gh auth token): the person needs write access to the repo, nothing else;
- the bucket's own key, for the owner, from the environment through Heim's keys tool, never a file:
      python <keys.py> run "r2-example-key-id;r2-example-secret" --env "R2_KEY_ID;R2_SECRET" -- python publish.py ...
  with R2_ACCOUNT, R2_BUCKET and R2_JURISDICTION ("eu" for a bucket in the EU) set as well.

--dry says what would be made and where it would go, and makes, signs and sends nothing.
Viska runs the same step after a render (film-assembly). Needs ffmpeg/ffprobe, and the studio's server.py beside it.
"""
import argparse, datetime as dt, hashlib, hmac, json, os, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import quote, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import server  # noqa: E402  the studio's own reading of a Heim: the films, the versions, the lightbox, the posters

REVIEW = server.CACHE / "review"
TYPES = {".mp4": "video/mp4", ".jpg": "image/jpeg", ".json": "application/json"}
FILM_LIST = "review/published.json"
LIGHTBOX_LIST = "published.json"


# ---------- the links: the storage Worker, or the bucket's own key ----------

def presign(method: str, host: str, path: str, region: str, key_id: str, secret: str, seconds: int,
            ctype: str | None = None, now: dt.datetime | None = None, service: str = "s3") -> str:
    """A presigned S3 link (AWS Signature Version 4, query string), the Content-Type signed when given."""
    t = (now or dt.datetime.now(dt.timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    scope = f"{t[:8]}/{region}/{service}/aws4_request"
    headers = {"host": host, **({"content-type": ctype} if ctype else {})}
    signed = ";".join(sorted(headers))
    q = {"X-Amz-Algorithm": "AWS4-HMAC-SHA256", "X-Amz-Credential": f"{key_id}/{scope}", "X-Amz-Date": t,
         "X-Amz-Expires": str(seconds), "X-Amz-SignedHeaders": signed}
    enc = lambda s: quote(s, safe="-_.~")
    query = "&".join(f"{enc(k)}={enc(v)}" for k, v in sorted(q.items()))
    canonical = "\n".join([method, quote(path, safe="/-_.~"), query, "".join(f"{k}:{headers[k]}\n" for k in sorted(headers)),
                           signed, "UNSIGNED-PAYLOAD"])
    to_sign = "\n".join(["AWS4-HMAC-SHA256", t, scope, hashlib.sha256(canonical.encode()).hexdigest()])
    k = ("AWS4" + secret).encode()
    for part in (t[:8], region, service, "aws4_request"):
        k = hmac.new(k, part.encode(), hashlib.sha256).digest()
    sig = hmac.new(k, to_sign.encode(), hashlib.sha256).hexdigest()
    return f"https://{host}{quote(path, safe='/-_.~')}?{query}&X-Amz-Signature={sig}"


class BucketKey:
    """The owner's way: the bucket's own key, from the environment."""

    def __init__(self, repo: str):
        e = os.environ
        self.repo = repo
        self.bucket = e["R2_BUCKET"]
        j = e.get("R2_JURISDICTION", "")
        self.host = f"{e['R2_ACCOUNT']}{'.' + j if j else ''}.r2.cloudflarestorage.com"
        self.key_id, self.secret = e["R2_KEY_ID"], e["R2_SECRET"]

    def link(self, method, path, ctype=None):
        return presign(method, self.host, f"/{self.bucket}/{self.repo}/{path}", "auto", self.key_id, self.secret,
                       900 if method == "PUT" else 300, ctype)

    def pull(self, path):
        return self.link("GET", path)

    def push(self, path, ctype):
        return self.link("PUT", path, ctype)


# Cloudflare refuses Python's own name for a request (error 1010, answered 403) before the Worker sees it, so every
# request says what it is (2026-12-16, found with image-to-glass).
USER_AGENT = "heim-viska-studio-publish"


class StorageWorker:
    """The person's way: the repo's storage Worker, which checks their access on GitHub (story 7.8 AC 5)."""

    def __init__(self, repo: str, address: str, token: str):
        self.repo, self.address, self.token = repo, address.rstrip("/"), token

    def ask(self, body):
        req = urllib.request.Request(f"{self.address}/sign", data=json.dumps({"repo": self.repo, **body}).encode(),
                                     headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json", "User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                sys.exit(f"The storage Worker gives nothing for {self.repo}: is the repo in its bucket, and can you write to it?")
            raise

    def pull(self, path):
        return self.ask({"op": "pull", "paths": [path]})["urls"][path]

    def push(self, path, ctype):
        return self.ask({"op": "push", "path": path, "type": ctype})["url"]


def github_token():
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("No GitHub token: set GITHUB_TOKEN, or sign in with the GitHub CLI (gh auth login).")


def put(url: str, data: bytes, ctype: str):
    req = urllib.request.Request(url, data=data, method="PUT", headers={"Content-Type": ctype, "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=600) as r:
        if r.status not in (200, 201):
            raise RuntimeError(f"R2 answered {r.status}")


def get_json(url: str):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        raise
    except ValueError:
        return {}


# ---------- the repo: its name and its paths ----------

def repo_root(start: Path) -> Path:
    r = subprocess.run(["git", "-C", str(start), "rev-parse", "--show-toplevel"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"{start} is not in a git repo: the R2 folder mirrors the repo, so publishing needs one.")
    return Path(r.stdout.strip()).resolve()


def repo_name(root: Path) -> str:
    r = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True, encoding="utf-8")
    m = re.search(r"github\.com[:/]([A-Za-z0-9-]+)/([A-Za-z0-9._-]+?)(?:\.git)?/?$", r.stdout.strip())
    if not m:
        sys.exit("The repo has no GitHub origin to name it by: give it with --repo <owner/repo>.")
    return f"{m.group(1)}/{m.group(2)}"


def storage_path(p: str) -> str:
    """A path in the repo as the bucket keeps it; refused when it climbs, is absolute, or lies in the airlock."""
    parts = p.split("/")
    if not p or p.startswith("/") or "\\" in p or any(x in ("", ".", "..", ".git") for x in parts) or "airlock" in parts:
        raise ValueError(f"not a path for the R2 folder: {p}")
    return p


def rel(root: Path, p: Path) -> str:
    return storage_path(p.resolve().relative_to(root).as_posix())


# ---------- what is made: review copies, posters, thumbnails ----------

def review_copy(src: Path, out: Path) -> Path:
    """H.264 and AAC, at most 1920 wide, the moov atom first so it plays at once; remade when the render is newer."""
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-map", "0:a:0?",
                        "-vf", "scale='min(1920,iw)':-2", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(tmp)], capture_output=True, text=True)
    if r.returncode or not tmp.exists():
        sys.exit(f"ffmpeg could not make the review copy of {src}: {r.stderr.strip()[-400:]}")
    tmp.replace(out)
    return out


def photo_copy(src: Path, out: Path) -> Path | None:
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-frames:v", "1", "-vf", "scale='min(1920,iw)':-2",
                        "-q:v", "3", str(out)], capture_output=True)
    return out if not r.returncode and out.exists() else None


def video_preview(src: Path, out: Path) -> Path | None:
    """The low-resolution preview of a lightbox video (story 4.3): 360 lines, H.264 at CRF 30 and mono AAC at 64 kbit/s,
    the moov atom first, small enough to stream from R2 on a phone (a meeting of 2 h 29 min comes to a few hundred MB).
    Made once, into the cache where the work mode plays it too; remade when the source is newer."""
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-map", "0:a:0?",
                        "-vf", "scale=-2:'min(360,ih)'", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-ac", "1", "-b:a", "64k", "-movflags", "+faststart", str(tmp)], capture_output=True, text=True)
    if r.returncode or not tmp.exists():
        print(f"  ffmpeg could not make the preview of {src.name}: {r.stderr.strip()[-300:]}")
        return None
    tmp.replace(out)
    return out


def made_here(p: Path) -> Path:
    """Only what this script or the studio made goes up, never a file from the disk or the drive as it is."""
    if server.CACHE.resolve() not in p.resolve().parents:
        raise ValueError(f"not made for review, so not published: {p}")
    return p


# ---------- the plans ----------

def film_plan(heim, root: Path, pid: str, fid: str, versions: list[str]):
    d = heim.film_dir(pid, fid)
    if not d:
        sys.exit(f"No film {pid}/{fid} in {heim.root}.")
    film = server.read_yaml(d / "film.yaml")
    name = str(film.get("name") or fid)
    files = heim.version_files(d, film, name)
    if not files:
        sys.exit(f"No rendered versions of {pid}/{fid} were found (versions/, renders: in film.yaml, --renders).")
    numbered = sorted(k for k in files if isinstance(k, int))
    wanted = [int(v) if v.isdigit() else v for v in versions] or [numbered[-1] if numbered else "final"]
    missing = [v for v in wanted if v not in files]
    if missing:
        sys.exit(f"No render of version {', '.join(map(str, missing))} of {pid}/{fid}; there are {', '.join(map(str, files))}.")
    base = rel(root, d) + "/"
    return {"list": base + FILM_LIST, "group": "versions",
            "entries": [{"key": str(n), "src": files[n], "copy": f"v{n}.mp4", "poster": f"v{n}.jpg",
                         "out": REVIEW / pid / fid} for n in wanted], "folder": base + "review/"}


def lightbox_plan(heim, root: Path, pid: str):
    if pid not in heim.project_ids():
        sys.exit(f"No project {pid} in {heim.root}.")
    base = rel(root, heim.project_dir(pid)) + "/lightbox/"
    entries = []
    for it in heim.catalogue(pid):
        iid = str(it["id"])
        if not re.match(r"^[\w.-]{1,100}$", iid):
            continue
        kind = str(it.get("kind") or "video")
        f = heim.locate(pid, it.get("file"))
        # A video's preview is made from a copy on this computer before the file in the drive (nothing heavy from it).
        vsrc = heim.locate(pid, it.get("local")) or f
        copy = ({"copy": f"review/{iid}.jpg"} if kind == "photo" and f else
                {"copy": f"review/{iid}.mp4", "vsrc": vsrc} if kind == "video" and vsrc else {})
        entries.append({"key": iid, "item": it, "kind": kind, "src": f, "thumb": f"thumbs/{iid}.jpg", **copy, "out": REVIEW / pid / "lightbox"})
    return {"list": base + LIGHTBOX_LIST, "group": "items", "entries": entries, "folder": base}


# ---------- publishing ----------

def publish(plan, links, heim, pid, dry: bool, now: str):
    folder = plan["folder"]
    say = "would put" if dry else "put"
    done = {}
    for e in plan["entries"]:
        uploads = []   # (relative path in the list's folder, local file)
        meta = {}
        if plan["group"] == "versions":
            if dry:
                print(f"  v{e['key']}: a review copy of {e['src'].name} ({e['src'].stat().st_size // 1048576} MB) and its poster")
            else:
                copy = review_copy(e["src"], e["out"] / e["copy"])
                poster = server.poster(copy, e["out"] / e["poster"])
                uploads = [(e["copy"], copy)] + ([(e["poster"], poster)] if poster else [])
                p = server.probe(copy)
                meta = {k: p[k] for k in ("duration", "width", "height") if p.get(k)}
            meta = {"file": e["src"].name, "time": now, **meta}
            names = {"copy": e["copy"], "poster": e["poster"]}
        else:
            if dry:
                what = (f" and a low-resolution preview of {e['vsrc'].name} ({e['vsrc'].stat().st_size // 1048576} MB)" if "vsrc" in e
                        else " and a review copy" if "copy" in e else "")
                print(f"  {e['key']}: a thumbnail" + what + ("" if e["src"] or e["item"].get("poster") or e["item"].get("local") else " (no file on this computer: skipped)"))
                names = {"thumb": e["thumb"], **({"copy": e["copy"]} if "copy" in e else {})}
            else:
                thumb = heim.poster_of(pid, e["item"])
                copy = (video_preview(e["vsrc"], e["out"] / f"{e['key']}.mp4") if "vsrc" in e
                        else photo_copy(e["src"], e["out"] / f"{e['key']}.jpg") if "copy" in e else None)
                uploads = ([(e["thumb"], thumb)] if thumb else []) + ([(e["copy"], copy)] if copy else [])
                names = {k: n for k, n, f in (("thumb", e["thumb"], thumb), ("copy", e.get("copy"), copy)) if f}
                if not names:
                    print(f"  {e['key']}: no file on this computer to make a thumbnail from; skipped")
                    continue
            meta = {"time": now}
        for name, local in uploads:
            path = storage_path(folder + name)
            data = made_here(local).read_bytes()
            ctype = TYPES[local.suffix.lower()]
            print(f"  {say} {path} ({len(data) // 1024} KB)")
            put(links.push(path, ctype), data, ctype)
        if dry:
            for n in names.values():
                print(f"  {say} {folder + n}")
        done[e["key"]] = {**names, **meta}
    # The list: what was there, with these entries laid over it.
    print(f"  {say} {plan['list']}")
    if dry:
        return done
    old = get_json(links.pull(plan["list"]))
    group = old.get(plan["group"]) if isinstance(old, dict) and isinstance(old.get(plan["group"]), dict) else {}
    body = json.dumps({**(old if isinstance(old, dict) else {}), plan["group"]: {**group, **done}}, ensure_ascii=False, indent=1).encode()
    put(links.push(plan["list"], "application/json"), body, "application/json")
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    what = ap.add_mutually_exclusive_group(required=True)
    what.add_argument("--film", help="<project>/<film>; a film at the Heim's root is _/<film>")
    what.add_argument("--lightbox", help="<project>")
    ap.add_argument("--version", action="append", default=[], help="a version to publish (N or final; may be repeated); default the newest")
    ap.add_argument("--heim", type=Path, help="the Heim folder (default: the nearest at or above this folder)")
    ap.add_argument("--renders", type=Path, action="append", default=[], help="a folder with rendered versions (may be repeated)")
    ap.add_argument("--media", type=Path, help="the media folder, for the lightbox's thumbnails")
    ap.add_argument("--repo", help="owner/repo (default: the repo's GitHub origin)")
    ap.add_argument("--storage", help="the storage Worker's address (default: storage.previews: in the floor plan)")
    ap.add_argument("--dry", action="store_true", help="say what would be published, and make or send nothing")
    a = ap.parse_args()

    root_heim = (a.heim or server.find_heim(Path.cwd()) or Path()).resolve()
    if not server.floor_file(root_heim):
        sys.exit(f"No .heimai/heimai.yaml or heim.yaml in {root_heim}. Give the Heim with --heim <folder>.")
    heim = server.Heim(root_heim, [p.expanduser().resolve() for p in a.renders], "publish", "en", a.media.expanduser() if a.media else None)
    root = repo_root(root_heim)
    repo = a.repo or repo_name(root)
    if a.film:
        pid, _, fid = a.film.partition("/")
        plan = film_plan(heim, root, pid, fid, a.version)
    else:
        pid = a.lightbox
        plan = lightbox_plan(heim, root, pid)

    storage = a.storage or ((heim.meta.get("storage") or {}).get("previews") if isinstance(heim.meta.get("storage"), dict) else None)
    if a.dry:
        links, how = None, f"the storage Worker {storage}" if storage else "the bucket's key" if os.environ.get("R2_KEY_ID") else "no links (give --storage, or the bucket's key)"
    elif os.environ.get("R2_KEY_ID") and not a.storage:
        links, how = BucketKey(repo), f"the bucket {os.environ.get('R2_BUCKET')}"
    elif storage:
        if urlparse(storage).scheme != "https" and urlparse(storage).hostname not in ("localhost", "127.0.0.1"):
            sys.exit(f"The storage Worker's address must be https: {storage}")
        links, how = StorageWorker(repo, storage, github_token()), f"the storage Worker {storage}"
    else:
        sys.exit("No way to R2: storage.previews: in the floor plan, --storage, or the bucket's key in the environment.")
    print(f"{'Dry run: ' if a.dry else ''}publishing {a.film or a.lightbox} of {repo} for review, through {how}")
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    done = publish(plan, links, heim, pid, a.dry, now)
    print(f"{'Would publish' if a.dry else 'Published'} {len(done)} {'versions' if plan['group'] == 'versions' else 'items'}.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
