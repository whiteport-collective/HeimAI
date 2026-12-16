"""Builds a start file for DaVinci Resolve (FCP 7 XML) from a project's catalog, without Resolve and without the
scripting API: the way in for the free version of Resolve.

    python timeline_xml.py "<media>/projects/<project>" [--out <file.xml>] [--still 4] [--with-rejects]

Reads each recording's contents.csv and writes one file with several timelines:
  - one per recording: photos (JPEG) and clips in time order, without those proposed for rejection
  - favourites: every file marked favourite, in time order
  - cleaned talks: the cleaned versions, <stem>-cleaned.mp4 in the folder beside each clip
Each photo and clip gets a marker with the catalog's description. The media are linked where they lie; nothing is copied.
In Resolve: File > Import > Timeline, pick the file. Transcripts (<stem>.srt) are dragged in as subtitle tracks.
Default out file: <project>/resolve/<project>-start.xml. An existing start file is not overwritten: the next number.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

PHOTO = {".jpg", ".jpeg"}
VIDEO = {".mp4", ".mov"}


@lru_cache(maxsize=None)
def probe(path: Path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                       capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), None)
    return {"w": int(v.get("width", 0)), "h": int(v.get("height", 0)),
            "rate": Fraction(v.get("r_frame_rate", "25/1")), "dur": float(info.get("format", {}).get("duration", 0)),
            "audio": int(a["channels"]) if a else 0}


def url(p: Path):
    return "file://localhost/" + quote(p.resolve().as_posix(), safe="/:")


class Seq:
    def __init__(self, name, rate, w, h):
        self.name, self.rate, self.w, self.h = name, rate, w, h
        self.v, self.a, self.markers, self.pos = [], [], [], 0

    def fr(self, s):
        return int(round(s * float(self.rate)))

    def ratex(self):
        ntsc = "TRUE" if self.rate.denominator == 1001 else "FALSE"
        return f"<rate><timebase>{round(float(self.rate))}</timebase><ntsc>{ntsc}</ntsc></rate>"

    def add(self, path: Path, files: dict, still: float, note: str):
        is_photo = path.suffix.lower() in PHOTO
        # photos from one camera share a format: read one per folder instead of every file over a cloud drive
        info = probe(next(iter(sorted(path.parent.glob("*" + path.suffix))), path)) if is_photo else probe(path)
        length = self.fr(still) if is_photo else max(1, self.fr(info["dur"]))
        first = str(path) not in files                      # a file is described once in the project, then by its id
        fid = files.setdefault(str(path), f"file-{len(files) + 1}")
        media = (f"<media><video><samplecharacteristics><width>{info['w']}</width><height>{info['h']}</height>"
                 f"</samplecharacteristics></video>"
                 + (f"<audio><channelcount>{info['audio']}</channelcount></audio>" if info["audio"] else "") + "</media>")
        fx = (f'<file id="{fid}"><name>{escape(path.name)}</name><pathurl>{url(path)}</pathurl>{self.ratex()}'
              f"<duration>{length}</duration>{media}</file>") if first else f'<file id="{fid}"/>'
        n = len(self.v) + 1
        self.v.append(f'<clipitem id="v{n}"><name>{escape(path.name)}</name>{self.ratex()}<start>{self.pos}</start>'
                      f"<end>{self.pos + length}</end><in>0</in><out>{length}</out>{fx}</clipitem>")
        if info["audio"]:
            self.a.append(f'<clipitem id="a{n}"><name>{escape(path.name)}</name>{self.ratex()}<start>{self.pos}</start>'
                          f'<end>{self.pos + length}</end><in>0</in><out>{length}</out><file id="{fid}"/>'
                          "<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>")
        if note:
            self.markers.append(f"<marker><name>{escape(path.stem)}</name><comment>{escape(note)}</comment>"
                                f"<in>{self.pos}</in><out>-1</out></marker>")
        self.pos += length

    def xml(self):
        fmt = (f"<format><samplecharacteristics>{self.ratex()}<width>{self.w}</width><height>{self.h}</height>"
               "</samplecharacteristics></format>")
        return (f"<sequence><name>{escape(self.name)}</name>{self.ratex()}<duration>{self.pos}</duration>"
                f"{''.join(self.markers)}<media><video>{fmt}<track>{''.join(self.v)}</track></video>"
                f"<audio><track>{''.join(self.a)}</track></audio></media></sequence>")


def locate(rec: Path, row: dict) -> Path | None:
    if row["source"]:
        p = rec / "original" / row["source"] / row["file"]
        return p if p.exists() else None
    return next(iter(sorted((rec / "original").glob(f"*/{row['file']}"))), None)


def main():
    common.utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="the project folder on the media root")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--still", type=float, default=4.0, help="seconds per photo on the timeline")
    ap.add_argument("--with-rejects", action="store_true", help="include files proposed for rejection")
    a = ap.parse_args()
    proj = a.project
    if not proj.is_dir():
        print(f"no such project folder: {proj}", file=sys.stderr)
        raise SystemExit(common.EXIT_ARGS)
    recs = common.recordings(proj)
    recs.sort(key=lambda r: min((x["taken"] for x in common.catalog(r).values() if x["taken"]), default=r.name))
    sample = next((v for r in recs for v in (r / "original").glob("*/*") if v.suffix.lower() in VIDEO and common.is_original(v)), None)
    base = probe(sample) if sample else {"rate": Fraction(25), "w": 3840, "h": 2160}
    files, seqs, favs = {}, [], []
    for rec in recs:
        s = Seq(rec.name, base["rate"], base["w"], base["h"])
        for r in sorted(common.catalog(rec).values(), key=lambda r: (r["taken"], r["file"])):
            p = locate(rec, r)
            if not p or p.suffix.lower() not in PHOTO | VIDEO:
                continue
            fav = common.is_favorite(r)
            note = f"{r['description']} | rating {r['rating']}" + (" | favourite" if fav else "")
            if fav:
                favs.append((r["taken"], p, note))
            if common.is_rejected(r) and not a.with_rejects:
                continue
            s.add(p, files, a.still, note)
        if s.v:
            seqs.append(s)
    if favs:
        s = Seq("favourites", base["rate"], base["w"], base["h"])
        for _, p, note in sorted(favs, key=lambda x: x[0]):
            s.add(p, files, a.still, note)
        seqs.append(s)
    cleaned = sorted(p for rec in recs for p in (rec / "original").glob("*/*/*-cleaned.mp4"))
    if cleaned:
        s = Seq("cleaned talks", base["rate"], base["w"], base["h"])
        for p in cleaned:
            s.add(p, files, a.still, f"{common.recording_of(p).name}: cleaned version of {p.name.split('-cleaned')[0]}")
        seqs.append(s)
    if not seqs:
        print("nothing to put on a timeline: no contents.csv rows that point to photos or clips", file=sys.stderr)
        raise SystemExit(common.EXIT_FAIL)
    out = common.free_name(a.out or proj / "resolve" / f"{proj.name}-start.xml")
    out.parent.mkdir(parents=True, exist_ok=True)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="5">'
           f"<project><name>{escape(proj.name)}</name><children>{''.join(s.xml() for s in seqs)}</children></project></xmeml>\n")
    out.write_text(xml, encoding="utf-8")
    for s in seqs:
        print(f"{s.name}: {len(s.v)} files, {s.pos / float(s.rate) / 60:.1f} min")
    print(f"Written: {out}")


if __name__ == "__main__":
    main()
