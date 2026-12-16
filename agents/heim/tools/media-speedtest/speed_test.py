"""Viska's standard test for a computer, like a unit test for an installation: each step of the media chain runs on a
fixed sample it makes itself, takes its time and checks its result, so installations and computers can be compared.

    python speed_test.py [--only install,disk,video,photos,speech] [--list] [--target <folder>] [--raw <file>]
                         [--speech <file>] [--lang sv|en|auto] [--size-mb 256] [--out <folder>] [--keep] [--json]

Groups (--only runs one or more; install always runs first):
  install  Python, ffmpeg, ffprobe, exiftool, the H.264 and HEVC encoders, the Python packages for photos and speech,
           Adobe DNG Converter. ffmpeg, ffprobe and exiftool are required: without them the test stops and says what.
  disk     writes and reads --size-mb in the work folder, and in --target when given (for example the client's media
           folder on a cloud drive, to see what it manages). The read may come from the system's cache; say so when
           comparing.
  video    makes a 10 s 4K test clip, then a 1080 proxy (H.264, on the graphics chip when there is one) and a
           full-resolution HEVC 10-bit copy, as media-worker does. Checks: both exist, with the right height and length.
  photos   twelve 24-megapixel JPEGs through photo-develop's correction, and credit, client and no GPS written into
           fresh exports through the exiftool guard. With --raw <file>: that RAW photo developed (raw_previews) and,
           when Adobe DNG Converter is installed, made into a DNG. Checks: every preview and export exists, the
           credit is read back and no GPS is left.
  speech   with --speech <clip>: the clip transcribed with word times (the transcribe tool). Checks: a non-empty .srt
           and .words.json. Without --speech it is not tested.
A step is ok, failed, or not tested (a program is missing, a step before it failed, or no sample was given), and a
failing step does not stop the others. Everything is written in a temporary folder that is removed afterwards
(--keep keeps it); results.json with every step, its seconds, its check and the computer's facts is written to --out
(default: the temporary folder, printed). Nothing outside these folders is touched.
Exit codes: 0 every step ran was ok, 1 a step failed, 2 bad arguments or a required program missing.
"""
import argparse, json, os, platform, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
for d in ("video-reframe", "media-worker", "photo-develop"):
    sys.path.insert(0, str(TOOLS / d))
GROUPS = ("disk", "video", "photos", "speech")
ARTIST = "Heim speed test"


class Skip(Exception):
    """The step cannot be tested on this computer, or no sample was given."""


def expect(ok, msg):
    if not ok:
        raise AssertionError(msg)


def probe(p: Path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height:format=duration",
                        "-of", "json", str(p)], capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    return int(info["streams"][0]["height"]), float(info["format"]["duration"])


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    expect(r.returncode == 0, f"ffmpeg failed: {r.stderr[-300:]}")


def has(module: str) -> bool:
    try:
        __import__(module)
        return True
    except Exception:
        return False


def install():
    import encoders
    import raw_dng
    found = {p: bool(shutil.which(p)) for p in ("ffmpeg", "ffprobe", "exiftool")}
    facts = {"python": platform.python_version(), **found}
    if found["ffmpeg"]:
        facts["h264_encoder"] = encoders.hw_h264() or "libx264 (processor)"
    for m in ("numpy", "rawpy", "PIL", "cv2", "faster_whisper"):
        facts[m] = has(m)
    facts["dng_converter"] = bool(raw_dng.dng_converter())
    missing = [p for p, ok in found.items() if not ok]
    expect(not missing, "required and missing: " + ", ".join(missing))
    return facts


def disk(work: Path, target: Path | None, size_mb: int):
    out = {}
    for name, folder in (("work", work), ("target", target)):
        if folder is None:
            continue
        f = folder / f"heim-speed-test-{os.getpid()}.bin"
        block = os.urandom(1 << 20)
        t0 = time.time()
        with open(f, "wb") as h:
            for _ in range(size_mb):
                h.write(block)
            h.flush()
            os.fsync(h.fileno())
        w = time.time() - t0
        t0 = time.time()
        n = 0
        with open(f, "rb") as h:
            while b := h.read(1 << 22):
                n += len(b)
        r = time.time() - t0
        f.unlink()
        expect(n == size_mb << 20, f"{name}: read {n} bytes, wrote {size_mb << 20}")
        out[name] = {"write_mb_s": round(size_mb / max(w, 1e-3)), "read_mb_s": round(size_mb / max(r, 1e-3))}
    return out


def video(work: Path):
    import encoders
    import worker
    src, prx, hevc = work / "clip-4k.mp4", work / "clip-4k.proxy.mov", work / "clip-4k-hevc.mp4"
    t0 = time.time()
    ffmpeg("-f", "lavfi", "-i", "testsrc2=s=3840x2160:r=25:d=10", "-f", "lavfi", "-i", "sine=f=440:d=10",
           "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(src))
    made = time.time() - t0
    t0 = time.time()
    worker.proxy(src, prx)
    proxy_s = time.time() - t0
    t0 = time.time()
    ffmpeg("-i", str(src), *worker.hevc10("50M"), "-c:a", "aac", str(hevc))
    hevc_s = time.time() - t0
    for p, h in ((prx, 1080), (hevc, 2160)):
        height, dur = probe(p)
        expect(height == h and abs(dur - 10) < 0.5, f"{p.name}: {height} high, {dur:.1f} s; expected {h} and 10 s")
    return {"make_fixture_s": round(made, 1), "proxy_s": round(proxy_s, 1), "hevc10_s": round(hevc_s, 1),
            "h264_encoder": encoders.hw_h264() or "libx264", "film_s": 10}


def photos(work: Path, raw: Path | None):
    import raw_previews as rp
    out = {}
    if not (has("numpy") and has("PIL")):
        raise Skip("numpy or Pillow missing")
    cam = work / "photos" / "original" / "test-camera"
    cam.mkdir(parents=True)
    ffmpeg("-f", "lavfi", "-i", "testsrc2=s=6000x4000:d=1", "-frames:v", "1", str(cam / "base.jpg"))
    for i in range(12):
        shutil.copy(cam / "base.jpg", cam / f"T{i:04}.JPG")
    (cam / "base.jpg").unlink()
    subprocess.run(["exiftool", "-q", "-overwrite_original", "-Make=Test", "-Model=Camera", "-GPSLatitude=59.3",
                    "-GPSLatitudeRef=N", str(cam)], capture_output=True)
    from PIL import Image
    t0 = time.time()
    for p in sorted(cam.glob("*.JPG")):
        rgb, _ = rp.correct_developed(p, full=False)
        rp.target(p).parent.mkdir(exist_ok=True)
        Image.fromarray(rgb).save(rp.target(p), quality=90)
    out["previews_s_per_photo"] = round((time.time() - t0) / 12, 2)
    guard = TOOLS / "exiftool" / "exif_guard.py"
    exports = work / "photos" / "export" / "web"
    t0 = time.time()
    for p in sorted(cam.glob("*.JPG")):
        r = subprocess.run([sys.executable, str(guard), "tag", str(p), "--out", str(exports / p.name), "--credit", ARTIST,
                            "--client", "Example Client", "--strip-gps", "--yes"], capture_output=True, text=True)
        expect(r.returncode == 0, f"the guard failed on {p.name}: {r.stdout[-200:]}")
    out["metadata_s_per_photo"] = round((time.time() - t0) / 12, 2)
    sample = exports / "T0000.JPG"
    r = subprocess.run(["exiftool", "-s3", "-Artist", "-GPSLatitude", str(sample)], capture_output=True, text=True)
    expect(r.stdout.strip() == ARTIST, f"read back: {r.stdout.strip()!r}, expected only the credit and no GPS")
    expect(len(list(exports.glob("*.JPG"))) == 12 and len(list(cam.glob("*/*.jpg"))) == 12, "a preview or export is missing")
    if raw:
        if not has("rawpy"):
            raise Skip("rawpy missing for --raw")
        rcam = work / "raw" / "original" / "test-camera"
        rcam.mkdir(parents=True)
        dst = rcam / raw.name
        shutil.copy(raw, dst)
        t0 = time.time()
        src, secs, how, err = rp.develop((str(dst), "Auto", False))
        expect(err is None, f"the RAW develop failed: {err}")
        out["raw_develop_s"] = round(time.time() - t0, 1)
        import raw_dng
        exe = raw_dng.dng_converter()
        if exe:
            t0 = time.time()
            subprocess.run([str(exe), "-c", "-p0", "-d", str(rcam), str(dst)], capture_output=True)
            expect((rcam / f"{dst.stem}.dng").exists(), "no DNG was made")
            out["dng_s"] = round(time.time() - t0, 1)
    return out


def speech(work: Path, clip: Path | None, lang: str):
    if not clip:
        raise Skip("no --speech clip given")
    if not has("faster_whisper"):
        raise Skip("faster-whisper missing")
    t0 = time.time()
    r = subprocess.run([sys.executable, str(TOOLS / "transcribe" / "transcribe.py"), str(clip), str(work / "speech"),
                        "--words", "--lang", lang], capture_output=True, text=True)
    secs = time.time() - t0
    srt, words = work / "speech" / f"{clip.stem}.srt", work / "speech" / f"{clip.stem}.words.json"
    expect(r.returncode == 0 and srt.exists() and words.exists(), f"transcribe failed: {(r.stdout + r.stderr)[-300:]}")
    n = len(json.loads(words.read_text(encoding="utf-8")))
    expect(n > 0, "no words were heard")
    _, dur = probe(clip) if clip.suffix.lower() not in (".wav", ".mp3", ".m4a") else (0, 0.0)
    return {"seconds": round(secs, 1), "words": n, "film_s": round(dur, 1)}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default=",".join(GROUPS), help="comma separated: " + ", ".join(GROUPS))
    ap.add_argument("--list", action="store_true", help="list the groups and stop")
    ap.add_argument("--target", type=Path, help="a folder to measure the disk speed of (read and written once, then removed)")
    ap.add_argument("--raw", type=Path, help="a RAW photo to develop")
    ap.add_argument("--speech", type=Path, help="a clip with speech to transcribe")
    ap.add_argument("--lang", default="sv", choices=["sv", "en", "auto"])
    ap.add_argument("--size-mb", type=int, default=256)
    ap.add_argument("--out", type=Path, help="where results.json is written")
    ap.add_argument("--keep", action="store_true", help="keep the temporary folder")
    ap.add_argument("--json", action="store_true", help="print results.json instead of the table")
    a = ap.parse_args()
    if a.list:
        print("install (always), " + ", ".join(GROUPS))
        return 0
    only = [g.strip() for g in a.only.split(",") if g.strip()]
    bad = [g for g in only if g not in GROUPS]
    for p in (a.target, a.raw, a.speech):
        if p is not None and not p.exists():
            bad.append(f"{p} (missing)")
    if bad:
        print("Unknown or missing: " + ", ".join(bad))
        return 2
    work = Path(tempfile.mkdtemp(prefix="heim-speed-test-"))
    results, facts = [], {}

    def step(name, fn, *args):
        t0 = time.time()
        try:
            res, status, note = fn(*args), "ok", ""
        except Skip as e:
            res, status, note = None, "not tested", str(e)
        except Exception as e:
            res, status, note = None, "failed", str(e) or type(e).__name__
        results.append({"step": name, "status": status, "seconds": round(time.time() - t0, 1), "result": res, "note": note})
        return status

    if step("install", install) != "ok":
        print(f"Stopped: {results[0]['note']}")
        shutil.rmtree(work, ignore_errors=True)
        return 2
    facts = results[0]["result"]
    plan = {"disk": (disk, work, a.target, a.size_mb), "video": (video, work), "photos": (photos, work, a.raw),
            "speech": (speech, work, a.speech, a.lang)}
    for g in GROUPS:
        if g in only:
            step(g, *plan[g])
    report = {"schema": "heim-speed-test/1", "computer": socket.gethostname(), "system": platform.platform(),
              "processor": platform.processor() or platform.machine(), "cores": os.cpu_count(),
              "time": time.strftime("%Y-%m-%dT%H:%M:%S"), "facts": facts, "results": results}
    out = a.out or work
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    if a.json:
        print(json.dumps(report, indent=1, ensure_ascii=False))
    else:
        print(f"{report['computer']}, {report['system']}, {report['cores']} cores")
        for r in results:
            print(f"  {r['step']:8} {r['status']:11} {r['seconds']:7.1f} s  {r['note'] or json.dumps(r['result'], ensure_ascii=False)}")
        print(f"results.json: {out / 'results.json'}")
    if not a.keep and out != work:
        shutil.rmtree(work, ignore_errors=True)
    elif not a.keep:
        for p in work.iterdir():
            if p.name != "results.json":
                shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink()
    return 1 if any(r["status"] == "failed" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
