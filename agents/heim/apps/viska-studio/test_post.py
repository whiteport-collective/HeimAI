"""Tests for the Post button (Agents Quarters story 4.5): the production and whether it is finished, the accounts from
the ravens' instructions, the record written, committed and pushed, the ping, and the refusals. Standard library and PyYAML.

    python agents/heim/apps/viska-studio/test_post.py
"""
import datetime as dt, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import post, server  # noqa: E402

PID = "2026-12-01-garden"
NOW = dt.datetime(2026, 12, 9, 10, 0).astimezone()


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout


def make_heim(tmp: Path, *, ravens=True, follow=True, status="approved") -> Path:
    """A Heim with one project (a delivery and a film), the ravens' instructions in it, and a bare origin to push to."""
    root = tmp / "alex-heim"
    (root / ".heimai").mkdir(parents=True)
    (root / ".heimai/heimai.yaml").write_text("heimai: 2\nname: Alex\nprojects: projects/\n", encoding="utf-8")
    proj = root / "projects" / PID
    (proj / "lightbox").mkdir(parents=True)
    (proj / "lightbox/media.yaml").write_text("media: []\n", encoding="utf-8")
    (proj / "lightbox/delivery.yaml").write_text(
        "deliveries:\n"
        f"  - {{id: teaser, title: The garden teaser, status: {status}, file: teaser.mp4, campaign: spring}}\n"
        "  - {id: long, title: The long cut, status: to make}\n", encoding="utf-8")
    film = proj / "film" / "walk"
    (film / "versions").mkdir(parents=True)
    (film / "film.yaml").write_text("name: walk\ntitle: The walk\n", encoding="utf-8")
    (film / "versions" / "walk-v01.mp4").write_bytes(b"x")
    if ravens:
        (root / ".heimai/ravens").mkdir()
        projects = f"  - key: garden\n    path: projects/{PID}\n" if follow else "  - key: other\n    path: projects/other\n"
        (root / ".heimai/ravens/instructions.md").write_text(
            "---\npace: 4h\nprofiles:\n"
            f"  - platform: linkedin\n    account: Alex Example\n    projects: [{'garden' if follow else 'other'}]\n"
            "  - platform: instagram\n    account: alex.example\n    projects: []\n"
            f"projects:\n{projects}---\n", encoding="utf-8")
    bare = tmp / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "t@example.org")
    git(root, "config", "user.name", "Test")
    git(root, "remote", "add", "origin", str(bare))
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "start")
    git(root, "push", "-q", "-u", "origin", "main")
    return root


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.pings = []

    def heim(self, **kw):
        self.root = make_heim(self.tmp, **kw)
        self.h = server.Heim(self.root, [], "alex", "en")
        return self.h

    def ping(self, title, desc):
        self.pings.append((title, desc))
        return "HEI-900"

    def click(self, body, delivery="teaser", film=None, **kw):
        prod = self.h.production(PID, delivery, film)
        return post.approve(studio_root=self.root, project_dir=self.h.project_dir(PID), production=prod["key"], prod=prod,
                            body=body, user="alex", ravens_heim=None, ping=kw.pop("ping", self.ping), now=NOW, **kw)


class Production(Base):
    def test_a_delivery_approved_is_finished_one_to_make_is_not(self):
        h = self.heim()
        self.assertTrue(h.production(PID, "teaser")["finished"])
        self.assertEqual(h.production(PID, "teaser")["campaign"], "spring")
        self.assertFalse(h.production(PID, "long")["finished"])
        self.assertIsNone(h.production(PID, "nothing"))

    def test_a_film_is_finished_when_its_latest_version_is_approved(self):
        h = self.heim()
        self.assertFalse(h.production(PID, film="walk")["finished"])
        h.add_event(h.film_dir(PID, "walk"), {"type": "approve", "version": 1, "value": True})
        self.assertTrue(h.production(PID, film="walk")["finished"])


class Options(Base):
    def test_the_accounts_are_the_profiles_listing_the_project(self):
        h = self.heim()
        o = post.options(self.root, h.project_dir(PID), f"{PID}/teaser", None)
        self.assertEqual(o["accounts"], [{"platform": "linkedin", "account": "Alex Example"}])
        self.assertIsNone(o["reason"])

    def test_a_project_the_ravens_do_not_follow_says_so(self):
        h = self.heim(follow=False)
        o = post.options(self.root, h.project_dir(PID), f"{PID}/teaser", None)
        self.assertEqual(o["accounts"], [])
        self.assertIn("do not follow", o["reason"])

    def test_no_instructions_anywhere_says_so(self):
        h = self.heim(ravens=False)
        o = post.options(self.root, h.project_dir(PID), f"{PID}/teaser", None)
        self.assertIn("ravens_heim", o["reason"])

    def test_the_owners_heim_elsewhere_is_found_by_ravens_heim(self):
        h = self.heim(ravens=False)
        owner = self.tmp / "owner-heim"
        (owner / ".heimai/ravens").mkdir(parents=True)
        (owner / ".heimai/heimai.yaml").write_text("heimai: 2\nname: Owner\n", encoding="utf-8")
        (owner / ".heimai/ravens/instructions.md").write_text(
            "---\nprofiles:\n  - {platform: linkedin, account: Alex Example, projects: [garden]}\n"
            f"projects:\n  - {{key: garden, heim: alex-heim, path: projects/{PID}}}\n---\n", encoding="utf-8")
        o = post.options(self.root, h.project_dir(PID), f"{PID}/teaser", str(owner))
        self.assertEqual(o["project"], "garden")
        self.assertEqual(len(o["accounts"]), 1)


class Click(Base):
    BODY = {"platform": "linkedin", "account": "Alex Example", "when": "now", "text": "The garden is in bloom."}

    def test_the_click_writes_the_record_commits_pushes_and_pings_hugin(self):
        self.heim()
        out = self.click(self.BODY)
        rec = self.root / "projects" / PID / "marketing/posts/2026/12/2026-12-09-linkedin-the-garden-teaser.md"
        self.assertEqual(out["record"], f"alex-heim:projects/{PID}/marketing/posts/2026/12/2026-12-09-linkedin-the-garden-teaser.md")
        meta, body = post.R.front(rec)
        self.assertEqual(meta["status"], "approved")
        self.assertEqual((meta["channel"], meta["platform"], meta["account"]), ("linkedin-alex-example", "linkedin", "Alex Example"))
        self.assertEqual(meta["address"], "")
        self.assertEqual(meta["approved_by"], "alex")
        self.assertTrue(meta["approved"].startswith("2026-12-09T10:00"))
        self.assertEqual((meta["when"], meta["campaign"], meta["production"]), ("now", "spring", f"{PID}/teaser"))
        self.assertEqual(meta["media"], "teaser.mp4")
        self.assertIn("The garden is in bloom.", body)
        self.assertTrue(out["pushed"])
        self.assertEqual(out["issue"], "HEI-900")
        shown = git(self.root, "show", "--name-only", "origin/main")
        self.assertIn("marketing/posts/2026/12/2026-12-09-linkedin-the-garden-teaser.md", shown)
        self.assertIn("marketing/posts/2026/12/2026-12-09-linkedin-the-garden-teaser.csv", shown)
        self.assertEqual(rec.with_suffix(".csv").read_text(encoding="utf-8"), "seen,at,kind,by,name,profile,id,count,state,text,link" + chr(10))
        title, desc = self.pings[0]
        self.assertEqual(title, "Post: The garden teaser on linkedin Alex Example")
        self.assertIn("the approval of this post", desc)
        self.assertIn(out["record"], desc)
        self.assertIn("`.heimai/paperclip/hugin.md`", desc)

    def test_only_the_record_is_committed(self):
        self.heim()
        (self.root / "notes.md").write_text("half done\n", encoding="utf-8")
        git(self.root, "add", "notes.md")
        self.click(self.BODY)
        self.assertNotIn("notes.md", git(self.root, "show", "--name-only", "HEAD"))
        self.assertIn("A  notes.md", git(self.root, "status", "--short"))

    def test_a_time_to_come_names_the_folder_and_the_title(self):
        self.heim()
        out = self.click({**self.BODY, "when": "2026-12-12T09:30"})
        self.assertEqual(out["when"], "2026-12-12T09:30")
        self.assertIn("/marketing/posts/2026/12/2026-12-12-linkedin-", out["record"])
        self.assertTrue(self.pings[0][0].endswith(" at 2026-12-12 09:30"))

    def test_refusals(self):
        self.heim()
        cases = [
            ({**self.BODY, "when": "2026-12-01T09:00"}, "teaser", 400, "passed"),
            ({**self.BODY, "when": "tomorrow"}, "teaser", 400, "when must be"),
            ({**self.BODY, "text": "  "}, "teaser", 400, "text"),
            ({**self.BODY, "platform": "instagram", "account": "alex.example"}, "teaser", 400, "not a profile"),
            (self.BODY, "long", 409, "finished"),
        ]
        for body, did, status, words in cases:
            with self.subTest(words=words):
                with self.assertRaises(post.PostError) as e:
                    self.click(body, delivery=did)
                self.assertEqual(e.exception.status, status)
                self.assertIn(words, str(e.exception))
        self.assertFalse((self.root / "projects" / PID / "marketing").exists())
        self.assertEqual(self.pings, [])

    def test_the_same_post_twice_is_refused(self):
        self.heim()
        self.click(self.BODY)
        with self.assertRaises(post.PostError) as e:
            self.click(self.BODY)
        self.assertEqual(e.exception.status, 409)
        self.assertEqual(len(self.pings), 1)

    def test_a_taken_folder_gets_2_and_only_posts_is_read(self):
        self.heim()
        marketing = self.root / "projects" / PID / "marketing"
        closed = marketing / "posts/2026/12/2026-12-09-linkedin-the-garden-teaser.md"
        closed.parent.mkdir(parents=True)
        closed.write_text(f"---\nplatform: linkedin\naccount: Alex Example\nstatus: closed\nproduction: {PID}/teaser\n---\n", encoding="utf-8")
        for stray in ("campaigns/spring/post.md", "linkedin/2026-12-01-old-layout/post.md", "posts/2026-12-01-linkedin-one-folder/post.md"):   # never a post
            (marketing / stray).parent.mkdir(parents=True)
            (marketing / stray).write_text(f"---\nplatform: linkedin\naccount: Alex Example\nstatus: approved\nproduction: {PID}/teaser\n---\n",
                                           encoding="utf-8")
        out = self.click(self.BODY)
        self.assertTrue(out["record"].endswith("/marketing/posts/2026/12/2026-12-09-linkedin-the-garden-teaser-2.md"))
        records = post.records_of(post.project_of(post.owner_of(self.root, None)[0], self.h.project_dir(PID)))
        self.assertEqual(sorted(r["folder"] for r in records),
                         ["posts/2026/12/2026-12-09-linkedin-the-garden-teaser", "posts/2026/12/2026-12-09-linkedin-the-garden-teaser-2"])
        self.assertEqual(next(r for r in records if r["folder"].endswith("-2"))["channel"], "linkedin-alex-example")

    def test_the_project_floor_plan_key_marketing_names_the_folder(self):
        self.heim()
        (self.root / "projects" / PID / "heimai.yaml").write_text("marketing: outreach/\n", encoding="utf-8")
        out = self.click(self.BODY)
        self.assertEqual(out["record"], f"alex-heim:projects/{PID}/outreach/posts/2026/12/2026-12-09-linkedin-the-garden-teaser.md")
        with self.assertRaises(post.PostError) as e:
            self.click(self.BODY)
        self.assertIn("outreach/posts/2026/12/2026-12-09-linkedin-the-garden-teaser", str(e.exception))

    def test_a_failed_push_keeps_the_commit_and_does_not_ping(self):
        self.heim()
        out = self.click(self.BODY, push=lambda repo, path, msg: "committed, but the push failed: rejected")
        self.assertFalse(out["pushed"])
        self.assertIn("push failed", out["ping"])
        self.assertEqual(self.pings, [])

    def test_a_failed_ping_is_said_and_the_record_stays(self):
        self.heim()
        def no_hugin(title, desc):
            raise post.PostError(502, "HeimAI-Dev has no agent named Hugin in Paperclip yet")
        out = self.click(self.BODY, ping=no_hugin)
        self.assertTrue(out["pushed"])
        self.assertEqual(out["issue"], "")
        self.assertIn("no agent named Hugin", out["ping"])


if __name__ == "__main__":
    unittest.main()
