"""Viska Studio for any Heim: the Heim's projects with their lightbox, ingest and delivery, and the films reviewed
version by version.

    python agents/heim/apps/viska-studio/server.py [--heim <a Heim>] [--media <folder>] [--renders <folder> ...]
                                                   [--port 8790] [--lang en] [--no-open]

The page at / is the studio in the glass's stack (open-glass story 3.13), built into web/ from open-glass/app/web; this
server is its file part. The first page, in static/, stays at /classic/ until it is retired (criterion 9).

Copied from a client's Viska Studio (which stays unchanged) and made
neutral: no client names, data or taste (Mårten, 2026-11-15). Stories 4.1 (films) and 4.2 (projects) in the Agents
Quarters PRD.

- The Heim: --heim, or the nearest folder with a heim.yaml at or above the current folder.
- The projects (story 4.2): every folder under projects: with a lightbox/media.yaml or a film/*/film.yaml. Per project
  the catalogue lightbox/media.yaml (media: [{id, kind, file, title, recorded, duration, drive_id, local, poster,
  ingest: {step: {status, file, note}}}]) and the deliveries lightbox/delivery.yaml (deliveries: [{title, film, version,
  channel, format, status, file, drive_id, link}]). Both are written by Viska; the studio only reads them. The person's
  rating, favourite and note go in lightbox/events-<user>.jsonl.
- The media: --media <folder>, the project's media folder being <folder>/projects/<project>/ (the storage mirrors the
  repo). A relative file is looked for there, then in <folder>, then in the project's folder in the repo; an absolute
  one is taken as it is. Nothing heavy is read from it: a video is played from it only when it is smaller than
  PLAY_LIMIT, a poster is one frame read once into the cache (or made from poster: / local: on this computer), and
  durations of catalogued media come from media.yaml, never from ffprobe on the drive.
- The films: every film.yaml under <projects>/<project>/film/<film>/ (projects: in heim.yaml, default projects/), and
  under film/<film>/ at the Heim's root.
- The versions: rendered files named <film>-version-NN or <film>-vNN (.mp4, .mov, .m4v) in the film's versions/
  folder, in the folders listed under renders: in film.yaml, and in every --renders folder. Only the computer's own
  disk is read unless the person names a cloud folder. With final: true in film.yaml, <film>.mp4 is the delivered film.
- A film built from sections (film.yaml order: [{section: vN}], one YAML per section in sections/ or sektioner/) shows
  which sections changed in each version, from the built-versions record (built-versions.json, scripts/built-versions.json
  or skript/byggda-versioner.json: {"8": {"section": "v2", ...}}) and the section's own history line for that version.
- The review: <film>/review/events-<user>.jsonl, one event per line, one file per person, so two computers never write
  the same file. Viska answers with reply.py into review/events-viska.jsonl. The studio never runs git.
- The person: user: in ~/.heimai/me.md (--user overrides). The page's words: static/lang/<language>.json. The default is
  --lang, else language: in heim.yaml (the Heim's own language, Swedish for a Swedish-speaking Heim), else language: in ~/.heimai/me.md,
  else English; the person can choose another on the page, and every file in static/lang/ is a choice (Mårten, 2026-11-19).
- The look: the Heim's brand/design-system/tokens.css when it has one, otherwise the studio's neutral greys.
- The Heim's customizations (story 5.11): agents/heim/customizations/apps/viska-studio/, never touched by heim-sync.
  settings.yaml (defaults for the options below, the name, the tabs), theme.css with its assets/, texts/<lang>.json
  merged over the page's words, and plugins/<name>/ (a tab of the Heim's own). The contract is in app.md.

Needs Python 3.10+, PyYAML, and ffmpeg/ffprobe for posters, durations and the sound in VS Code's built-in browser.
"""
import argparse, datetime as dt, email.utils, hashlib, json, mimetypes, re, subprocess, sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlparse, parse_qs

try:
    import yaml
except ImportError:
    sys.exit("Viska Studio needs PyYAML to read film.yaml: python -m pip install pyyaml")
import post   # story 4.5: the Post button, beside this file

HERE = Path(__file__).resolve().parent
DEFAULT_GLASS = "https://heim.heimai.org"   # decision 49
GLASS = DEFAULT_GLASS   # set by --glass, settings.yaml or glass_url: in ~/.heimai/me.md
STATIC = HERE / "static"
# open-glass story 3.13: the studio in the glass's stack, built from open-glass/app/web (npm run build:viska-studio).
# Served at / when it is here; the Python page in static/ stays at /classic/ until it is retired (criterion 9).
WEB = HERE / "web"
# story 5.11: the Heim's customizations, beside the synced layers (agents/heim/customizations/apps/<app>/); --custom overrides
CUSTOM = HERE.parent.parent / "customizations" / "apps" / HERE.name
SETTINGS = {}                                   # settings.yaml, read once at start
TABS = ("overview", "lightbox", "ingest", "delivery")
PLUGINS = {}                                    # name -> {name, title, slot, script, module}
CACHE = Path.home() / ".cache" / "heim" / "viska-studio"
RAVENS_HEIM = None                              # story 4.5: the owner's Heim with the ravens' instructions (post.py)
VIDEO = (".mp4", ".mov", ".m4v")
EVENT_TYPES = ("feedback", "approve", "make", "ask")
LOCK = threading.Lock()
# story 4.2: the project's lightbox, ingest and delivery
IMAGE = (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp")
PLAY_LIMIT = 200 * 1024 * 1024   # a video larger than this is never streamed from the media folder (Drive's player or local:)
LB_EVENT_TYPES = ("rate", "favourite", "note")
INGEST_STEPS = ("copied", "preview", "transcript", "cleaned", "catalogued")
STEP_STATES = ("done", "running", "waiting", "failed")
DELIVERY_STATES = ("to make", "to approve", "approved", "delivered")
BRIEF_SECTIONS = r"(kort|summary|sammanfattning|syfte|purpose)"


def me():
    """The person at this computer: the key: value lines of ~/.heimai/me.md (user, language)."""
    f = Path.home() / ".heimai" / "me.md"
    out = {}
    if f.exists():
        for k, v in re.findall(r"^(user|language|name|glass_url):\s*([^#\n]*?)\s*(?:#.*)?$", f.read_text(encoding="utf-8", errors="replace"), re.M):
            out.setdefault(k, v.strip())
    return out


def floor_file(d: Path):
    """The Heim's floor plan: .heimai/heimai.yaml (heimai: 2, decision 34), else heim.yaml at the root (heim: 1)."""
    for f in (d / ".heimai" / "heimai.yaml", d / "heim.yaml"):
        if f.is_file():
            return f
    return None


def find_heim(start: Path):
    for d in [start, *start.parents]:
        if floor_file(d):
            return d
    return None


def read_yaml(p: Path):
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as e:
        print(f"Could not read {p}: {e}", flush=True)
        return {}


def first_heading(p: Path):
    try:
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    except OSError:
        pass
    return ""


def iso(ts):
    return dt.datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds")


# ---------- the files on disk: durations and sizes, posters, sound for VS Code ----------

PROBES, PROBE_LOCK = None, threading.Lock()


def probe(p: Path):
    """Duration, width and height of a video, cached by path, size and time so ffprobe runs once per file."""
    global PROBES
    f = CACHE / "probe.json"
    with PROBE_LOCK:
        if PROBES is None:
            try:
                PROBES = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                PROBES = {}
    try:
        s = p.stat(); k = f"{p}|{s.st_size}|{int(s.st_mtime)}"
    except OSError:
        return {}
    if k in PROBES:
        return PROBES[k]
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                            "-of", "json", str(p)], capture_output=True, text=True, timeout=60)
        j = json.loads(r.stdout or "{}")
        st = (j.get("streams") or [{}])[0]
        out = {"duration": round(float(j.get("format", {}).get("duration") or 0), 2), "width": st.get("width"), "height": st.get("height")}
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {}
    with PROBE_LOCK:
        PROBES[k] = out
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(PROBES, ensure_ascii=False), encoding="utf-8")
    return out


PATH_LOCKS = {}


def path_lock(p: Path):
    with LOCK:
        return PATH_LOCKS.setdefault(str(p), threading.Lock())


def poster(src: Path, out: Path):
    """A still from the version for the carousel: the first of three frames early in the film that is not dark, so a
    black opening is never the poster, and the opening (where a film usually shows what it is) is preferred over a bright
    slide later on (2026-11-18: the brightest frame was a white slide). Remade when the version is newer."""
    with path_lock(out):
        if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
            return out
        out.parent.mkdir(parents=True, exist_ok=True)
        d = probe(src).get("duration") or 0
        best = None
        for i, sec in enumerate([max(0.3, min(d * f, lim)) for f, lim in ((0.005, 8), (0.02, 30), (0.06, 90))] if d else [0.3]):
            cand = out.with_name(f"{out.stem}.c{i}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sec:.2f}", "-i", str(src), "-frames:v", "1",
                            "-vf", "scale=640:-2", "-q:v", "4", str(cand)], capture_output=True)
            if not cand.exists():
                continue
            try:
                from PIL import Image, ImageStat
                y = ImageStat.Stat(Image.open(cand).convert("L")).mean[0]
            except Exception:   # without Pillow the first frame is the poster
                y = 255
            if best is None or y > best[0]:
                if best:
                    best[1].unlink(missing_ok=True)
                best = (y, cand)
            else:
                cand.unlink(missing_ok=True)
            if y > 40:   # not dark: this one
                break
        for c in out.parent.glob(f"{out.stem}.c*.jpg"):
            if not best or c != best[1]:
                c.unlink(missing_ok=True)
        if best:
            best[1].replace(out)
        return out if out.exists() else None


def still(src: Path, out: Path, at: float):
    """A lightbox poster: the photo scaled down, or ONE frame of a video at `at` seconds, with -ss before -i so ffmpeg
    seeks and reads only what that frame needs. Made once; the cache name carries the source and the time, so it is
    never remade (and the source never read again) unless media.yaml names another source."""
    with path_lock(out):
        if out.exists():
            return out
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.stem + ".part.jpg")
        cmd = ["ffmpeg", "-v", "error", "-y"] + ([] if src.suffix.lower() in IMAGE else ["-ss", f"{at:.2f}"]) + \
              ["-i", str(src), "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", str(tmp)]
        try:
            subprocess.run(cmd, capture_output=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if tmp.exists():
            tmp.replace(out)
        return out if out.exists() else None


def listen(src: Path, out: Path):
    """The version with its sound as MP3, for VS Code's built-in browser (Electron), which decodes neither AAC nor the
    cameras' LPCM (found in the client's studio, 2026-11-02). The picture is copied untouched, the copy lives in the cache on
    this computer, and the file itself is never changed. Without ffmpeg the file is played as it is."""
    with path_lock(out):
        if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
            return out
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.stem + ".part.mp4")
        try:
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "copy",
                                "-c:a", "libmp3lame", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], capture_output=True)
        except OSError:
            return src
        if r.returncode or not tmp.exists():
            return src
        tmp.replace(out)
        return out


def background(fn, *a):
    threading.Thread(target=lambda: fn(*a), daemon=True).start()


# ---------- the Heim and its films ----------

class Heim:
    def __init__(self, root: Path, renders, user, lang, media=None):
        self.root, self.renders, self.user, self.media = root, renders, user, media
        self.meta = read_yaml(floor_file(root))
        self.projects_dir = root / str(self.meta.get("projects") or "projects").strip("/")
        self.lang = lang or SETTINGS.get("lang") or self.meta.get("language") or me().get("language") or "en"
        if self.lang not in {l["code"] for l in languages()}:
            self.lang = "en"

    def film_dirs(self):
        """{(project, film): folder}. A film at the Heim's root has the project '_'."""
        out = {}
        if self.projects_dir.is_dir():
            for f in sorted(self.projects_dir.glob("*/film/*/film.yaml")):
                out[(f.parent.parent.parent.name, f.parent.name)] = f.parent
        for f in sorted(self.root.glob("film/*/film.yaml")):
            out[("_", f.parent.name)] = f.parent
        return out

    def film_dir(self, pid, fid):
        return self.film_dirs().get((pid, fid))

    def project_name(self, pid):
        if pid == "_":
            return self.meta.get("name") or self.root.name
        return first_heading(self.projects_dir / pid / "00-index.md") or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", pid).replace("-", " ").capitalize()

    def people(self):
        """Display names from the Heim's users/<id>/user.md (name:), first name only."""
        # heimai: 2 names the users' folder users: (people: is the contacts); heim: 1 named it people:
        key = self.meta.get("users") if self.meta.get("heimai") else self.meta.get("people")
        d = self.root / str(key or "users").strip("/")
        out = {}
        for f in d.glob("*/user.md") if d.is_dir() else []:
            m = re.search(r"^name:\s*(.+?)\s*$", f.read_text(encoding="utf-8", errors="replace"), re.M)
            if m and not f.parent.name.startswith("_"):
                out[f.parent.name] = m.group(1).split()[0]
        return out

    # --- versions ---

    def render_folders(self, d: Path, film: dict):
        folders = [d / "versions"]
        for r in film.get("renders") or []:
            p = Path(str(r)).expanduser()
            folders.append(p if p.is_absolute() else d / p)
        return folders + list(self.renders)

    def version_files(self, d: Path, film: dict, name: str):
        """{n: Path} for <name>-version-NN and <name>-vNN; the newest file wins when a number is in two folders.
        'final' for <name>.mp4 when film.yaml says final: true."""
        pat = re.compile(r"^" + re.escape(name) + r"-(?:version-|v)(\d+)\.(?:mp4|mov|m4v)$", re.I)
        out = {}
        for folder in self.render_folders(d, film):
            try:
                files = [f for f in folder.iterdir() if f.is_file()] if folder.is_dir() else []
            except OSError:
                continue
            for f in files:
                m = pat.match(f.name)
                key = int(m.group(1)) if m else "final" if film.get("final") and f.name.lower() in (name.lower() + e for e in VIDEO) else None
                if key is not None and (key not in out or f.stat().st_mtime > out[key].stat().st_mtime):
                    out[key] = f
        return out

    @staticmethod
    def built_record(d: Path):
        for p in (d / "built-versions.json", d / "scripts" / "built-versions.json", d / "skript" / "byggda-versioner.json"):
            if p.exists():
                try:
                    return {int(k): v for k, v in json.loads(p.read_text(encoding="utf-8")).items() if str(k).isdigit()}
                except (OSError, ValueError):
                    return {}
        return {}

    @staticmethod
    def sections_dir(d: Path):
        return next((p for p in (d / "sections", d / "sektioner") if p.is_dir()), None)

    def sections(self, d: Path):
        sd = self.sections_dir(d)
        out = {}
        for f in sorted(sd.glob("*.yaml")) if sd else []:
            s = read_yaml(f)
            out[f.stem] = s if isinstance(s, dict) else {}
        return out

    @staticmethod
    def history_note(sec: dict, ver: str):
        """The section's own line for a version: 'v3 2026-11-18: what changed' → ('2026-11-18', 'what changed')."""
        for h in sec.get("history") or []:
            m = re.match(r"^\s*" + re.escape(str(ver)) + r"\b\s*([0-9]{4}-[0-9]{2}-[0-9]{2})?\s*:?\s*(.*)$", str(h), re.S)
            if m:
                return m.group(1) or "", m.group(2).strip()
        return "", ""

    def changes(self, n, built, secs):
        """What changed in version n against the version built before it, section by section."""
        cur = built.get(n)
        if not cur:
            return None
        before = [k for k in built if k < n]
        if not before:
            return []
        prev = built[max(before)]
        out = []
        for name, ver in cur.items():
            if prev.get(name) != ver:
                s = secs.get(name, {})
                day, note = self.history_note(s, ver)
                out.append({"section": name, "title": s.get("title") or name, "version": ver, "kind": "new" if name not in prev else "changed",
                            "note": note, "day": day})
        for name in prev:
            if name not in cur:
                out.append({"section": name, "title": secs.get(name, {}).get("title") or name, "kind": "dropped"})
        return out

    # --- the review log ---

    @staticmethod
    def events(d: Path):
        ev = []
        for f in sorted((d / "review").glob("events-*.jsonl")):
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        ev.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        return sorted(ev, key=lambda e: e.get("time", ""))

    def add_event(self, d: Path, e: dict):
        e = {"time": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "by": self.user, **e}
        f = d / "review" / f"events-{self.user}.jsonl"
        f.parent.mkdir(exist_ok=True)
        with LOCK, open(f, "a", encoding="utf-8") as h:
            h.write(json.dumps(e, ensure_ascii=False) + "\n")
        return e

    def stamp(self, d: Path):
        """Changes when the film, its review log or its versions change: the page polls it and redraws."""
        film = read_yaml(d / "film.yaml")
        parts = [f.stat().st_mtime for f in (d / "review").glob("*.jsonl")] + [(d / "film.yaml").stat().st_mtime]
        parts += [f.stat().st_mtime for f in self.version_files(d, film, str(film.get("name") or d.name)).values()]
        return str(round(max(parts), 2)) + "-" + str(len(parts))

    # --- one film ---

    def film(self, pid, fid, full=True):
        d = self.film_dir(pid, fid)
        film = read_yaml(d / "film.yaml")
        name = str(film.get("name") or fid)
        files = self.version_files(d, film, name)
        built = self.built_record(d)
        record = {int(v["n"]): v for v in (read_yaml(d / "versions.yaml") or {}).get("versions", []) if isinstance(v, dict) and str(v.get("n", "")).isdigit()} \
            if (d / "versions.yaml").exists() else {}
        nums = sorted({k for k in files if isinstance(k, int)} | set(built) | set(record), reverse=True)
        if "final" in files:
            nums = ["final"] + nums
        ev = self.events(d)
        feedback, approvals, make, talk = {}, {}, None, []
        for e in ev:
            t, v = e.get("type"), str(e.get("version"))
            if t == "feedback":
                feedback[v] = {"text": e.get("text", ""), "by": e.get("by"), "time": e.get("time")}
            elif t == "approve":
                approvals[v] = {"by": e.get("by"), "time": e.get("time")} if e.get("value", True) else None
            elif t == "make":
                make = e
            if t in ("ask", "reply") and e.get("text"):
                talk.append({k: e[k] for k in ("time", "by", "type", "text", "quote", "context") if k in e})
        secs = self.sections(d) if full else {}
        delivered_ok = self.delivery_approvals(pid, fid)
        versions = []
        for n in nums:
            f, rec = files.get(n), record.get(n, {}) if isinstance(n, int) else {}
            info = probe(f) if f else {}
            asked = ""
            if isinstance(n, int):
                prev = [m for m in nums if isinstance(m, int) and m < n]
                if prev:
                    p = str(prev[0])
                    mk = [e for e in ev if e.get("type") == "make" and str(e.get("version")) == p]
                    asked = (mk[-1].get("feedback") if mk else "") or (feedback.get(p) or {}).get("text", "")
            ok = approvals.get(str(n)) or ({"by": rec["approved_by"], "time": rec.get("approved_at")} if rec.get("approved_by") else None) \
                or (delivered_ok.get(n) if str(n) not in approvals else None)
            versions.append({"n": n, "label": "final" if n == "final" else f"v{n}", "file": f.name if f else "", "folder": str(f.parent) if f else "",
                             "time": rec.get("time") or (iso(f.stat().st_mtime) if f else ""), **info,
                             "asked": rec.get("feedback") or asked, "changes": (rec.get("changes") if rec.get("changes") else None),
                             "sections_changed": self.changes(n, built, secs) if full and isinstance(n, int) else None,
                             "approved": ok, "feedback": feedback.get(str(n))})
        latest = next((v for v in versions if v["n"] != "final"), versions[0] if versions else None)
        queue = None
        if latest:
            # Produce changes on the latest version: Viska's turn until a newer version is found, unless the person
            # approved the version after asking for changes (the later of the two counts)
            asked_again = make and isinstance(latest["n"], int) and str(make.get("version", "")).isdigit() and int(make["version"]) >= latest["n"]
            if asked_again and not (latest["approved"] and str(latest["approved"].get("time") or "") > make.get("time", "")):
                queue = "to-process"
            elif latest["approved"] or "final" in files:
                queue = "done"
            else:
                queue = "to-approve"
        poster_n = next((v["n"] for v in versions if v["file"]), None)
        out = {"project": pid, "id": fid, "name": name, "title": film.get("title") or name, "project_name": self.project_name(pid),
               "version": film.get("version"), "final": bool(film.get("final")), "reviewed": film.get("reviewed"),
               "latest": latest["n"] if latest else None, "queue": queue, "count": len(versions),
               "poster": f"/poster/{pid}/{fid}/{poster_n}" if poster_n is not None else "", "time": latest["time"] if latest else ""}
        if not full:
            return out
        order = []
        for entry in film.get("order") or []:
            if isinstance(entry, dict) and entry:
                (sname, sver), = list(entry.items())[:1]
            else:
                sname, sver = str(entry), ""
            s = secs.get(sname, {})
            says = (s.get("story") or {}).get("says", "") if isinstance(s.get("story"), dict) else ""
            order.append({"name": sname, "title": s.get("title") or sname, "version": sver, "file_version": s.get("version"),
                          "status": s.get("status") or "", "kind": s.get("kind") or "scene", "says": says,
                          "history": [str(h) for h in s.get("history") or []]})
        reviewed = built.get(int(film["reviewed"])) if str(film.get("reviewed") or "").isdigit() else None
        for s in order:
            s["changed_since_reviewed"] = bool(reviewed) and reviewed.get(s["name"]) != s["version"]
        docs = [{"file": f.name, "title": first_heading(f) or f.stem} for f in sorted(d.glob("*.md"))]
        return {**out, "versions": versions, "sections": order, "docs": docs, "talk": talk, "people": self.people(),
                "folder": str(d), "stamp": self.stamp(d), "user": self.user}

    # --- the projects (story 4.2) ---

    def project_dir(self, pid):
        return self.root if pid == "_" else self.projects_dir / pid

    def project_ids(self):
        """Every project with media (lightbox/media.yaml) or films, the newest first (the date the folder starts with)."""
        ids = {p for p, _ in self.film_dirs()}
        if self.projects_dir.is_dir():
            ids |= {f.parent.parent.name for f in self.projects_dir.glob("*/lightbox/media.yaml")}
        return sorted(ids, key=lambda p: (p != "_", self.project_date(p), p), reverse=True)

    @staticmethod
    def project_date(pid):
        m = re.match(r"^(\d{4}-\d{2}-\d{2})", pid)
        return m.group(1) if m else ""

    def media_dirs(self, pid):
        """Where a relative path is looked for: the project's media folder, the media root, the project in the repo."""
        out = []
        if self.media:
            out += [self.media / "projects" / pid, self.media]
        return out + [self.project_dir(pid)]

    def locate(self, pid, rel):
        """The file a media.yaml or delivery.yaml path points at, or None. Only the file's entry is looked up (a stat),
        never its content."""
        if not rel:
            return None
        p = Path(str(rel)).expanduser()
        for c in [p] if p.is_absolute() else [d / p for d in self.media_dirs(pid)]:
            try:
                if c.exists():
                    return c
            except OSError:
                pass
        return None

    def catalogue(self, pid):
        y = read_yaml(self.project_dir(pid) / "lightbox" / "media.yaml")
        items = y if isinstance(y, list) else (y.get("media") or [])
        return [it for it in items if isinstance(it, dict) and it.get("id")]

    def lb_events(self, pid):
        """The current person's rating, favourite and note per item, from lightbox/events-*.jsonl (the latest counts)."""
        out = {}
        for f in sorted((self.project_dir(pid) / "lightbox").glob("events-*.jsonl")):
            for line in f.read_text(encoding="utf-8").splitlines():
                try:
                    e = json.loads(line) if line.strip() else None
                except json.JSONDecodeError:
                    e = None
                if not e or e.get("by") != self.user or e.get("type") not in LB_EVENT_TYPES:
                    continue
                s = out.setdefault(str(e.get("item")), {})
                if e["type"] == "rate":
                    s["rating"] = e.get("value") or 0
                elif e["type"] == "favourite":
                    s["favourite"] = bool(e.get("value"))
                else:
                    s["note"] = e.get("text", "")
        return out

    def item(self, pid, it, state=None):
        """One media item as the page shows it. Durations and sizes come from media.yaml and the file's entry, never
        from reading the file."""
        iid, kind = str(it["id"]), str(it.get("kind") or "video")
        f, loc = self.locate(pid, it.get("file")), self.locate(pid, it.get("local"))
        try:
            size = f.stat().st_size if f else it.get("size")
        except OSError:
            size = it.get("size")
        steps = []
        ing = it.get("ingest") or {}
        for name in [s for s in INGEST_STEPS if s in ing] + [s for s in ing if s not in INGEST_STEPS]:
            s = ing[name] if isinstance(ing[name], dict) else {"status": ing[name]}
            st = str(s.get("status") or "waiting")
            steps.append({"step": name, "status": st if st in STEP_STATES else "waiting", "file": s.get("file") or "",
                          "found": bool(self.locate(pid, s.get("file"))) if s.get("file") else None,
                          "note": s.get("note") or "", "time": str(s.get("time") or "")})
        if loc:
            play = "local"
        elif f and (kind == "photo" or (size or 0) <= PLAY_LIMIT):
            play = "file"
        elif kind == "video" and self.preview_of(pid, iid):
            play = "preview"
        elif it.get("drive_id"):
            play = "drive"
        else:
            play = None
        has_poster = bool(self.locate(pid, it["poster"])) if it.get("poster") else bool(loc or f)
        known = {"id", "kind", "file", "title", "recorded", "duration", "drive_id", "local", "poster", "poster_at", "ingest", "size", "note", "width", "height"}
        return {"id": iid, "kind": kind, "title": it.get("title") or Path(str(it.get("file") or iid)).stem,
                "recorded": str(it.get("recorded") or ""), "duration": it.get("duration"), "width": it.get("width"), "height": it.get("height"),
                "file": str(it.get("file") or ""), "found": bool(f), "size": size, "local": str(it.get("local") or ""), "local_found": bool(loc),
                "drive_id": str(it.get("drive_id") or ""), "play": play, "about": it.get("note") or "",
                "poster": f"/lb/{pid}/{iid}/poster" if has_poster else "", "ingest": steps,
                "incoming": any(s["status"] != "done" for s in steps), "failed": any(s["status"] == "failed" for s in steps),
                "extra": {k: v for k, v in it.items() if k not in known and isinstance(v, (str, int, float))},
                **({"rating": 0, "favourite": False, "note": ""} | (state or {}))}

    @staticmethod
    def preview_of(pid, iid):
        """A video's low-resolution preview, made by publish.py --lightbox into the cache (story 4.3): what plays here of
        a video too large for the drive, the same file the view mode streams from R2."""
        f = CACHE / "review" / pid / "lightbox" / f"{iid}.mp4"
        return f if re.match(r"^[\w.-]{1,100}$", iid) and f.is_file() else None

    def find_item(self, pid, iid):
        return next((it for it in self.catalogue(pid) if str(it["id"]) == iid), None)

    def poster_of(self, pid, it):
        """The lightbox poster: from poster: (a still or a local video, at poster_at), else the local copy, else one
        frame of the file. When poster: is named but not on this computer, no poster: the drive is not read instead."""
        at = float(it.get("poster_at") or 0)
        if it.get("poster"):
            src = self.locate(pid, it["poster"])
        else:
            src = self.locate(pid, it.get("local")) or self.locate(pid, it.get("file"))
            d = float(it.get("duration") or 0)
            at = at or (min(30.0, d * 0.02) if d else 1.0)
        if not src:
            return None
        key = hashlib.sha1(f"{src}|{at}".encode("utf-8")).hexdigest()[:10]
        return still(src, CACHE / "lightbox" / pid / f"{it['id']}-{key}.jpg", at)

    def delivery_raw(self, pid):
        y = read_yaml(self.project_dir(pid) / "lightbox" / "delivery.yaml")
        items = y if isinstance(y, list) else (y.get("deliveries") or [])
        return [d for d in items if isinstance(d, dict)]

    def delivery_approvals(self, pid, fid):
        """{version: {by, time}} for a film's versions that delivery.yaml records as approved by a person."""
        out = {}
        for d in self.delivery_raw(pid):
            if str(d.get("film") or "") == fid and str(d.get("version") or "").isdigit() and d.get("approved_by") \
                    and str(d.get("status")) in ("approved", "delivered"):
                out[int(d["version"])] = {"by": d["approved_by"], "time": str(d.get("approved_at") or "")}
        return out

    def deliveries(self, pid, films):
        """The project's deliveries. A film whose latest version the person approved in the studio counts as approved."""
        out = []
        for i, d in enumerate(self.delivery_raw(pid)):
            st = str(d.get("status") or "to make")
            st = st if st in DELIVERY_STATES else "to make"
            fm = films.get(str(d.get("film") or ""))
            version = d.get("version")
            from_review = False
            if fm and st in ("to make", "to approve") and fm.get("queue") == "done" and isinstance(fm.get("latest"), int):
                st, version, from_review = "approved", fm["latest"], True
            f = self.locate(pid, d.get("file"))
            out.append({"id": str(d.get("id") or i), "title": d.get("title") or d.get("film") or d.get("media") or "",
                        "film": str(d.get("film") or ""), "film_title": fm["title"] if fm else "", "version": version,
                        "media": d.get("media") or "", "channel": d.get("channel") or "", "format": d.get("format") or "",
                        "status": st, "from_review": from_review, "file": str(d.get("file") or ""), "found": bool(f),
                        "drive_id": str(d.get("drive_id") or ""), "link": str(d.get("link") or ""),
                        "approved_by": d.get("approved_by") or "", "approved_at": str(d.get("approved_at") or ""),
                        "delivered_at": str(d.get("delivered_at") or ""), "source": d.get("source") or "", "note": d.get("note") or ""})
        return out

    def brief(self, pid):
        """The media brief: brief/media-brief.md (the media-brief skill; 01-brief/ in a Heim not yet moved), else A-Product-Brief/00-mediabrief.md
        (older projects), else the first file in brief/; its summary is the first paragraph of a section named
        Kort, Summary, Sammanfattning, Syfte or Purpose, else the first paragraph."""
        d = self.project_dir(pid)
        f = d / "brief" / "media-brief.md"
        if not f.exists():
            f = d / "01-brief" / "media-brief.md"
        if not f.exists():
            f = d / "A-Product-Brief" / "00-mediabrief.md"
        if not f.exists():
            f = next(iter(sorted((d / "brief").glob("*.md"))), None) if (d / "brief").is_dir() else None
        if not f:
            return None
        text = re.sub(r"<!--.*?-->", "", f.read_text(encoding="utf-8"), flags=re.S)
        text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
        m = re.search(r"^##\s+" + BRIEF_SECTIONS + r"\b.*?\n(.*?)(?=^#|\Z)", text, re.M | re.S | re.I)
        body = m.group(2) if m else re.sub(r"^#\s.*$", "", text, count=1, flags=re.M)
        para = next((p.strip() for p in re.split(r"\n\s*\n", body) if p.strip() and not p.strip().startswith("#")), "")
        return {"file": str(f.relative_to(d)).replace("\\", "/"), "title": first_heading(f), "summary": " ".join(para.split())}

    def project_stamp(self, pid):
        d = self.project_dir(pid)
        parts = [f.stat().st_mtime for f in (d / "lightbox").glob("*") if f.is_file()] if (d / "lightbox").is_dir() else []
        for (p, f), fd in self.film_dirs().items():
            if p == pid:
                parts += [x.stat().st_mtime for x in (fd / "review").glob("*.jsonl")] + [(fd / "film.yaml").stat().st_mtime]
        return str(round(max(parts or [0]), 2)) + "-" + str(len(parts))

    def project(self, pid, full=True):
        films = {f: self.film(p, f, full=False) for (p, f) in self.film_dirs() if p == pid}
        state = self.lb_events(pid) if full else {}
        items = [self.item(pid, it, state.get(str(it["id"]))) for it in self.catalogue(pid)]
        dels = self.deliveries(pid, films)
        counts = {"media": len(items), "video": sum(i["kind"] == "video" for i in items), "photo": sum(i["kind"] == "photo" for i in items),
                  "incoming": sum(i["incoming"] for i in items), "failed": sum(i["failed"] for i in items), "films": len(films),
                  **{s: sum(d["status"] == s for d in dels) for s in DELIVERY_STATES}, "deliveries": len(dels)}
        # the queue's first step that is not done: ingest, then the films, then the deliveries
        fl = list(films.values())
        if counts["failed"]:
            status = {"key": "failed", "n": counts["failed"]}
        elif counts["incoming"]:
            status = {"key": "incoming", "n": counts["incoming"]}
        elif any(f["queue"] == "to-process" for f in fl):
            f = next(f for f in fl if f["queue"] == "to-process"); status = {"key": "film_make", "n": f["latest"] + 1 if isinstance(f["latest"], int) else 1, "film": f["title"]}
        elif any(f["queue"] == "to-approve" for f in fl):
            f = next(f for f in fl if f["queue"] == "to-approve"); status = {"key": "film_review", "n": f["latest"], "film": f["title"]}
        elif counts["to make"]:
            status = {"key": "to_make", "n": counts["to make"]}
        elif counts["to approve"]:
            status = {"key": "to_approve", "n": counts["to approve"]}
        elif counts["approved"]:
            status = {"key": "to_deliver", "n": counts["approved"]}
        elif dels:
            status = {"key": "delivered", "n": len(dels)}
        else:
            status = {"key": "ready", "n": len(items)}
        poster = next((i["poster"] for i in items if i["poster"]), "") or next((f["poster"] for f in fl if f["poster"]), "")
        out = {"id": pid, "name": self.project_name(pid), "date": self.project_date(pid), "poster": poster, "status": status, "counts": counts}
        if not full:
            return out
        return {**out, "brief": self.brief(pid), "media": items, "deliveries": dels, "films": fl, "stamp": self.project_stamp(pid),
                "media_root": str(self.media or ""), "media_dir": str(self.media / "projects" / pid) if self.media else "",
                "play_limit": PLAY_LIMIT, "user": self.user}

    def production(self, pid, delivery=None, film=None):
        """A production the Post button posts (story 4.5): a delivery, or a film no delivery names; None when not here.
        Finished means approved: a delivery approved or delivered, a film whose latest version the person approved.
        A film a delivery names is that delivery, so the same production is one post whichever page it is posted from."""
        if film and not delivery:
            delivery = next((str(d.get("id") or i) for i, d in enumerate(self.delivery_raw(pid)) if str(d.get("film") or "") == film), None)
        if delivery:
            films = {f: self.film(p, f, full=False) for (p, f) in self.film_dirs() if p == pid}
            d = next((x for x in self.deliveries(pid, films) if x["id"] == str(delivery)), None)
            if not d:
                return None
            raw = next((x for i, x in enumerate(self.delivery_raw(pid)) if str(x.get("id") or i) == d["id"]), {})
            return {"key": f"{pid}/{d['id']}", "title": d["title"], "film": d["film"], "version": d["version"] or "",
                    "file": d["file"], "drive_id": d["drive_id"], "campaign": str(raw.get("campaign") or ""),
                    "finished": d["status"] in ("approved", "delivered")}
        if film and self.film_dir(pid, film):
            f = self.film(pid, film, full=False)
            return {"key": f"{pid}/{film}", "title": f["title"], "film": film, "version": f["latest"] or "", "file": "",
                    "drive_id": "", "campaign": "", "finished": f["queue"] == "done" or f["latest"] == "final"}
        return None

    def add_lb_event(self, pid, e: dict):
        e = {"time": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "by": self.user, **e}
        f = self.project_dir(pid) / "lightbox" / f"events-{self.user}.jsonl"
        f.parent.mkdir(exist_ok=True)
        with LOCK, open(f, "a", encoding="utf-8") as h:
            h.write(json.dumps(e, ensure_ascii=False) + "\n")
        return e


# ---------- the HTTP server ----------

def read_json(p: Path):
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError) as e:
        print(f"Could not read {p}: {e}", flush=True)
        return {}


def languages():
    """Every language file in static/lang/ and in the customization's texts/, with the name it gives itself: adding a
    file adds a choice."""
    out = {}
    for f in sorted((STATIC / "lang").glob("*.json")) + sorted((CUSTOM / "texts").glob("*.json")):
        out.setdefault(f.stem, read_json(f).get("_name") or f.stem)
    return [{"code": c, "name": n} for c, n in out.items()]


def words(code: str):
    """The page's words: static/lang/<code>.json, with the customization's texts/<code>.json over it."""
    own = CUSTOM / "texts" / f"{code}.json"
    base = STATIC / "lang" / f"{code}.json"
    return {**(read_json(base) if base.is_file() else read_json(STATIC / "lang" / "en.json")),
            **(read_json(own) if own.is_file() else {})}


def load_customization():
    """settings.yaml and the plugins. No folder is the normal case: the studio runs as it is."""
    global SETTINGS
    s = read_yaml(CUSTOM / "settings.yaml") if (CUSTOM / "settings.yaml").exists() else {}
    SETTINGS = s if isinstance(s, dict) else {}
    for d in sorted(p for p in (CUSTOM / "plugins").iterdir() if p.is_dir()) if (CUSTOM / "plugins").is_dir() else []:
        meta = read_yaml(d / "plugin.yaml") if (d / "plugin.yaml").exists() else None
        if not isinstance(meta, dict) or str(meta.get("slot") or "project-tab") != "project-tab":
            print(f"Plugin {d.name}: needs plugin.yaml with slot: project-tab; left out", flush=True)
            continue
        mod = None
        if meta.get("server"):
            import importlib.util
            spec = importlib.util.spec_from_file_location(f"studio_plugin_{d.name.replace('-', '_')}", d / str(meta["server"]))
            try:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
            except Exception as e:   # a broken plugin never stops the studio
                print(f"Plugin {d.name}: {meta['server']} did not load ({e}); its page part still runs", flush=True)
                mod = None
        PLUGINS[d.name] = {"name": d.name, "title": str(meta.get("title") or d.name), "slot": "project-tab",
                           "script": str(meta.get("script") or ""), "module": mod}


def heim_texts(code: str):
    """Only the Heim's own words, texts/<code>.json in the customization (story 5.11), for the new front end, which
    has the studio's words in the glass's language files and lays these over them."""
    own = CUSTOM / "texts" / f"{code}.json"
    return read_json(own) if own.is_file() else {}


def web_file(rel: str):
    """A file of the built front end, never one outside web/."""
    base = WEB.resolve()
    p = (base / rel).resolve()
    return p if base in p.parents and p.is_file() else None


def static_file(rel: str):
    """A page file: the customization's fork in static/ when it has one (it no longer updates; heim-sync says so at every
    run), else the studio's own. Never a file outside the two folders."""
    for base in (CUSTOM / "static", STATIC):
        p = (base / rel).resolve()
        if base.resolve() in p.parents and p.is_file():
            return p
    return None


def tabs():
    """The project tabs that are on, in order: settings' tabs (some of the four), then a tab per plugin."""
    want = [t for t in (SETTINGS.get("tabs") or TABS) if t in TABS] or list(TABS)
    return want + [f"plugin:{n}" for n in PLUGINS]


def make_handler(heim: Heim):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype="application/json; charset=utf-8", cache="no-store"):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False).encode("utf-8")
            elif isinstance(body, str):
                body = body.encode("utf-8")
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache); self.end_headers(); self.wfile.write(body)

        def file(self, p: Path, cache="no-cache"):
            if not p or not p.is_file():
                return self.send(404, {"error": "not found"})
            mtime = int(p.stat().st_mtime)
            since = self.headers.get("If-Modified-Since")
            if since and not self.headers.get("Range"):
                try:
                    if int(email.utils.parsedate_to_datetime(since).timestamp()) >= mtime:
                        self.send_response(304); self.end_headers(); return
                except (TypeError, ValueError):
                    pass
            ctype = "video/mp4" if p.suffix.lower() in VIDEO else mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/json", "application/javascript"):
                ctype += "; charset=utf-8"
            size = p.stat().st_size
            rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
            if rng:   # a piece of the file: a long film is scrubbed without reading all of it
                a = int(rng.group(1)) if rng.group(1) else max(0, size - int(rng.group(2) or 0))
                b = min(int(rng.group(2)) if rng.group(1) and rng.group(2) else size - 1, a + 4_000_000, size - 1)
                with open(p, "rb") as h:
                    h.seek(a); body = h.read(b - a + 1)
                self.send_response(206); self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}"); self.send_header("Content-Length", str(len(body)))
                self.end_headers(); self.wfile.write(body); return
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(size)); self.send_header("Cache-Control", cache)
            self.send_header("Last-Modified", email.utils.formatdate(mtime, usegmt=True)); self.end_headers()
            with open(p, "rb") as h:
                while chunk := h.read(1 << 20):
                    self.wfile.write(chunk)

        def electron(self):
            return "Electron/" in (self.headers.get("User-Agent") or "")

        def version_file(self, pid, fid, n):
            d = heim.film_dir(pid, fid)
            if not d:
                return None
            film = read_yaml(d / "film.yaml")
            key = "final" if n == "final" else int(n) if n.isdigit() else None
            return heim.version_files(d, film, str(film.get("name") or fid)).get(key)

        def do_GET(self):
            try:
                self.get()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass

        def get(self):
            u = urlparse(self.path); path = unquote(u.path)
            if path in ("/", "/index.html") and web_file("viska-studio.html"):
                return self.file(web_file("viska-studio.html"))
            if path == "/favicon.svg" and web_file("favicon.svg"):
                return self.file(web_file("favicon.svg"))
            if path.startswith("/assets/") and WEB.is_dir():
                return self.file(web_file(path[1:]), cache="public, max-age=31536000, immutable")
            if path in ("/", "/index.html", "/classic", "/classic/"):
                return self.file(static_file("index.html"))
            m = re.match(r"^/api/texts/([a-z]{2,3}(?:-[A-Za-z]+)?)$", path)
            if m:
                return self.send(200, heim_texts(m.group(1)))
            if path.startswith("/static/"):
                return self.file(static_file(path[8:]))
            m = re.match(r"^/lang/([a-z]{2,3}(?:-[A-Za-z]+)?)\.json$", path)
            if m:   # the page's words, with the customization's texts over them
                return self.send(200, words(m.group(1)))
            if path.startswith("/custom/"):   # theme.css and the files under assets/, from the customization only
                if not CUSTOM.is_dir():
                    return self.send(200, "", "text/css") if path == "/custom/theme.css" else self.send(404, {"error": "not found"})
                root = CUSTOM.resolve()
                p = (root / path[8:]).resolve()
                inside = root in p.parents and (p == root / "theme.css" or p.relative_to(root).parts[0] == "assets")
                return self.file(p if inside else None)
            m = re.match(r"^/plugins/([^/]+)/(.+)$", path)
            if m and m.group(1) in PLUGINS:   # a plugin's page files
                base = (CUSTOM / "plugins" / m.group(1)).resolve()
                p = (base / m.group(2)).resolve()
                ok = base in p.parents and p.suffix in (".js", ".css", ".json", ".svg", ".png", ".jpg", ".webp")
                return self.file(p if ok else None)
            m = re.match(r"^/api/plugins/([^/]+)/([^/]+)(/.*)?$", path)
            if m:
                return self.plugin_call("GET", *m.groups(), query=parse_qs(u.query), body=None)
            if path == "/tokens.css":
                t = heim.root / "brand" / "design-system" / "tokens.css"
                return self.file(t) if t.exists() else self.send(200, "", "text/css")
            if path == "/api/heim":
                # The Heim menu leads back to this Heim in the glass, whose address for a Heim is its repo's name.
                custom = [f for f in CUSTOM.rglob("*") if f.is_file()] if CUSTOM.is_dir() else []
                return self.send(200, {"name": heim.meta.get("name") or heim.root.name, "user": heim.user, "lang": heim.lang,
                                       "glass": GLASS, "heim_id": heim.root.name, "langs": languages(),
                                       "people": heim.people(), "app_name": str(SETTINGS.get("name") or ""),
                                       "logo": f"/custom/{SETTINGS['logo']}" if SETTINGS.get("logo") else "",
                                       "theme": (CUSTOM / "theme.css").is_file(), "tabs": tabs(),
                                       "plugins": [{"name": p["name"], "title": p["title"], "slot": p["slot"],
                                                    "script": f"/plugins/{p['name']}/{p['script']}" if p["script"] else ""}
                                                   for p in PLUGINS.values()],
                                       "app": max(int(f.stat().st_mtime) for f in [*STATIC.rglob("*"), *custom] if f.is_file())})
            if path == "/api/films":
                return self.send(200, [heim.film(p, f, full=False) for (p, f) in heim.film_dirs()])
            if path == "/api/projects":
                return self.send(200, [heim.project(p, full=False) for p in heim.project_ids()])
            m = re.match(r"^/api/projects/([^/]+)/post$", path)
            if m:
                return self.post_options(m.group(1), parse_qs(u.query))
            m = re.match(r"^/api/projects/([^/]+)(/stamp|/brief)?$", path)
            if m:
                pid, sub = m.groups()
                if pid not in heim.project_ids():
                    return self.send(404, {"error": "no such project"})
                if sub == "/stamp":
                    return self.send(200, {"stamp": heim.project_stamp(pid)})
                if sub == "/brief":
                    b = heim.brief(pid)
                    if not b:
                        return self.send(404, {"error": "no media brief"})
                    return self.send(200, {"file": b["file"], "text": (heim.project_dir(pid) / b["file"]).read_text(encoding="utf-8")})
                return self.send(200, heim.project(pid))
            m = re.match(r"^/lb/([^/]+)/([^/]+)/(poster|media)$", path)
            if m:
                pid, iid, kind = m.groups()
                it = heim.find_item(pid, iid) if pid in heim.project_ids() else None
                if not it:
                    return self.send(404, {"error": "no such item"})
                if kind == "poster":
                    return self.file(heim.poster_of(pid, it), cache="max-age=86400")
                rec = heim.item(pid, it)
                if rec["play"] == "local":
                    f = heim.locate(pid, it.get("local"))
                elif rec["play"] == "file":
                    f = heim.locate(pid, it.get("file"))
                elif rec["play"] == "preview":
                    f = heim.preview_of(pid, iid)
                else:
                    return self.send(404, {"error": "too large to play from the media folder; use Drive's player or a local copy"})
                if self.electron() and f.suffix.lower() in VIDEO:
                    f = listen(f, CACHE / "listen" / "lightbox" / pid / (iid + ".listen.mp4"))
                return self.file(f)
            m = re.match(r"^/api/films/([^/]+)/([^/]+)(/stamp|/doc/([^/]+))?$", path)
            if m:
                pid, fid, sub, doc = m.groups()
                d = heim.film_dir(pid, fid)
                if not d:
                    return self.send(404, {"error": "no such film"})
                if sub == "/stamp":
                    return self.send(200, {"stamp": heim.stamp(d)})
                if doc:
                    f = d / doc
                    if f.suffix != ".md" or f.parent != d or not f.is_file():
                        return self.send(404, {"error": "no such document"})
                    return self.send(200, {"file": doc, "text": f.read_text(encoding="utf-8")})
                rec = heim.film(pid, fid)
                if self.electron() and rec["latest"] is not None:   # the sound copy for the latest version, before it is played
                    f = self.version_file(pid, fid, str(rec["latest"]))
                    if f:
                        background(listen, f, CACHE / "listen" / pid / fid / (f.stem + ".listen.mp4"))
                return self.send(200, rec)
            m = re.match(r"^/(media|poster)/([^/]+)/([^/]+)/([^/]+)$", path)
            if m:
                kind, pid, fid, n = m.groups()
                f = self.version_file(pid, fid, n)
                if not f:
                    return self.send(404, {"error": "no such version on this computer"})
                if kind == "poster":
                    return self.file(poster(f, CACHE / "posters" / pid / fid / (f.stem + ".jpg")), cache="no-cache")
                if self.electron():
                    f = listen(f, CACHE / "listen" / pid / fid / (f.stem + ".listen.mp4"))
                return self.file(f)
            self.send(404, {"error": "unknown address"})

        def plugin_call(self, method, name, pid, rest, query, body):
            """A plugin's server part: plugin.py's handle(heim, pid, rest, method, query, body) -> (code, body[, ctype])."""
            plug = PLUGINS.get(name)
            if not plug or not plug["module"] or not hasattr(plug["module"], "handle"):
                return self.send(404, {"error": "no such plugin call"})
            if pid not in heim.project_ids():
                return self.send(404, {"error": "no such project"})
            try:
                res = plug["module"].handle(heim, pid, rest or "/", method, query, body)
            except Exception as e:   # a plugin's error is its own; the studio goes on
                return self.send(500, {"error": f"plugin {name}: {e}"})
            return self.send(*res)

        def do_POST(self):
            m = re.match(r"^/api/plugins/([^/]+)/([^/]+)(/.*)?$", unquote(urlparse(self.path).path))
            if m:
                try:
                    body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                except json.JSONDecodeError:
                    return self.send(400, {"error": "not json"})
                return self.plugin_call("POST", *m.groups(), query={}, body=body)
            m = re.match(r"^/api/projects/([^/]+)/events$", unquote(urlparse(self.path).path))
            if m:
                return self.post_lightbox(m.group(1))
            m = re.match(r"^/api/projects/([^/]+)/post$", unquote(urlparse(self.path).path))
            if m:
                return self.post_click(m.group(1))
            m = re.match(r"^/api/films/([^/]+)/([^/]+)/events$", unquote(urlparse(self.path).path))
            if not m:
                return self.send(404, {"error": "unknown address"})
            d = heim.film_dir(*m.groups())
            if not d:
                return self.send(404, {"error": "no such film"})
            try:
                e = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            except json.JSONDecodeError:
                return self.send(400, {"error": "not json"})
            t = e.get("type")
            if t not in EVENT_TYPES:
                return self.send(400, {"error": "type must be one of " + ", ".join(EVENT_TYPES)})
            if t in ("feedback", "approve", "make") and e.get("version") in (None, ""):
                return self.send(400, {"error": "version is required"})
            if t == "ask" and not str(e.get("text") or "").strip():
                return self.send(400, {"error": "text is required"})
            keep = {"type", "version", "text", "value", "feedback", "context", "at"}
            return self.send(200, heim.add_event(d, {k: v for k, v in e.items() if k in keep}))

        def post_options(self, pid, query):
            """What the Post dialog offers for one production (story 4.5): the accounts, the posts made, or why none."""
            prod = heim.production(pid, (query.get("delivery") or [None])[0], (query.get("film") or [None])[0])                 if pid in heim.project_ids() else None
            if not prod:
                return self.send(404, {"error": "no such production"})
            o = post.options(heim.root, heim.project_dir(pid), prod["key"], RAVENS_HEIM)
            return self.send(200, {**o, "finished": prod["finished"]})

        def post_click(self, pid):
            """The Post click: the person's approval of that post, on that account, at that time (story 4.5)."""
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            except json.JSONDecodeError:
                return self.send(400, {"error": "not json"})
            prod = heim.production(pid, body.get("delivery"), body.get("film")) if pid in heim.project_ids() else None
            if not prod:
                return self.send(404, {"error": "no such production"})
            try:
                with LOCK:
                    out = post.approve(studio_root=heim.root, project_dir=heim.project_dir(pid), production=prod["key"],
                                       prod=prod, body=body, user=heim.user, ravens_heim=RAVENS_HEIM)
            except post.PostError as e:
                return self.send(e.status, {"error": str(e)})
            return self.send(200, out)

        def post_lightbox(self, pid):
            """The person's rating (value 0-5), favourite (value true/false) or note (text) on a lightbox item."""
            if pid not in heim.project_ids():
                return self.send(404, {"error": "no such project"})
            try:
                e = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            except json.JSONDecodeError:
                return self.send(400, {"error": "not json"})
            t, iid = e.get("type"), str(e.get("item") or "")
            if t not in LB_EVENT_TYPES:
                return self.send(400, {"error": "type must be one of " + ", ".join(LB_EVENT_TYPES)})
            if not heim.find_item(pid, iid):
                return self.send(400, {"error": "no such item in lightbox/media.yaml"})
            if t == "rate":
                if not isinstance(e.get("value"), int) or not 0 <= e["value"] <= 5:
                    return self.send(400, {"error": "value must be 0 to 5"})
                ev = {"type": t, "item": iid, "value": e["value"]}
            elif t == "favourite":
                ev = {"type": t, "item": iid, "value": bool(e.get("value"))}
            else:
                ev = {"type": t, "item": iid, "text": str(e.get("text") or "")}
            return self.send(200, heim.add_lb_event(pid, ev))
    return H


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--heim", type=Path, help="the Heim folder (default: the nearest heim.yaml at or above this folder)")
    ap.add_argument("--renders", type=Path, action="append", default=[], help="a folder with rendered versions (may be repeated)")
    ap.add_argument("--media", type=Path, help="the media folder (a cloud drive folder); a project's media lie in <media>/projects/<project>/")
    ap.add_argument("--port", type=int, help="default 8790")
    ap.add_argument("--lang", help="the language of the page (a file in static/lang/)")
    ap.add_argument("--user", help="who is reviewing (default: user: in ~/.heimai/me.md)")
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--glass", help="the glass's address, for the Heim menu that leads back (open-glass story 3.11); "
                                     "default: glass: in settings.yaml, then glass_url: in ~/.heimai/me.md, then https://heim.heimai.org")
    ap.add_argument("--custom", type=Path, help="the customization folder (default: agents/heim/customizations/apps/viska-studio/)")
    ap.add_argument("--ravens-heim", help="the owner's Heim with the ravens' instructions, for the Post button (story 4.5); default: "
                                          "this Heim when it has them, then ravens_heim: in settings.yaml, then in ~/.heimai/me.md")
    a = ap.parse_args()
    global GLASS, CUSTOM, PLAY_LIMIT, RAVENS_HEIM
    if a.custom:
        CUSTOM = a.custom.expanduser().resolve()
    load_customization()
    post.SETTINGS = SETTINGS
    RAVENS_HEIM = post.ravens_heim_setting(a.ravens_heim)
    # the command line wins over settings.yaml, which wins over the studio's own defaults
    GLASS = str(a.glass or SETTINGS.get("glass") or me().get("glass_url") or DEFAULT_GLASS).rstrip("/")
    a.port = a.port or int(SETTINGS.get("port") or 8790)
    if not a.media and SETTINGS.get("media"):
        a.media = Path(str(SETTINGS["media"]))
    if not a.renders:
        a.renders = [Path(str(r)) for r in SETTINGS.get("renders") or []]
    if SETTINGS.get("play_limit_mb"):
        PLAY_LIMIT = int(SETTINGS["play_limit_mb"]) * 1024 * 1024
    root = (a.heim or find_heim(Path.cwd()) or Path()).resolve()
    if not floor_file(root):
        sys.exit(f"No .heimai/heimai.yaml or heim.yaml in {root}. Give the Heim with --heim <folder>.")
    media = a.media.expanduser() if a.media else None
    if media and not media.is_dir():
        sys.exit(f"No media folder at {media}. Give the folder with --media <folder>, or leave it out.")
    heim = Heim(root, [p.expanduser().resolve() for p in a.renders], a.user or me().get("user") or "unknown", a.lang, media)
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(heim))
    except OSError:
        sys.exit(f"Port {a.port} is busy: Viska Studio may already be running. Open http://127.0.0.1:{a.port}")
    url = f"http://127.0.0.1:{a.port}"
    print(f"Viska Studio: {url}  ({heim.user}, {len(heim.project_ids())} projects and {len(heim.film_dirs())} films in {root}, "
          f"media in {media or 'no folder given'}, page in {heim.lang}"
          + (f"; customized from {CUSTOM}" if CUSTOM.is_dir() else "")
          + (f", plugins {', '.join(PLUGINS)}" if PLUGINS else "") + ")", flush=True)
    if not a.no_open:
        import webbrowser; webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
