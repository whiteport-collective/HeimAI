"""Puts a media project into DaVinci Resolve Studio with the scripting API, ordered as in the catalog: one Resolve
project per project, named as the project folder.

    python import_project.py "<media>/projects/<project>" [--fps 25] [--res 3840x2160] [--start]

Creates (or opens) the project and, per recording in recording order:
  bin <recording>/ with video, photo (JPEG and others), raw (RW2 and others) and cleaned (<stem>-cleaned.mp4)
Proxies in the folder beside each clip (original/<person>-<camera>/<stem>/<stem>.proxy.mov) are linked. Every clip gets the catalog's
description, keywords and judgement as metadata (Description, Keywords, Comments) from contents.csv; favourites turn
green and those proposed for rejection orange. Timelines: one per recording with its video clips in time order (without
the rejected) and one with every favourite clip. The media are linked where they lie; nothing is copied.
Files already imported are skipped, so it can run again when material is added. --fps and --res are set only on a new
project; take the frame rate from the client's settings (25 in PAL countries).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def existing(folder):
    return {c.GetClipProperty("File Path"): c for c in folder.GetClipList() or []}


def add(mp, folder, paths):
    have = existing(folder)
    new = [str(p) for p in paths if str(p) not in have]
    mp.SetCurrentFolder(folder)
    for i in range(0, len(new), 50):                        # in batches, so one error does not stop everything
        mp.ImportMedia(new[i:i + 50])
    return existing(folder)


def annotate(clips, cat):
    for path, clip in clips.items():
        r = cat.get(Path(path).name)
        if not r:
            continue
        clip.SetMetadata({"Description": r["description"][:250],
                          "Keywords": r["keywords"].replace(";", ", "),
                          "Comments": f"rating {r['rating']} | technical {r['technical']}: {r['technical_note']} | "
                                      f"artistic {r['artistic']}: {r['artistic_note']}"[:500]})
        if common.is_favorite(r):
            clip.SetClipColor("Green")
        elif common.is_rejected(r):
            clip.SetClipColor("Orange")                     # Resolve has no "Red"; Orange, Green, Blue, Yellow are valid


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("--fps", default="25", help="frame rate of a new project (from the client's settings)")
    ap.add_argument("--res", default="3840x2160", help="resolution of a new project")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    if not a.project.is_dir():
        print(f"no such project folder: {a.project}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    resolve = common.connect(start=a.start)
    pm = resolve.GetProjectManager()
    name = a.project.name
    project = common.open_project(resolve, name, create=True)
    w, h = a.res.split("x")
    if project.GetTimelineCount() == 0:                    # the frame rate is set before the first timeline
        project.SetSetting("timelineFrameRate", a.fps)
        project.SetSetting("timelineResolutionWidth", w)
        project.SetSetting("timelineResolutionHeight", h)
    mp = project.GetMediaPool()
    root = mp.GetRootFolder()
    recs = common.recordings(a.project)
    recs.sort(key=lambda r: min((x["taken"] for x in common.catalog(r).values() if x["taken"]), default=r.name))
    favs = []
    for rec in recs:
        cat = common.catalog(rec)
        files = sorted((p for p in (rec / "original").glob("*/*") if common.is_original(p)),
                       key=lambda p: (cat.get(p.name, {}).get("taken", ""), p.name))
        b = common.subfolder(mp, root, rec.name)
        groups = {"video": [p for p in files if p.suffix.lower() in common.VIDEO_EXT],
                  "photo": [p for p in files if p.suffix.lower() in common.PHOTO_EXT],
                  "raw": [p for p in files if p.suffix.lower() in common.RAW_EXT],
                  "cleaned": sorted((rec / "original").glob("*/*/*-cleaned.mp4"))}
        for g, paths in groups.items():
            if not paths:
                continue
            clips = add(mp, common.subfolder(mp, b, g), paths)
            annotate(clips, cat)
            for path, clip in clips.items():
                px = common.proxy_for(Path(path)) if g == "video" else None
                if px and not clip.GetClipProperty("Proxy Media Path"):
                    clip.LinkProxyMedia(str(px))
            print(f"{rec.name}/{g}: {len(clips)} in the media pool", flush=True)
            if g == "video":
                keep = [clips[str(p)] for p in paths if str(p) in clips and not common.is_rejected(cat.get(p.name, {}))]
                favs += [clips[str(p)] for p in paths if str(p) in clips and common.is_favorite(cat.get(p.name, {}))]
                if keep and not common.find_timeline(project, rec.name):
                    mp.SetCurrentFolder(b)
                    mp.CreateTimelineFromClips(rec.name, keep)
    if favs and not common.find_timeline(project, "favourites, clips"):
        mp.SetCurrentFolder(root)
        mp.CreateTimelineFromClips("favourites, clips", favs)
    pm.SaveProject()
    print(f"Done: the project {name}, {project.GetTimelineCount()} timelines")


if __name__ == "__main__":
    main()
