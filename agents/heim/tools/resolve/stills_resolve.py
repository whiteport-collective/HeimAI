"""Puts a recording's camera JPEGs on a stills timeline in the project's Resolve project, with a measured white
balance per image as a CDL slope on node 1: for a quick delivery when only JPEGs exist. Photos are otherwise developed
from RAW (skills/media-catalog); render the timeline with render_stills.py.

    python stills_resolve.py "<media>/projects/<project>" <recording> --files <stem>,<stem>,... [--strength 0.3] [--fps 25]

The JPEGs (and a RAW with the same name, in a bin of its own) go into the bin <recording>/photo; the timeline
"<recording> photo" takes the first image's size. The measure: grey world on the mid-tones in linear light, at
--strength (0.3 gave warm but natural skin; 0.4 turned greyish and 0.6 cold), the brightness kept. Fine-tune in Color.
Descriptions and keywords from contents.csv become metadata; favourites turn green. Needs numpy and Pillow.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def slope(jpg: Path, strength: float):
    import numpy as np
    from PIL import Image
    im = Image.open(jpg)
    im.draft("RGB", (1500, 1000))
    x = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    lin = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    lum = lin.mean(axis=2)
    means = lin[(lum > 0.02) & (lum < 0.8)].mean(axis=0)
    g = (means.mean() / means) ** strength
    w = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    g *= (means @ w) / ((means * g) @ w)
    return g ** (1 / 2.2)


def add(mp, folder, paths):
    have = {c.GetClipProperty("File Path"): c for c in folder.GetClipList() or []}
    new = [str(p) for p in paths if str(p) not in have]
    mp.SetCurrentFolder(folder)
    if new:
        mp.ImportMedia(new)
    return {c.GetClipProperty("File Path"): c for c in folder.GetClipList() or []}


def find(rec: Path, stem: str, exts) -> Path | None:
    return next((p for p in sorted((rec / "original").glob(f"*/{stem}.*")) if p.suffix.lower() in exts and common.is_original(p)), None)


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("recording")
    ap.add_argument("--files", required=True, help="the images' file names without extension, comma separated")
    ap.add_argument("--strength", type=float, default=0.3)
    ap.add_argument("--fps", default="25", help="frame rate of a new project (from the client's settings)")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    from PIL import Image
    import numpy as np
    rec = a.project / a.recording
    if not (rec / "original").is_dir():
        print(f"no recording with an original/ folder: {rec}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    stems = [s.strip() for s in a.files.split(",") if s.strip()]
    jpgs = [p for p in (find(rec, s, {".jpg", ".jpeg"}) for s in stems) if p]
    raws = [p for p in (find(rec, s, common.RAW_EXT) for s in stems) if p]
    missing = set(stems) - {p.stem for p in jpgs}
    if missing:
        print(f"no JPEG for: {', '.join(sorted(missing))}", file=sys.stderr)
    if not jpgs:
        raise SystemExit(common.EXIT_ARGS)
    w, h = Image.open(jpgs[0]).size
    resolve = common.connect(start=a.start)
    project = common.open_project(resolve, a.project.name, create=True)
    if project.GetTimelineCount() == 0:
        project.SetSetting("timelineFrameRate", a.fps)
    mp = project.GetMediaPool()
    cat = common.catalog(rec)
    b = common.subfolder(mp, mp.GetRootFolder(), a.recording)
    if raws:
        add(mp, common.subfolder(mp, b, "raw"), raws)
    clips = add(mp, common.subfolder(mp, b, "photo"), jpgs)
    for path, clip in clips.items():
        r = cat.get(Path(path).name)
        if r:
            clip.SetMetadata({"Description": r["description"][:250], "Keywords": r["keywords"].replace(";", ", ")})
            if common.is_favorite(r):
                clip.SetClipColor("Green")
    tl_name = f"{a.recording} photo"
    tl = common.find_timeline(project, tl_name)
    if not tl:
        mp.SetCurrentFolder(b)
        tl = mp.CreateTimelineFromClips(tl_name, [clips[str(p)] for p in jpgs if str(p) in clips])
        tl.SetSetting("useCustomSettings", "1")
        tl.SetSetting("timelineResolutionWidth", str(w))
        tl.SetSetting("timelineResolutionHeight", str(h))
    project.SetCurrentTimeline(tl)
    resolve.OpenPage("color")
    items = tl.GetItemListInTrack("video", 1) or []
    for it in items:
        jpg = Path(it.GetMediaPoolItem().GetClipProperty("File Path"))
        s = slope(jpg, a.strength)
        ok = it.SetCDL({"NodeIndex": "1", "Slope": " ".join(f"{v:.4f}" for v in s),
                        "Offset": "0 0 0", "Power": "1 1 1", "Saturation": "1"})
        print(f"{jpg.stem}: slope {np.round(s, 3)} {'ok' if ok else 'FAILED'}", flush=True)
    resolve.GetProjectManager().SaveProject()
    print(f"Done: the project {a.project.name}, the timeline {tl_name}, {len(items)} images")


if __name__ == "__main__":
    main()
