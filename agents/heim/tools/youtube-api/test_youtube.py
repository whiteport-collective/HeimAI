"""Tests for youtube-api: the API client on recorded responses, and YouTube Reader's fixed steps. No network, no key.

  python -m unittest test_youtube        (in this folder)
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import youtube  # noqa: E402
import reader  # noqa: E402

DATA = HERE / "testdata"
API = DATA / "api"
ACCOUNT = "Northwind Pottery"
POST = "2026-12-01-youtube-wheel-basics"
OLD = "2026-09-01-youtube-glaze-firing-day"
CSV_HEADER = "seen,at,kind,by,name,profile,id,count,state,text,link"
KEY = "2026/12/" + POST


def run(fn, argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = fn(argv)
    return code, out.getvalue(), err.getvalue()


class VideoId(unittest.TestCase):
    def test_forms(self):
        for value in ("Np0tWheel01", "https://www.youtube.com/watch?v=Np0tWheel01&t=30s", "https://youtu.be/Np0tWheel01",
                      "https://www.youtube.com/shorts/Np0tWheel01", "https://youtube.com/live/Np0tWheel01?si=x"):
            self.assertEqual(youtube.video_id(value), "Np0tWheel01", value)

    def test_not_a_video(self):
        for value in ("", "https://www.youtube.com/@northwindpottery", "short"):
            with self.assertRaises(youtube.YouTubeError):
                youtube.video_id(value)


class Client(unittest.TestCase):
    def setUp(self):
        self.c = youtube.Client(fixtures=API)

    def test_video(self):
        v = youtube.get_video(self.c, "https://www.youtube.com/watch?v=Np0tWheel01")
        self.assertEqual((v["title"], v["published"], v["views"], v["likes"], v["comments"]),
                         ("Wheel throwing basics: centring your first bowl", "2026-12-01T17:00:00Z", 1843, 97, 11))
        self.assertEqual(self.c.units, 1)

    def test_video_gone(self):
        with self.assertRaisesRegex(youtube.YouTubeError, "no public video"):
            youtube.get_video(self.c, "Np0tGone000")

    def test_comments_all_pages_and_replies(self):
        out = youtube.get_comments(self.c, "Np0tWheel01")
        ids = [t["id"] for t in out["comments"]]
        self.assertEqual(ids, ["UgzPraise0001", "UgzSpam00002", "UgzQuestion03", "UgzPodcast04", "UgzOwnNote05", "UgxExisting01"])
        q = out["comments"][2]
        # the thread carried one of two replies, so comments.list gave both
        self.assertEqual([r["id"] for r in q["replies"]], ["UgzQuestion03.r1", "UgzQuestion03.r2"])
        self.assertEqual(q["replies"][0]["parent"], "UgzQuestion03")
        self.assertEqual(q["author"], {"name": "Ben Okoro", "channel_id": "UCbenOkoro00000000000001", "handle": "@benokoro",
                                       "address": "https://www.youtube.com/channel/UCbenOkoro00000000000001"})
        self.assertEqual(q["link"], "https://www.youtube.com/watch?v=Np0tWheel01&lc=UgzQuestion03")
        self.assertEqual((out["pages"], out["more"], self.c.units), (2, False, 3))

    def test_comments_since(self):
        out = youtube.get_comments(self.c, "Np0tWheel01", since="2026-12-09T12:00")
        rows = {t["id"]: (t["new"], [r["id"] for r in t["replies"]]) for t in out["comments"]}
        self.assertEqual(rows, {"UgzPraise0001": (True, []), "UgzSpam00002": (True, []),
                                "UgzQuestion03": (False, ["UgzQuestion03.r2"]), "UgxExisting01": (False, ["UgxExisting01.r2"])})

    def test_comments_disabled(self):
        out = youtube.get_comments(self.c, "Np0tQuiet03")
        self.assertTrue(out["disabled"])
        self.assertEqual(out["comments"], [])

    def test_quota(self):
        with self.assertRaisesRegex(youtube.YouTubeError, "403 quotaExceeded"):
            youtube.get_video(self.c, "Np0tQuota04")

    def test_http_error_never_shows_the_key(self):
        body = json.dumps({"error": {"code": 400, "message": "API key not valid: key=AIzaFAKEFAKEFAKE",
                                     "errors": [{"reason": "badRequest"}]}}).encode()
        err = urllib.error.HTTPError("https://x?key=AIzaFAKEFAKEFAKE", 400, "Bad", {}, io.BytesIO(body))
        c = youtube.Client(key="AIzaFAKEFAKEFAKE")
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(youtube.YouTubeError) as e:
                youtube.get_video(c, "Np0tWheel01")
        self.assertNotIn("AIzaFAKEFAKEFAKE", str(e.exception))
        self.assertIn("400 badRequest", str(e.exception))

    def test_no_key(self):
        env = {k: v for k, v in os.environ.items() if k not in (youtube.KEY_ENV, youtube.FIXTURES_ENV)}
        env["HEIM_YOUTUBE_RERUN"] = "1"  # never the device's keys in a test
        with mock.patch.dict(os.environ, env, clear=True):
            code, out, err = run(youtube.main, ["video", "Np0tWheel01"])
        self.assertEqual(code, 2)
        self.assertIn("YouTube Data API key (Heim)", err)

    def test_cli_prints_json_with_units(self):
        code, out, _ = run(youtube.main, ["--fixtures", str(API), "video", "Np0tWheel01"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["units"], 1)


class WatchPlan(unittest.TestCase):
    RULES = {"watch": {"daily": 14, "weekly": 60}}

    def due(self, posted, last="", watch=None, today="2026-12-10", listed=False):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        rec = tmp / f"{posted}-youtube-a-film.md"
        rec.write_text("---\n---\n", encoding="utf-8")
        if last:
            rec.with_suffix(".csv").write_text(f"{CSV_HEADER}\n{last},,views,,,,,1,,,\n", encoding="utf-8")
        meta = {"watch": watch} if watch is not None else {}
        return reader.is_due(rec, meta, self.RULES, date.fromisoformat(today), listed)

    def test_daily(self):
        self.assertTrue(self.due("2026-12-01")[0])
        self.assertTrue(self.due("2026-12-01", last="2026-12-09T08:00")[0])
        self.assertFalse(self.due("2026-12-01", last="2026-12-10T07:00")[0])

    def test_weekly(self):
        self.assertTrue(self.due("2026-11-01", last="2026-12-03T08:00")[0])
        read, why = self.due("2026-11-01", last="2026-12-06T08:00")
        self.assertFalse(read)
        self.assertIn("next in 3 days", why)

    def test_let_go(self):
        read, why = self.due("2026-09-01", last="2026-10-31T08:00")
        self.assertFalse(read)
        self.assertIn("let go", why)

    def test_listed_inside_and_past_the_plan(self):
        self.assertTrue(self.due("2026-11-01", last="2026-12-09T08:00", listed=True)[0])
        self.assertFalse(self.due("2026-09-01", listed=True)[0])

    def test_post_changes_or_stops_its_plan(self):
        self.assertEqual(self.due("2026-12-01", watch="stop"), (False, "its watch plan says stop"))
        self.assertTrue(self.due("2026-09-01", watch={"weekly": 120})[0])
        with self.assertRaises(reader.ReaderError):
            self.due("2026-12-01", watch={"hourly": 3})


class Reader(unittest.TestCase):
    """The whole path on a copy of the made-up project: plan, read, the worker's judgment (judged.json), write."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(DATA / "heim", self.tmp / "heim")
        self.project = self.tmp / "heim" / "projects" / "pottery"
        self.rules = self.tmp / "heim" / "ravens" / "accounts" / "youtube-northwind-pottery.md"
        self.posts = self.project / "marketing" / "posts"
        self.rec = self.posts / KEY
        self.post = self.rec.with_suffix(".md")      # the record
        self.csv = self.rec.with_suffix(".csv")
        self.cases = self.rec                        # the folder of case files
        self.order = ["--project", str(self.project), "--rules", str(self.rules), "--account", ACCOUNT]

    def r(self, *args, now="2026-12-10T08:00"):
        return run(reader.main, ["--now", now, *args])

    def test_plan(self):
        code, out, _ = self.r("plan", *self.order, "--posts", "due")
        self.assertEqual(code, 0)
        self.assertEqual([(p["post"], p["read"]) for p in json.loads(out)], [(OLD, False), (POST, True)])

    def test_read(self):
        out_file = self.tmp / "reading.json"
        code, out, err = self.r("read", *self.order, "--posts", "due", "--fixtures", str(API), "--out", str(out_file))
        self.assertEqual(code, 0, err)
        reading = json.loads(out_file.read_text(encoding="utf-8"))
        items = reading["posts"][0]["comments"]
        self.assertEqual([c["id"] for c in items], ["UgzPraise0001", "UgzSpam00002", "UgzQuestion03", "UgzQuestion03.r1",
                                                    "UgzQuestion03.r2", "UgzPodcast04", "UgxExisting01.r2"])
        spam = items[1]
        self.assertEqual((spam["type"], spam["typed_by"]), ("spam", "sender rule"))
        self.assertEqual(items[0]["type"], "")
        self.assertEqual(reading["posts"][0]["numbers"], {"views": 1843, "likes": 97, "comments": 11})
        self.assertEqual(reading["units"], 4)
        self.assertIn(f"{OLD}: let go", out)
        self.assertIn("UgzOwnNote05 is the account's own", out)

    def test_write_matches_the_answer_key(self):
        code, out, err = self.r("write", str(DATA / "judged.json"), *self.order)
        self.assertEqual(code, 0, err)
        expected = DATA / "expected" / KEY
        for path in sorted(expected.rglob("*")):
            if path.is_file():
                got = self.cases / path.relative_to(expected)
                self.assertEqual(got.read_text(encoding="utf-8"), path.read_text(encoding="utf-8"), path.name)
        self.assertEqual(sorted(p.name for p in self.cases.iterdir()), sorted(p.name for p in expected.iterdir()))
        self.assertEqual(self.csv.read_text(encoding="utf-8"),
                         (DATA / "expected" / (KEY + ".csv")).read_text(encoding="utf-8"))
        self.assertIn("written: numbers 1, cases 4, replies 3", out)
        self.assertIn("unknown: no rule fits", out)
        self.assertIn("question: an answer to propose", out)
        self.assertIn("the case is done, so the coordinator looks again", out)
        self.assertIn(f"- a reply on a done case: look again · marketing/posts/{KEY}/UgxExisting01.md", out)

    def test_write_twice_writes_nothing_twice(self):
        self.r("write", str(DATA / "judged.json"), *self.order)
        before = {p: p.read_text(encoding="utf-8") for p in self.posts.rglob("*") if p.is_file()}
        code, out, _ = self.r("write", str(DATA / "judged.json"), *self.order)
        self.assertEqual(code, 0)
        self.assertIn("nothing new to write", out)
        self.assertNotIn("for the coordinator", out)
        self.assertEqual(before, {p: p.read_text(encoding="utf-8") for p in self.posts.rglob("*") if p.is_file()})

    def test_a_case_is_never_rewritten(self):
        self.r("write", str(DATA / "judged.json"), *self.order)
        case = self.cases / "UgzPraise0001.md"
        case.write_text(case.read_text(encoding="utf-8").replace("status: proposed", "status: approved"), encoding="utf-8")
        self.r("write", str(DATA / "judged.json"), *self.order, now="2026-12-11T08:00")
        self.assertIn("status: approved", case.read_text(encoding="utf-8"))

    def judged(self, change):
        reading = json.loads((DATA / "judged.json").read_text(encoding="utf-8"))
        change(reading)
        path = self.tmp / "judged.json"
        path.write_text(json.dumps(reading), encoding="utf-8")
        return str(path)

    def test_write_refuses_an_unjudged_reading(self):
        def spoil(r):
            items = r["posts"][0]["comments"]
            items[0]["type"] = "compliment"
            items[2]["topics"] = []
            items[3]["summary"] = ""
        code, _, err = self.r("write", self.judged(spoil), *self.order)
        self.assertEqual(code, 1)
        self.assertIn("type 'compliment' is not one of the rules' types", err)
        self.assertIn("comment UgzQuestion03: topics", err)
        self.assertIn("comment UgzQuestion03.r1: no summary", err)
        self.assertFalse((self.cases / "UgzPraise0001.md").exists())
        self.assertEqual(len(self.csv.read_text(encoding="utf-8").splitlines()), 4)

    def test_check_only(self):
        code, out, _ = self.r("write", str(DATA / "judged.json"), *self.order, "--check")
        self.assertEqual(code, 0)
        self.assertIn("ready to write", out)
        self.assertFalse((self.cases / "UgzPraise0001.md").exists())

    def test_another_account_is_refused(self):
        code, _, err = self.r("plan", "--project", str(self.project), "--rules", str(self.rules), "--account", "Other Channel",
                              "--posts", "due")
        self.assertEqual(code, 1)
        self.assertIn("the rules are for 'Northwind Pottery'", err)

    def test_a_listed_post_of_another_account_is_refused(self):
        rec = self.post
        rec.write_text(rec.read_text(encoding="utf-8").replace('account: "Northwind Pottery"', 'account: "Other"')
                       .replace('channel: "youtube-northwind-pottery"', 'channel: "youtube-other"'), encoding="utf-8")
        code, _, err = self.r("plan", *self.order, "--posts", POST)
        self.assertEqual(code, 1)
        self.assertIn("not of youtube 'Northwind Pottery'", err)

    def test_only_the_channels_youtube_posts_are_due(self):
        posts = self.posts / "2026" / "12"
        other = posts / "2026-12-02-linkedin-wheel-basics.md"   # another channel's post in the same posts/ folder
        (other).write_text('---\naddress: "https://example.org/p/1"\nchannel: "linkedin-northwind-pottery"\n'
                                       'platform: "linkedin"\naccount: "Northwind Pottery"\nstatus: watching\n---\n', encoding="utf-8")
        old = posts / "2026-12-03-youtube-no-channel.md"   # a record from before channel: was written: platform and account
        old.write_text('---\naddress: "https://www.youtube.com/watch?v=Np0tWheel01"\nplatform: "youtube"\n'
                                     'account: "Northwind Pottery"\nstatus: watching\n---\n', encoding="utf-8")
        stray = self.project / "marketing" / "youtube" / "2026-12-04-old-layout"   # the layout before 2026-12-14 is not read
        stray.mkdir(parents=True)
        shutil.copy(self.post, stray / "post.md")
        legacy = self.posts / "2026-12-05-youtube-one-folder"   # the one-folder post layout before HEI-374 is not read
        legacy.mkdir()
        shutil.copy(self.post, legacy / "post.md")
        code, out, _ = self.r("plan", *self.order, "--posts", "due")
        self.assertEqual(code, 0)
        self.assertEqual([p["post"] for p in json.loads(out)], [OLD, POST, "2026-12-03-youtube-no-channel"])

    def test_discovery_reads_posts_yyyy_mm_only(self):
        self.assertEqual([r.stem for r in reader.post_records(reader.project_of(str(self.project)), ACCOUNT, "due")[0]],
                         [OLD, POST])

    def test_csv_has_the_header_and_the_comment_rows_once(self):
        self.r("write", str(DATA / "judged.json"), *self.order)
        lines = self.csv.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], CSV_HEADER)
        import csv as _csv
        rows = list(_csv.DictReader(self.csv.open(encoding="utf-8", newline="")))
        comments = [r for r in rows if r["kind"] in ("comment", "reply") and r["id"]]
        self.assertEqual(len(comments), len({r["id"] for r in comments}))
        self.assertIn("UgzPraise0001", {r["id"] for r in comments})
        self.assertEqual([r["count"] for r in rows if r["kind"] == "views"], ["1502", "1843"])

    def test_the_same_reading_time_adds_no_second_views_row(self):
        self.r("write", str(DATA / "judged.json"), *self.order)
        n = len(self.csv.read_text(encoding="utf-8").splitlines())
        self.r("write", str(DATA / "judged.json"), *self.order)
        self.assertEqual(len(self.csv.read_text(encoding="utf-8").splitlines()), n)

    def test_bad_rules(self):
        self.rules.write_text(self.rules.read_text(encoding="utf-8").replace("action: like", "action: answer"), encoding="utf-8")
        code, _, err = self.r("plan", *self.order, "--posts", "due")
        self.assertEqual(code, 1)
        self.assertIn("types.praise: needs `what` and `action`", err)

    def test_marketing_key_in_the_project_floor_plan(self):
        (self.project / "heim.yaml").write_text("heim: 1\nname: Pottery school\nmarketing: comms/\n", encoding="utf-8")
        shutil.move(str(self.project / "marketing"), str(self.project / "comms"))
        code, out, _ = self.r("plan", *self.order, "--posts", "due")
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)), 2)

    def test_marketing_key_in_the_project_feature_yaml_before_the_floor_plan(self):
        (self.project / "heim.yaml").write_text("heim: 1\nname: Pottery school\nmarketing: comms/\n", encoding="utf-8")
        (self.project / "feature.yaml").write_text("feature: Pottery school\nmarketing: 03-social-media/\n", encoding="utf-8")
        shutil.move(str(self.project / "marketing"), str(self.project / "03-social-media"))
        code, out, _ = self.r("plan", *self.order, "--posts", "due")
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)), 2)


if __name__ == "__main__":
    unittest.main()
