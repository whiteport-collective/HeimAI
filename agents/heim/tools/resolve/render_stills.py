"""Renders each image on a stills timeline as a JPEG, one frame per clip, in one or more sizes.

    python render_stills.py "<timeline>" "<out folder>=<width>x<height>:<name template>" [...] [--start]
    python render_stills.py --formats                     # the formats and codecs this Resolve offers

The name template takes {nn} (the number in the timeline's order) and {stem} (the original's file name), for example
"<project>/export/web=2400x1600:<recording>-web-{nn}". Resolve adds a frame number to image sequences; it is removed
afterwards. One job per image (MarkIn = MarkOut). A name that exists gets the next number: an export is never
overwritten, and nothing is written under original/. Works on the timeline from stills_resolve.py and on stills
exported from Resolve's Photo page. Check the result with a contact sheet of the files, not with
Project.ExportCurrentFrameAsStill (it dropped frames when the playhead moved quickly).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("timeline", nargs="?")
    ap.add_argument("targets", nargs="*", help="<out folder>=<w>x<h>:<name template>")
    ap.add_argument("--formats", action="store_true")
    ap.add_argument("--start", action="store_true", help="start Resolve if it is not running")
    a = ap.parse_args()
    if not a.formats and (not a.timeline or not a.targets):
        ap.error("a timeline and at least one target are needed (or --formats)")
    specs = []
    for t in a.targets:
        try:
            out, spec = t.rsplit("=", 1)
            size, tmpl = spec.split(":", 1)
            w, h = (int(v) for v in size.split("x"))
        except ValueError:
            ap.error(f"a target is <out folder>=<w>x<h>:<name template>, not {t}")
        specs.append((common.guard_write(Path(out)), w, h, tmpl))
    resolve = common.connect(start=a.start)
    project = resolve.GetProjectManager().GetCurrentProject()
    if not project:
        sys.exit("no project is open in Resolve")
    if a.formats:
        fmts = project.GetRenderFormats()
        print(fmts)
        for k in ("jpg", "tif", "png"):
            if k in fmts.values():
                print(k, project.GetRenderCodecs(k))
        return
    tl = common.find_timeline(project, a.timeline)
    if not tl:
        sys.exit(f"no timeline {a.timeline} in {project.GetName()}")
    project.SetCurrentTimeline(tl)
    resolve.OpenPage("deliver")
    items = [it for it in tl.GetItemListInTrack("video", 1) or [] if it.GetMediaPoolItem()]
    jobs = []
    for out, w, h, tmpl in specs:
        out.mkdir(parents=True, exist_ok=True)
        for n, it in enumerate(items, 1):
            stem = Path(it.GetMediaPoolItem().GetClipProperty("File Path")).stem
            target = common.free_name(out / f"{tmpl.format(nn=f'{n:02d}', stem=stem)}.jpg")
            project.SetCurrentRenderFormatAndCodec("jpg", "YUV444_8")
            project.SetRenderSettings({"SelectAllFrames": False, "MarkIn": it.GetStart() + 1, "MarkOut": it.GetStart() + 1,
                                       "TargetDir": str(out), "CustomName": target.stem, "FormatWidth": w, "FormatHeight": h,
                                       "ExportVideo": True, "ExportAudio": False})
            jobs.append((project.AddRenderJob(), target))
    print(f"{len(jobs)} jobs", flush=True)
    project.StartRendering([j for j, _ in jobs], False)
    while project.IsRenderingInProgress():
        time.sleep(2)
    failed = 0
    for job, target in jobs:
        st = project.GetRenderJobStatus(job) or {}
        project.DeleteRenderJob(job)
        if not target.exists():                             # Resolve wrote <name>00000000.jpg: give it the name asked for
            hit = next(iter(sorted(target.parent.glob(f"{target.stem}[0-9]*.jpg"))), None)
            if hit:
                hit.rename(target)
        ok = target.exists()
        failed += not ok
        print(f"{target.name}: {st.get('JobStatus')} {'ok' if ok else 'MISSING'}", flush=True)
    raise SystemExit(common.EXIT_FAIL if failed else common.EXIT_OK)


if __name__ == "__main__":
    main()
