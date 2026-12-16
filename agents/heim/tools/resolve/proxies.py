"""Makes proxies of a project's video clips and links them to the clips in DaVinci Resolve Studio.

    python proxies.py "<media>/projects/<project>" [--height 1080] [--work <local folder>] [--no-link] [--start]

The proxy: H.264 on the graphics chip when there is one (Quick Sync, VideoToolbox), else libx264; 1080 high with the
aspect kept, a keyframe every twelfth frame so it scrubs easily, the sound as AAC. It is written through a .part file
into the folder beside the clip, original/<person>-<camera>/<stem>/<stem>.proxy.mov; the camera file is never
touched. --work renders on a local disk first and copies afterwards (faster when the media root is a cloud drive). A proxy that exists is skipped. Then every
proxy is linked to its clip in the Resolve project with the folder's name (MediaPoolItem.LinkProxyMedia); the originals
are still used for colour and export. --no-link makes the files without Resolve.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def make(src: Path, dst: Path, height: int):
    dst.parent.mkdir(parents=True, exist_ok=True)
    part = dst.with_name(dst.name + ".part.mov")
    enc = common.h264(23) + ["-g", "12"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"scale=-2:{height}", *enc,
                    "-c:a", "aac", "-b:a", "160k", "-map_metadata", "0", str(part)], check=True)
    os.replace(part, dst)


def link(project_dir: Path, start: bool):
    resolve = common.connect(start=start)
    project = common.open_project(resolve, project_dir.name)
    linked = 0
    for f in common.walk(project.GetMediaPool().GetRootFolder()):
        for clip in f.GetClipList() or []:
            p = Path(clip.GetClipProperty("File Path") or "")
            if p.suffix.lower() not in common.VIDEO_EXT or "original" not in p.parts or not common.is_original(p):
                continue
            proxy = common.proxy_for(p)
            if proxy and clip.LinkProxyMedia(str(proxy)):
                linked += 1
    resolve.GetProjectManager().SaveProject()
    print(f"{linked} proxies linked in Resolve")


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--work", type=Path, help="render here first, then copy to the clip's folder")
    ap.add_argument("--no-link", action="store_true", help="make the files only, without Resolve")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    if not a.project.is_dir():
        print(f"no such project folder: {a.project}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    clips = common.originals(a.project)
    for n, src in enumerate(clips, 1):
        dst = common.guard_write(common.clip_dir(src, make=True) / f"{src.stem}.proxy.mov")
        if dst.exists():
            continue
        if a.work:
            local = common.guard_write(a.work / common.recording_of(src).name / dst.name)
            if not local.exists():
                make(src, local, a.height)
            shutil.copyfile(local, dst.with_name(dst.name + ".part"))
            os.replace(dst.with_name(dst.name + ".part"), dst)
        else:
            make(src, dst, a.height)
        print(f"{n}/{len(clips)} {common.recording_of(src).name}/{src.name} -> {src.stem}/{dst.name}", flush=True)
    print(f"{len(clips)} clips", flush=True)
    if not a.no_link:
        link(a.project, a.start)


if __name__ == "__main__":
    main()
