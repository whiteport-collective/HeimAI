"""Tests for publish.py (open-glass story 3.13 AC 4, story 7.8): the signature, the paths, the dry run, and a publish
into a bucket held in memory. Standard library only, plus ffmpeg for the last test (skipped without it).

    python agents/heim/apps/viska-studio/test_publish.py
"""
import datetime as dt, json, shutil, subprocess, sys, tempfile, unittest, uuid
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import publish, server  # noqa: E402


def make_heim(tmp: Path, pid: str) -> Path:
    """A Heim in a git repo with a GitHub origin: one film with two rendered versions and a lightbox with a photo."""
    (tmp / ".heimai").mkdir()
    (tmp / ".heimai/heimai.yaml").write_text("heimai: 2\nname: Test\nprojects: projects/\n", encoding="utf-8")
    film = tmp / "projects" / pid / "film" / "garden"
    (film / "versions").mkdir(parents=True)
    (film / "film.yaml").write_text("name: garden\n", encoding="utf-8")
    for n in (1, 2):
        (film / "versions" / f"garden-v0{n}.mp4").write_bytes(b"x" * 10)
    lb = tmp / "projects" / pid / "lightbox"
    lb.mkdir()
    (lb / "media.yaml").write_text("media:\n  - {id: rose, kind: photo, file: rose.jpg}\n  - {id: walk, kind: video, file: walk.mp4}\n", encoding="utf-8")
    for c in (["init", "-q"], ["remote", "add", "origin", "https://github.com/alex-berg/alex-heim.git"]):
        subprocess.run(["git", "-C", str(tmp), *c], check=True, capture_output=True)
    return tmp


class Memory:
    """A bucket in memory, reached the way the links reach R2."""

    def __init__(self):
        self.files = {}

    def pull(self, path):
        return f"mem://{path}"

    def push(self, path, ctype):
        return f"mem://{path}#{ctype}"

    def put(self, url, data, ctype):
        path, _, signed_type = url[len("mem://"):].partition("#")
        assert signed_type == ctype, "the type sent is the type signed"
        self.files[path] = data

    def get_json(self, url):
        d = self.files.get(url[len("mem://"):])
        return json.loads(d) if d else {}


class Signature(unittest.TestCase):
    def test_the_aws_example(self):
        # AWS's own example of a presigned GET (Signature Version 4, "Authenticating Requests: Using Query Parameters").
        url = publish.presign("GET", "examplebucket.s3.amazonaws.com", "/test.txt", "us-east-1", "AKIAIOSFODNN7EXAMPLE",
                              "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY", 86400, now=dt.datetime(2013, 5, 24, tzinfo=dt.timezone.utc))
        self.assertTrue(url.endswith("X-Amz-Signature=aeeed9bbccd4d02ee5c0109b86d86835f995330da4c265957d157751f604d404"), url)

    def test_an_upload_signs_its_type(self):
        url = publish.presign("PUT", "acc.eu.r2.cloudflarestorage.com", "/b/o/r/p/å b.mp4", "auto", "k", "s", 900, "video/mp4")
        self.assertIn("/b/o/r/p/%C3%A5%20b.mp4?", url)
        self.assertIn("X-Amz-SignedHeaders=content-type%3Bhost", url)
        self.assertIn("X-Amz-Expires=900", url)


class Paths(unittest.TestCase):
    def test_only_paths_in_the_repo_and_never_the_airlock(self):
        self.assertEqual(publish.storage_path("projects/p/film/f/review/v2.mp4"), "projects/p/film/f/review/v2.mp4")
        for bad in ["", "/a", "a/../b", "a//b", ".git/x", ".heimai/airlock/raw.mov", "a\\b"]:
            with self.assertRaises(ValueError, msg=bad):
                publish.storage_path(bad)

    def test_only_what_was_made_for_review_goes_up(self):
        with self.assertRaises(ValueError):
            publish.made_here(Path(tempfile.gettempdir()) / "original.mov")
        publish.made_here(server.CACHE / "review" / "x.jpg")

    def test_the_repo_is_named_by_its_github_origin(self):
        with tempfile.TemporaryDirectory() as t:
            root = make_heim(Path(t), "p")
            self.assertEqual(publish.repo_name(root), "alex-berg/alex-heim")


class DryRun(unittest.TestCase):
    def test_says_what_would_go_where_and_makes_nothing(self):
        with tempfile.TemporaryDirectory() as t:
            root = make_heim(Path(t), "p")
            r = subprocess.run([sys.executable, str(HERE / "publish.py"), "--heim", str(root), "--film", "p/garden", "--dry",
                                "--storage", "https://storage.example"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("v2: a review copy of garden-v02.mp4", r.stdout)
            for p in ["projects/p/film/garden/review/v2.mp4", "projects/p/film/garden/review/v2.jpg", "projects/p/film/garden/review/published.json"]:
                self.assertIn(f"would put {p}", r.stdout)
            self.assertNotIn("v1", r.stdout)
            self.assertIn("the storage Worker https://storage.example", r.stdout)
            r = subprocess.run([sys.executable, str(HERE / "publish.py"), "--heim", str(root), "--lightbox", "p", "--dry"],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("would put projects/p/lightbox/thumbs/walk.jpg", r.stdout)
            self.assertIn("would put projects/p/lightbox/published.json", r.stdout)

    def test_refuses_a_version_that_was_never_rendered(self):
        with tempfile.TemporaryDirectory() as t:
            root = make_heim(Path(t), "p")
            r = subprocess.run([sys.executable, str(HERE / "publish.py"), "--heim", str(root), "--film", "p/garden", "--version", "7", "--dry"],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("No render of version 7", r.stderr)


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class Publish(unittest.TestCase):
    def test_a_version_and_a_lightbox_into_the_bucket_with_their_lists(self):
        pid = f"test-{uuid.uuid4().hex[:8]}"
        try:
            with tempfile.TemporaryDirectory() as t:
                root = make_heim(Path(t), pid)
                v2 = root / "projects" / pid / "film/garden/versions/garden-v02.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=1",
                                "-f", "lavfi", "-i", "sine=duration=1", "-shortest", "-c:v", "libx264", "-c:a", "aac", str(v2)], check=True)
                media = root / "media"
                (media / "projects" / pid).mkdir(parents=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=2400x1600", "-frames:v", "1",
                                str(media / "projects" / pid / "rose.jpg")], check=True)
                heim = server.Heim(root, [], "publish", "en", media)
                bucket = Memory()
                with mock.patch.object(publish, "put", bucket.put), mock.patch.object(publish, "get_json", bucket.get_json):
                    bucket.files[f"projects/{pid}/film/garden/review/published.json"] = json.dumps({"versions": {"1": {"copy": "v1.mp4"}}}).encode()
                    publish.publish(publish.film_plan(heim, root.resolve(), pid, "garden", []), bucket, heim, pid, False, "2026-11-25T12:00:00Z")
                    publish.publish(publish.lightbox_plan(heim, root.resolve(), pid), bucket, heim, pid, False, "2026-11-25T12:00:00Z")
                base = f"projects/{pid}/"
                self.assertEqual(sorted(bucket.files), sorted([
                    base + "film/garden/review/v2.mp4", base + "film/garden/review/v2.jpg", base + "film/garden/review/published.json",
                    base + "lightbox/thumbs/rose.jpg", base + "lightbox/review/rose.jpg", base + "lightbox/published.json"]))
                film = json.loads(bucket.files[base + "film/garden/review/published.json"])
                self.assertEqual(film["versions"]["1"], {"copy": "v1.mp4"}, "what was published before stays")
                self.assertEqual(film["versions"]["2"]["copy"], "v2.mp4")
                self.assertEqual(film["versions"]["2"]["file"], "garden-v02.mp4")
                self.assertEqual((film["versions"]["2"]["width"], film["versions"]["2"]["height"]), (640, 360))
                lb = json.loads(bucket.files[base + "lightbox/published.json"])
                self.assertEqual(lb["items"]["rose"], {"thumb": "thumbs/rose.jpg", "copy": "review/rose.jpg", "time": "2026-11-25T12:00:00Z"})
                self.assertNotIn("walk", lb["items"], "a video with no file here gets no thumbnail")
                # The original never goes up: the copy is not the render's bytes.
                self.assertNotEqual(bucket.files[base + "film/garden/review/v2.mp4"], v2.read_bytes())
        finally:
            shutil.rmtree(server.CACHE / "review" / pid, ignore_errors=True)
            shutil.rmtree(server.CACHE / "lightbox" / pid, ignore_errors=True)

    def test_a_long_video_gets_a_low_resolution_preview_that_both_modes_play(self):
        # Story 4.3: the whole meeting in the lightbox, too large for the drive, plays from its preview.
        pid = f"test-{uuid.uuid4().hex[:8]}"
        try:
            with tempfile.TemporaryDirectory() as t:
                root = make_heim(Path(t), pid)
                media = root / "media"
                (media / "projects" / pid).mkdir(parents=True)
                walk = media / "projects" / pid / "walk.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1920x1080:rate=25:duration=2",
                                "-f", "lavfi", "-i", "sine=duration=2", "-shortest", "-c:v", "libx264", "-c:a", "aac", str(walk)], check=True)
                heim = server.Heim(root, [], "publish", "en", media)
                bucket = Memory()
                with mock.patch.object(publish, "put", bucket.put), mock.patch.object(publish, "get_json", bucket.get_json):
                    publish.publish(publish.lightbox_plan(heim, root.resolve(), pid), bucket, heim, pid, False, "2026-11-30T12:00:00Z")
                base = f"projects/{pid}/lightbox/"
                self.assertIn(base + "review/walk.mp4", bucket.files)
                lb = json.loads(bucket.files[base + "published.json"])
                self.assertEqual(lb["items"]["walk"]["copy"], "review/walk.mp4")
                made = server.CACHE / "review" / pid / "lightbox" / "walk.mp4"
                self.assertEqual(server.probe(made).get("height"), 360)
                # The work mode plays the same preview once the original is past the play limit.
                with mock.patch.object(server, "PLAY_LIMIT", 1):
                    rec = heim.item(pid, heim.find_item(pid, "walk"))
                self.assertEqual(rec["play"], "preview")
                self.assertEqual(heim.preview_of(pid, "walk"), made)
        finally:
            shutil.rmtree(server.CACHE / "review" / pid, ignore_errors=True)
            shutil.rmtree(server.CACHE / "lightbox" / pid, ignore_errors=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
