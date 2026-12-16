"""A framing sheet for reframe.py: the start, a third, two thirds and the end of each part in a cut list, with a grid
1–9 across the width, so an agent can read where the faces and the action are and set the keypoints ("x").

    python framing_sheet.py <cut list.json> <out folder> [--only 0,3]

Writes <out>/rowNN.jpg (a row per part, NN its place in the list) and <out>/sheet.jpg with all rows.
With speed or ramp, the whole stretch of the source the part reads is shown.
"""
import argparse, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reframe import seconds  # noqa: E402

FONT = "C\\:/Windows/Fonts/arial.ttf" if sys.platform == "win32" else "/System/Library/Fonts/Supplemental/Arial.ttf"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cutlist", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--only", help="only these places in the list, comma separated")
    a = ap.parse_args()
    only = {int(x) for x in a.only.split(",")} if a.only else None
    parts = json.loads(a.cutlist.read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    grid = ",".join(f"drawbox=x=iw*{k / 10}:y=0:w=1:h=ih:color=yellow@0.7:t=1" for k in range(1, 10))
    labels = ",".join(f"drawtext=fontfile='{FONT}':text='{k}':x=w*{k / 10}+2:y=h-18:fontsize=14:fontcolor=yellow" for k in range(1, 10))
    rows = []
    for n, p in enumerate(parts):
        if only is not None and n not in only:
            continue
        src = Path(p["source"]) if Path(p["source"]).is_absolute() else a.cutlist.parent / p["source"]
        start = seconds(p["start"])
        if p.get("ramp"):
            sd = p["ramp"][-1][0]
        elif "end" in p:
            sd = seconds(p["end"]) - start
        else:
            sd = seconds(p["dur"]) * p.get("speed", 1.0)
        name = p.get("name") or src.stem
        tiles = []
        for k, t in enumerate((0.1, sd * 0.33, sd * 0.66, sd - 0.1)):
            tile = a.out / f"seg{n:02}_{k}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start + t:.2f}", "-i", str(src), "-frames:v", "1",
                            "-vf", f"scale=480:-2,{grid},{labels},drawtext=fontfile='{FONT}':text='seg{n:02} {name} +{t:.1f}s':"
                                   f"x=4:y=4:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6", str(tile)], check=True)
            tiles.append(tile)
        row = a.out / f"row{n:02}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(t)] for t in tiles), []),
                        "-filter_complex", "[0:v][1:v][2:v][3:v]hstack=4", "-frames:v", "1", str(row)], check=True)
        for t in tiles:
            t.unlink()
        rows.append(row)
        print(n, name, flush=True)
    if rows:
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(r)] for r in rows), []),
                        "-filter_complex", f"vstack={len(rows)}" if len(rows) > 1 else "null", "-frames:v", "1",
                        str(a.out / "sheet.jpg")], check=True)
        print(a.out / "sheet.jpg")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
