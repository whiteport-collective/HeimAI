"""Merge versions of a podcast at the pauses between words.

python podcast_merge.py <plan.json> [--plan]

The plan names the sources (audio and Whisper word times from heim/transcribe --words) and the
segments in order. Each segment is [source, first words, stop before these words]; null means the
start or the end of that source. A cut goes in the middle of the pause between two words and is then
moved to the quietest 20 ms within 0.25 s, since Whisper's word times are not exact. The sources are
brought to the same loudness, each join gets a 30 ms fade inside the pause, and the result is
normalised to -16 LUFS. --plan prints the cuts without writing anything.

{
  "sources": {"v01": {"audio": "a.m4a", "words": "a.words.json"},
              "v02": {"audio": "b.m4a", "words": "b.words.json"}},
  "segments": [["v01", null, "Well, the science says"],
               ["v02", "You're handed a target", null]],
  "out": "merged.m4a"
}
Paths are relative to the plan's folder. Also writes <out stem>.words.json, the merged word times.
"""
import array
import json
import re
import subprocess
import sys
from pathlib import Path


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    plan_path = Path(args[0]).resolve()
    base = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    src = {k: (base / v["audio"], json.loads((base / v["words"]).read_text(encoding="utf-8"))) for k, v in plan["sources"].items()}
    norm = lambda t: re.sub(r"[^a-z0-9$]", "", t.lower())
    toks = {k: [norm(x["word"]) for x in w] for k, (_, w) in src.items()}
    pcm_cache = {}

    def find(k, phrase, after=0.0):
        w, t = src[k][1], toks[k]
        p = [norm(x) for x in phrase.split()]
        for i in range(len(t) - len(p) + 1):
            if w[i]["start"] >= after and t[i:i + len(p)] == p:
                return i
        sys.exit(f"{k}: not found after {after:.1f} s: {phrase!r}")

    def pcm(k):
        if k not in pcm_cache:
            raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(src[k][0]), "-ac", "1", "-ar", "8000",
                                  "-f", "s16le", "-"], capture_output=True, check=True).stdout
            pcm_cache[k] = array.array("h", raw)
        return pcm_cache[k]

    def snap(k, t, win=0.25):
        if t <= 0:
            return 0.0
        s, rate, frame = pcm(k), 8000, 160
        lo, hi = max(0, int((t - win) * rate)), min(len(s) - frame, int((t + win) * rate))
        best, best_e = t, None
        for i in range(lo, hi, 40):
            e = sum(x * x for x in s[i:i + frame])
            if best_e is None or e < best_e:
                best_e, best = e, (i + frame / 2) / rate
        return best

    cuts = []
    for k, first, stop in plan["segments"]:
        w = src[k][1]
        i = 0 if first is None else find(k, first)
        a = 0.0 if i == 0 else snap(k, (w[i - 1]["end"] + w[i]["start"]) / 2)
        if stop is None:
            b = w[-1]["end"] + 0.6
        else:
            j = find(k, stop, w[i]["start"])
            b = snap(k, (w[j - 1]["end"] + w[j]["start"]) / 2)
        cuts.append((k, a, b))
        print(f"{k} {a:8.2f} - {b:8.2f} ({b - a:6.1f} s)  {first or '[start]'} ... {stop or '[end]'}")
    total = sum(b - a for _, a, b in cuts)
    print(f"total {int(total // 60)}:{total % 60:04.1f}")

    # Where each join falls in the result, for checking by ear or by transcribing a few seconds around it.
    t = 0.0
    for n, (_, a, b) in enumerate(cuts[:-1]):
        t += b - a
        print(f"join {n + 1} at {int(t // 60)}:{t % 60:04.1f}")
    if "--plan" in sys.argv:
        return

    def lufs(path):
        out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        return float(json.loads(out[out.rindex("{"):out.rindex("}") + 1])["input_i"])

    gain = {k: -16.0 - lufs(p) for k, (p, _) in src.items()}
    out = base / plan["out"]
    work = out.with_suffix("").with_name(out.stem + "-parts")
    work.mkdir(exist_ok=True)
    parts = []
    for n, (k, a, b) in enumerate(cuts):
        part = work / f"part-{n:02d}.wav"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src[k][0]),
                        "-af", f"volume={gain[k]:.2f}dB,afade=t=in:d=0.03,areverse,afade=t=in:d=0.03,areverse",
                        "-ar", "44100", "-ac", "1", str(part)], check=True)
        parts.append(part)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", str(out)], check=True)

    merged, t0 = [], 0.0
    for k, a, b in cuts:
        merged += [{"start": round(x["start"] - a + t0, 2), "end": round(x["end"] - a + t0, 2), "word": x["word"]}
                   for x in src[k][1] if a <= x["start"] < b]
        t0 += b - a
    out.with_suffix(".words.json").write_text(json.dumps(merged, ensure_ascii=False), encoding="utf-8")
    for p in parts:
        p.unlink()
    lst.unlink()
    work.rmdir()
    print("written", out)


if __name__ == "__main__":
    main()
