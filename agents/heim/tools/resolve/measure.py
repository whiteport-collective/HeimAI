"""Small measurements for cutting in Resolve, without Resolve: sound level around a cut, what is heard in a cut, how
shaky a stretch is, and the beats of a song. Reads only; prints, or writes JSON with --json.

    python measure.py level <file> <seconds> [--window 0.5]          # the level every 20 ms around a time, to cut in a pause
    python measure.py hear <file> 23.34-24.30+24.99-33.34 [--lang sv] # what is heard in joined stretches, word by word
    python measure.py shake <file> [<start>:<length> ...]            # shake in % of the width, the whole file or stretches
    python measure.py beats <song> [--json <out.json>]                # tempo and the time of every beat

level: cut where the level is below about -45 dB, between whole sentences (Whisper's word times can be 0.3 to 0.9 s off,
most often at a word's start after a pause). hear: needs faster-whisper; the times count from the first stretch's start
in the joined audio. shake: needs numpy and OpenCV; measure on the proxy or an intermediate file, not on a finished film,
since text that stands still disturbs the measure. beats: numpy and ffmpeg, no librosa.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SR = 16000


def pcm(src: str, start: float, dur: float, sr: int = SR):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start}", "-t", f"{dur}", "-i", src, "-vn", "-ac", "1",
                          "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def level(src: str, t: float, window: float):
    import numpy as np
    a = max(0.0, t - window)
    x = pcm(src, a, 2 * window)
    n = SR // 50                                             # 20 ms
    return [(round(a + i / SR, 2), round(float(20 * np.log10(np.sqrt(np.mean(x[i:i + n] ** 2)) + 1e-9)), 1))
            for i in range(0, len(x) - n, n)]


def hear(src: str, spec: str, lang: str, model: str):
    from faster_whisper import WhisperModel
    parts = [tuple(map(float, d.split("-"))) for d in spec.split("+")]
    fc = "".join(f"[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS[d{i}];" for i, (x, y) in enumerate(parts))
    fc += "".join(f"[d{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,apad=pad_dur=0.5[o]"
    with tempfile.TemporaryDirectory() as td:
        wav = str(Path(td) / "joined.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fc, "-map", "[o]", "-ac", "1",
                        "-ar", str(SR), wav], check=True)
        m = WhisperModel(model, device="cpu", compute_type="int8")
        segs, _ = m.transcribe(wav, language=None if lang == "auto" else lang, word_timestamps=True,
                               condition_on_previous_text=False)
        a = parts[0][0]
        return [{"word": w.word.strip(), "start": round(a + w.start, 2), "end": round(a + w.end, 2),
                 "p": round(w.probability, 2)} for s in segs for w in s.words]


def shake(src: str, start: float | None = None, dur: float | None = None, width: int = 320) -> float:
    """The shake's RMS in % of the frame's width: the camera's motion from background points (Lucas-Kanade, RANSAC, so
    people walking through do not count), minus the same motion smoothed over a second. What is left is the tremor,
    not an intended pan."""
    import numpy as np
    import cv2
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=r_frame_rate,width,height", "-of", "json", src],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    w0, h0 = int(s["width"]), int(s["height"])
    num, den = (s["r_frame_rate"].split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1)
    W, h = width, int(round(width * h0 / w0 / 2)) * 2
    cut = (["-ss", f"{start}", "-t", f"{dur}"] if start is not None else [])
    raw = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", src, "-vf", f"scale={W}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (W * h)
    if n < 10:
        return 0.0
    frames = np.frombuffer(raw[:n * W * h], np.uint8).reshape(n, h, W)
    path, pts = [(0.0, 0.0)], None
    for i in range(1, n):
        a0, a1 = frames[i - 1], frames[i]
        if pts is None or len(pts) < 40 or i % 10 == 0:
            pts = cv2.goodFeaturesToTrack(a0, maxCorners=200, qualityLevel=0.01, minDistance=8)
        dx = dy = 0.0
        if pts is not None and len(pts) >= 8:
            nxt, ok, _ = cv2.calcOpticalFlowPyrLK(a0, a1, pts, None, winSize=(15, 15), maxLevel=2)
            good0, good1 = pts[ok.ravel() == 1], nxt[ok.ravel() == 1]
            if len(good0) >= 8:
                m, inl = cv2.estimateAffinePartial2D(good0, good1, method=cv2.RANSAC, ransacReprojThreshold=1.5)
                if m is not None and inl is not None and inl.sum() >= 0.4 * len(good0):
                    dx, dy = float(m[0, 2]), float(m[1, 2])
                pts = good1.reshape(-1, 1, 2)
            else:
                pts = None
        if abs(dx) > W / 4 or abs(dy) > h / 4:              # a cut inside the stretch
            dx = dy = 0.0
        path.append((path[-1][0] + dx, path[-1][1] + dy))
    p = np.array(path)
    k = max(3, int(round(fps)) | 1)
    pad = np.pad(p, ((k // 2, k // 2), (0, 0)), mode="edge")
    smooth = np.stack([np.convolve(pad[:, c], np.ones(k) / k, mode="valid") for c in range(2)], axis=1)
    resid = p - smooth[:len(p)]
    return float(np.sqrt((resid ** 2).sum(axis=1).mean()) / W * 100)


def beats(src: str):
    import numpy as np
    sr, hop = 22050, 512
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    win = np.hanning(2048)
    n = (len(x) - 2048) // hop
    if n < 32:
        sys.exit("too short to find a tempo")
    S = np.abs(np.fft.rfft(np.stack([x[i * hop:i * hop + 2048] * win for i in range(n)]), axis=1))
    S = np.log1p(100 * S)
    flux = np.maximum(np.diff(S, axis=0), 0).sum(1)
    flux = np.maximum(flux - np.convolve(flux, np.ones(16) / 16, "same"), 0)
    fps = sr / hop
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    lags = np.arange(len(ac))
    bpm_l = 60 * fps / np.maximum(lags, 1)
    ok = (bpm_l >= 80) & (bpm_l <= 170)
    w = np.exp(-0.5 * (np.log2(bpm_l / 120) / 0.9) ** 2)
    lag = lags[ok][np.argmax((ac * w)[ok])]
    best = (0, 0, 0)                                        # fine-tune the period and phase against the onset curve
    for L in np.linspace(lag - 1, lag + 1, 41):
        for ph in np.arange(0, L, 0.5):
            idx = (ph + np.arange(0, (len(flux) - 1 - ph) / L) * L).astype(int)
            s = flux[idx].sum()
            if s > best[0]:
                best = (s, L, ph)
    _, L, ph = best
    times = [round(float((ph + k * L) / fps), 3) for k in range(int((len(flux) - 1 - ph) / L))]
    return {"file": Path(src).name, "bpm": round(60 * fps / L, 2), "beat_s": round(L / fps, 4), "beats": times}


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    out_p = argparse.ArgumentParser(add_help=False)
    out_p.add_argument("--json", type=Path, help="also write the result as JSON to this file")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("level", parents=[out_p], help="sound level every 20 ms around a time")
    p.add_argument("file"); p.add_argument("seconds", type=float); p.add_argument("--window", type=float, default=0.5)
    p = sub.add_parser("hear", parents=[out_p], help="what is heard in one or more joined stretches")
    p.add_argument("file"); p.add_argument("stretches", help="a-b[+c-d...] in seconds")
    p.add_argument("--lang", default="sv", help="sv, en or auto"); p.add_argument("--model", default="medium")
    p = sub.add_parser("shake", parents=[out_p], help="shake in %% of the width")
    p.add_argument("file"); p.add_argument("stretches", nargs="*", help="start:length in seconds; none = the whole file")
    p = sub.add_parser("beats", parents=[out_p], help="tempo and beat times of a song")
    p.add_argument("file")
    a = ap.parse_args()
    if not Path(a.file).exists():
        print(f"no such file: {a.file}", file=sys.stderr)
        raise SystemExit(2)
    if a.cmd == "level":
        out = {"file": a.file, "levels": level(a.file, a.seconds, a.window)}
        print(" ".join(f"{t:.2f}:{db:.0f}" for t, db in out["levels"]))
    elif a.cmd == "hear":
        out = {"file": a.file, "words": hear(a.file, a.stretches, a.lang, a.model)}
        print(" ".join(f"{w['word']}[{w['start']:.2f}-{w['end']:.2f} {w['p']:.2f}]" for w in out["words"]))
    elif a.cmd == "shake":
        spans = [tuple(map(float, s.split(":"))) for s in a.stretches] or [(None, None)]
        out = {"file": a.file, "shake": []}
        for st, du in spans:
            v = round(shake(a.file, st, du), 3)
            out["shake"].append({"start": st, "length": du, "percent": v})
            print(f"{'whole file' if st is None else f'{st}:{du}'}  {v:.2f} %", flush=True)
    else:
        out = beats(a.file)
        print(out["file"], out["bpm"], "BPM, first beat at", out["beats"][0] if out["beats"] else "-", "s,",
              len(out["beats"]), "beats")
    if a.json:
        a.json.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
