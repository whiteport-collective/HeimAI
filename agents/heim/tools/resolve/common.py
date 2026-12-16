"""What every Resolve script shares: the scripting module, the connection, the folders of a media project, the
catalog, and the two hard rules (no camera file is written, nor anything under original/ except the folder beside
a file; no export is overwritten).

    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); import common

A media project is a folder on the client's drive, `<media>/projects/<project>/` (the layout is in
skills/media-ingest/references/storage.md). The Resolve project has the folder's name: one Resolve project per project.
Nothing here imports DaVinciResolveScript at import time, so every script's --help runs without Resolve.
"""
from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

MAC, WIN = sys.platform == "darwin", sys.platform == "win32"

VIDEO_EXT = {".mp4", ".mov", ".mxf", ".mts", ".m2ts", ".braw"}
PHOTO_EXT = {".jpg", ".jpeg", ".heic", ".png", ".tif", ".tiff"}
RAW_EXT = {".rw2", ".dng", ".cr3", ".cr2", ".nef", ".arw", ".raf", ".orf"}

# Exit codes shared by the scripts
EXIT_OK, EXIT_FAIL, EXIT_ARGS, EXIT_NO_RESOLVE, EXIT_REFUSED = 0, 1, 2, 3, 4


class Refused(SystemExit):
    """A write the hard rules do not allow. Exits with EXIT_REFUSED and the reason."""

    def __init__(self, msg: str):
        print(f"refused: {msg}", file=sys.stderr)
        super().__init__(EXIT_REFUSED)


def utf8_stdout() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


# ---------- the hard rules ----------
def glob_escape(s: str) -> str:
    return "".join(f"[{c}]" if c in "*?[]" else c for c in s)


def beside_folder(path: Path) -> bool:
    """True when the path is inside the folder beside a camera file, original/<person>-<camera>/<stem>/..., the only
    place under original/ where work files are made (skills/media-ingest/references/storage.md)."""
    p = Path(path).resolve()
    low = [x.lower() for x in p.parts]
    if "original" not in low:
        return False
    i = len(low) - 1 - low[::-1].index("original")
    rel = p.parts[i + 1:]
    if len(rel) < 3:                                       # the camera folder itself, or a file straight in it
        return False
    cam = Path(*p.parts[:i + 2])
    return any(f.is_file() and f.stem == rel[1] for f in cam.glob(glob_escape(rel[1]) + ".*"))


def guard_write(path: Path) -> Path:
    """Refuses a write under original/, except inside the folder beside a camera file; a camera file is never written.
    Every script calls this before it writes (guardrails/media-files-stand-still.md)."""
    p = Path(path)
    if "original" in (part.lower() for part in p.resolve().parts) and not beside_folder(p):
        raise Refused(f"{p} is under original/ and not in the folder beside a camera file; originals are never written to")
    return p


def free_name(path: Path) -> Path:
    """The path itself when nothing is there, else the next free number: name-02.ext, name-03.ext ...
    An export is never overwritten; a new version gets a new number."""
    p = guard_write(Path(path))
    if not p.exists():
        return p
    n = 2
    while (q := p.with_name(f"{p.stem}-{n:02d}{p.suffix}")).exists():
        n += 1
    return q


# ---------- a media project ----------
def is_original(p: Path) -> bool:
    """A camera original, not a work file (proxy, cleaned version, a preview in the file's own folder)."""
    n = p.name.lower()
    return p.is_file() and ".proxy." not in n and "-cleaned" not in n and ".part" not in n \
        and p.parent.name != p.stem and not p.name.startswith(p.parent.name + ".")


def recordings(project: Path) -> list[Path]:
    """The recordings in a project: folders with an original/ folder, by name (a date first)."""
    return sorted(p for p in project.iterdir() if p.is_dir() and (p / "original").is_dir())


def originals(project: Path, ext=VIDEO_EXT) -> list[Path]:
    """Every original with these extensions in the project's recordings, any camera, any case."""
    return sorted(p for rec in recordings(project) for p in (rec / "original").glob("*/*")
                  if p.suffix.lower() in ext and is_original(p))


def original(project: Path, rec: str, stem: str, source: str | None = None, ext=VIDEO_EXT) -> Path:
    """The original <stem> in recording rec, in camera folder source when given, else in any."""
    base = project / rec / "original"
    for p in sorted((base / source).glob(stem + ".*") if source else base.glob(f"*/{stem}.*")):
        if p.suffix.lower() in ext and is_original(p):
            return p
    sys.exit(f"no original {stem} in {base}")


def recording_of(src: Path) -> Path:
    """The recording folder an original belongs to (the folder above original/)."""
    parts = [x.name.lower() for x in src.parents]
    return src.parents[parts.index("original") + 1]


def clip_dir(src: Path, make: bool = False) -> Path:
    """The folder beside an original, with its name: original/<person>-<camera>/<stem>/, where everything made from the
    file lives (transcript, proxy, LUTs, cleaned version, .drt archive). Defined here only (storage.md is the layout)."""
    d = src.parent / src.stem
    if make:
        guard_write(d / "x")                               # a file inside the folder beside the file is allowed
        d.mkdir(exist_ok=True)
    return d


def proxy_for(src: Path) -> Path | None:
    """The clip's proxy, <stem>.proxy.mov, in the folder beside it."""
    p = clip_dir(src) / f"{src.stem}.proxy.mov"
    return p if p.exists() else None


def measure_source(src: Path) -> Path:
    """The file to measure colour and motion on: the proxy when there is one (faster), else the original."""
    return proxy_for(src) or src


# ---------- the catalog: contents.csv in each recording (media-catalog) ----------
_SYNONYMS = {
    "file": ("file", "filename", "name"), "source": ("source", "camera", "folder"), "kind": ("kind", "type"),
    "taken": ("taken", "time", "date"), "description": ("description",), "keywords": ("keywords", "tags"),
    "technical": ("technical",), "technical_note": ("technical_note", "technical_comment"), "artistic": ("artistic",),
    "artistic_note": ("artistic_note", "artistic_comment"), "rating": ("rating", "stars"),
    "favorite": ("favorite", "favourite"), "proposal": ("proposal", "suggestion"), "reason": ("reason", "why"),
}
YES = {"yes", "y", "true", "1", "x"}
REJECT = {"reject", "remove", "drop"}


def catalog(rec: Path) -> dict[str, dict]:
    """contents.csv as {file name: row}, with the columns storage.md names (a few synonyms are read too)."""
    f = rec / "contents.csv"
    if not f.exists():
        return {}
    out = {}
    with f.open(encoding="utf-8-sig", newline="") as fh:
        for raw in csv.DictReader(fh):
            low = {k.strip().lower(): (v or "").strip() for k, v in raw.items() if k}
            row = {key: next((low[s] for s in syn if s in low), "") for key, syn in _SYNONYMS.items()}
            if row["file"]:
                out[row["file"]] = row
    return out


def is_favorite(row: dict) -> bool:
    return row.get("favorite", "").lower() in YES


def is_rejected(row: dict) -> bool:
    return row.get("proposal", "").lower() in REJECT


def slug(s: str, n: int = 60) -> str:
    s = s.lower().translate(str.maketrans("åäöéüæø", "aaoeuao"))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n]


def probe(src: Path):
    """(width, height, fps, duration) of a video file."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(src)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    a, b = (s["r_frame_rate"].split("/") + ["1"])[:2]
    return int(s["width"]), int(s["height"]), float(a) / float(b or 1), float(j["format"]["duration"])


# ---------- the encoders: the graphics chip when there is one ----------
@lru_cache(None)
def _works(enc: str) -> bool:
    if os.environ.get("HEIM_NO_HW"):
        return False
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1", "-frames:v", "1",
                        "-c:v", enc, "-f", "null", "-"], capture_output=True)
    return r.returncode == 0


def h264(q: int = 23) -> list[str]:
    """H.264 flags for ffmpeg: Apple VideoToolbox, Intel Quick Sync, or the processor. q as libx264's crf.
    HEIM_NO_HW=1 forces the processor."""
    if MAC and _works("h264_videotoolbox"):
        return ["-c:v", "h264_videotoolbox", "-q:v", str(max(1, min(100, round(100 - (q - 10) * 3)))), "-allow_sw", "1",
                "-pix_fmt", "yuv420p"]
    if _works("h264_qsv"):
        return ["-c:v", "h264_qsv", "-global_quality", str(q), "-pix_fmt", "nv12"]
    return ["-c:v", "libx264", "-preset", "medium", "-crf", str(q), "-pix_fmt", "yuv420p"]


# ---------- DaVinci Resolve ----------
def resolve_dirs():
    """(scripting modules, fusionscript library, LUT folder, the program)."""
    if MAC:
        sup = Path("/Library/Application Support/Blackmagic Design/DaVinci Resolve")
        app = Path("/Applications/DaVinci Resolve/DaVinci Resolve.app")
        return sup / "Developer/Scripting/Modules", app / "Contents/Libraries/Fusion/fusionscript.so", sup / "LUT", app
    pd = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Blackmagic Design/DaVinci Resolve/Support"
    pf = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Blackmagic Design/DaVinci Resolve"
    return pd / "Developer/Scripting/Modules", pf / "fusionscript.dll", pd / "LUT", pf / "Resolve.exe"


def resolve_lut_dir() -> Path:
    """Resolve's own LUT folder: SetLUT only takes LUTs inside it, by a path relative to it."""
    return resolve_dirs()[2]


def resolve_env() -> None:
    """Makes `import DaVinciResolveScript` work, without connecting."""
    mods, lib, _, _ = resolve_dirs()
    os.environ.setdefault("RESOLVE_SCRIPT_API", str(mods.parent))
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", str(lib))
    if str(mods) not in sys.path:
        sys.path.append(str(mods))


def resolve_running() -> bool:
    if MAC:
        return subprocess.run(["pgrep", "-x", "Resolve"], capture_output=True).returncode == 0
    return "Resolve.exe" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout


def connect(start: bool = False, wait: int = 60):
    """The Resolve object from the scripting API. Starts Resolve only when start=True, then waits up to three minutes
    for it to answer; otherwise waits up to `wait` seconds for a running one. Needs Resolve Studio and Preferences > System > General > External scripting using: Local."""
    resolve_env()
    try:
        import DaVinciResolveScript as dvr  # noqa: E402
    except ImportError:
        print("DaVinciResolveScript not found: is DaVinci Resolve Studio installed?", file=sys.stderr)
        raise SystemExit(EXIT_NO_RESOLVE)
    if start and not resolve_running():
        app = resolve_dirs()[3]
        subprocess.Popen(["open", "-a", str(app)] if MAC else [str(app)])
        wait = max(wait, 180)                        # a cold start takes a good while (found 2026-12-13)
    for _ in range(max(1, wait // 5)):
        r = dvr.scriptapp("Resolve")
        if r:
            return r
        time.sleep(5)
    print("Resolve does not answer. Is it Resolve Studio, running, with External scripting set to Local?", file=sys.stderr)
    raise SystemExit(EXIT_NO_RESOLVE)


def open_project(resolve, name: str, create: bool = False):
    """Loads the Resolve project with the media project's folder name (creates it when create=True)."""
    pm = resolve.GetProjectManager()
    for _ in range(12):                              # Resolve can answer before its projects can be opened
        p = pm.GetCurrentProject()
        if p and p.GetName() == name:
            return p
        p = pm.LoadProject(name) or (pm.CreateProject(name) if create else None)
        if p:
            return p
        time.sleep(5)
    sys.exit(f"the Resolve project {name} cannot be opened" + ("" if create else " (run import_project.py first)"))


def walk(folder):
    yield folder
    for f in folder.GetSubFolderList() or []:
        yield from walk(f)


def subfolder(mp, parent, name: str):
    return next((f for f in parent.GetSubFolderList() or [] if f.GetName() == name), None) or mp.AddSubFolder(parent, name)


def find_clip(root, name: str | None = None, path: Path | None = None, kind: str | None = None):
    for f in walk(root):
        for c in f.GetClipList() or []:
            if path and os.path.normcase(c.GetClipProperty("File Path") or "") == os.path.normcase(str(path)):
                return c
            if name and c.GetName() == name and (kind is None or c.GetClipProperty("Type") == kind):
                return c
    return None


def find_timeline(project, name: str):
    for i in range(1, project.GetTimelineCount() + 1):
        tl = project.GetTimelineByIndex(i)
        if tl and tl.GetName() == name:
            return tl
    return None


def new_timeline(mp, project, name: str, w: int, h: int, fps: float):
    """An empty timeline with its own size and frame rate, set before anything is added (Resolve 21)."""
    tl = mp.CreateEmptyTimeline(name)
    for k, v in [("useCustomSettings", "1"), ("timelineFrameRate", f"{fps:g}"),
                 ("timelineResolutionWidth", str(w)), ("timelineResolutionHeight", str(h))]:
        tl.SetSetting(k, v)
    project.SetCurrentTimeline(tl)
    return tl


def set_props(item, props: dict) -> bool:
    """TimelineItem properties: the dictionary form (Resolve 21.1) when it exists, else one SetProperty per key."""
    fn = getattr(item, "SetProperties", None)
    if fn:
        try:
            if fn(props):
                return True
        except TypeError:
            pass
    return all(item.SetProperty(k, v) for k, v in props.items())


def lut_rel(project_name: str, cube: Path, *sub: str) -> str:
    """Copies a LUT into Resolve's LUT folder and returns the path SetLUT takes (forward slashes, relative)."""
    master = resolve_lut_dir() / project_name / Path(*sub)
    master.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(cube, master / cube.name)
    return "/".join([project_name, *sub, cube.name])


def render_dir(project_name: str, out: Path | None = None) -> Path:
    """Where renders go first: --out, else the computer's video folder (~/Videos/heim-renders/<project>/). Video is
    rendered locally and reaches the drive only as a finished file (storage.md, Working and sharing)."""
    return out or Path.home() / "Videos" / "heim-renders" / project_name


def render(project, jobs: list[tuple], out_dir: Path, codec=("mp4", "H264"), extra: dict | None = None) -> list[Path]:
    """Renders [(timeline, file stem)] into out_dir, each at its own size. A file that exists gets the next number
    (free_name): an export is never overwritten. Returns the files made."""
    guard_write(out_dir).mkdir(parents=True, exist_ok=True)
    made = []
    for tl, stem in jobs:
        target = free_name(out_dir / f"{stem}.{codec[0]}")
        project.SetCurrentTimeline(tl)
        project.SetCurrentRenderFormatAndCodec(*codec)
        project.SetRenderSettings({"SelectAllFrames": True, "TargetDir": str(out_dir), "CustomName": target.stem,
                                   "FormatWidth": int(tl.GetSetting("timelineResolutionWidth")),
                                   "FormatHeight": int(tl.GetSetting("timelineResolutionHeight")),
                                   "ExportVideo": True, "ExportAudio": True, **(extra or {})})
        made.append((project.AddRenderJob(), target))
    t0 = time.time()
    project.StartRendering([j for j, _ in made])
    while project.IsRenderingInProgress():
        time.sleep(2)
    files = []
    for job, target in made:
        st = project.GetRenderJobStatus(job) or {}
        project.DeleteRenderJob(job)
        if st.get("JobStatus") != "Complete" or not target.exists():
            print(f"  render failed: {target.name}: {st}", file=sys.stderr, flush=True)
            continue
        files.append(target)
    print(f"  rendered in {time.time() - t0:.0f} s: {', '.join(f.name for f in files)}", flush=True)
    return files
