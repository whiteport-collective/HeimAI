"""Score story-selector selections against the approved v10 pieces, beat by beat.

    python score.py answer-key.json <a>.selection.json [<b>.selection.json ...]

Per beat: recall (share of the approved seconds the selection covers), precision (share of the selected seconds
inside the approved pieces), and whether the selection lies in the same part of the meeting (within 60 s).
"""
import json
import sys


def overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def main():
    key = json.load(open(sys.argv[1], encoding="utf-8"))
    for path in sys.argv[2:]:
        sel = json.load(open(path, encoding="utf-8"))
        by_beat = {}
        for p in sel.get("passages", []):
            by_beat.setdefault(p.get("beat"), []).append((float(p["from"]), float(p["to"])))
        tot_ref = tot_sel = tot_hit = 0.0
        near = 0
        rows = []
        for beat, pieces in key.items():
            ref = [(x["in"], x["out"]) for x in pieces]
            got = by_beat.get(beat, [])
            r = sum(b - a for a, b in ref)
            s = sum(b - a for a, b in got)
            h = sum(overlap(x, y) for x in ref for y in got)
            close = any(min(abs(y[0] - x[0]), abs(y[1] - x[1])) < 60 or overlap(x, y) > 0 for x in ref for y in got)
            near += close
            tot_ref += r; tot_sel += s; tot_hit += h
            rows.append(f"  {beat:28} ref {r:6.1f}s  sel {s:6.1f}s  recall {h / r if r else 0:4.0%}  precision {h / s if s else 0:4.0%}  {'near' if close else 'ELSEWHERE' if got else 'MISSING'}")
        print(f"{path}\n  total: ref {tot_ref:.0f}s, selected {tot_sel:.0f}s, recall {tot_hit / tot_ref:.0%}, "
              f"precision {tot_hit / tot_sel if tot_sel else 0:.0%}, beats in the right place {near}/{len(key)}")
        print("\n".join(rows))
        print(f"  uncovered: {len(sel.get('uncovered', []))}, reorderings: {len(sel.get('reorderings', []))}\n")


if __name__ == "__main__":
    main()
