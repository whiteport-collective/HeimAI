import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import round as sr  # noqa: E402

INSTRUCTIONS = """---
pace: 4h
profiles:
  - platform: linkedin
    account: Alex Example
    projects: [climate, dance]
  - platform: linkedin
    account: Friends of the Wind
    projects: [wind]
projects:
  - key: climate
    path: projects/climate
    match: [climate, "#climate"]
  - key: dance
    path: projects/dance
    match: [dance, tango]
  - key: wind
    heim: wind-heim
    path: projects/linkedin
---
How Hugin and Munin work for Alex.
"""


def reading(**over):
    r = {
        "platform": "linkedin",
        "account": "Alex Example",
        "read_at": "2026-12-09T08:00",
        "posts": [{
            "address": "https://example.org/p/1",
            "published": "2026-12-08",
            "text": "Tango night on Friday, come dance with us",
            "numbers": {"views": 120, "likes": 4, "shares": 1, "comments": 1},
            "comments": [{"id": "c1", "from": {"name": "Robin Sample", "handle": "robin-sample"},
                          "received": "2026-12-08T20:00", "text": "Count me in!"}],
        }],
        "mentions": [],
    }
    r.update(over)
    return r


class Heims:
    """An owner's Heim with two projects, and a second Heim with one, in a scratch folder."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.owner = self.base / "owner-heim"
        (self.owner / "ravens").mkdir(parents=True)
        (self.owner / "heim.yaml").write_text("heim: 1\nname: Owner\ntasks:\n  - tasks/**/*.md\nravens: ravens/\n", encoding="utf-8")
        (self.owner / "ravens" / "instructions.md").write_text(INSTRUCTIONS, encoding="utf-8")
        for p in ("climate", "dance"):
            (self.owner / "projects" / p).mkdir(parents=True)
            (self.owner / "projects" / p / "brief.md").write_text(f"# {p}\n\n## Social media\n\nWarm and short.\n", encoding="utf-8")
        self.wind = self.base / "wind-heim" / "projects" / "linkedin"
        self.wind.mkdir(parents=True)
        self.readings = self.base / "readings"
        self.readings.mkdir()

    def run(self, *args, now="2026-12-09T09:00"):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = sr.main(["--heim", str(self.owner), "--now", now, *args])
        return code, out.getvalue() + err.getvalue()

    def drop(self, name, data):
        (self.readings / name).write_text(json.dumps(data), encoding="utf-8")

    def round(self, now="2026-12-09T09:00"):
        return self.run("run", "--readings", str(self.readings), "--force", now=now)

    def posts(self, project):
        return sorted((self.owner / "projects" / project / "marketing" / "posts").glob("*"))

    def queue(self):
        q = self.owner / "tasks" / "queue.md"
        return q.read_text(encoding="utf-8") if q.is_file() else ""

    def log(self):
        return (self.owner / "ravens" / "log" / "2026-12.md").read_text(encoding="utf-8")


class Placing(unittest.TestCase):
    def setUp(self):
        self.h = Heims()
        self.addCleanup(self.h.tmp.cleanup)

    def test_a_post_goes_to_the_project_whose_words_are_in_it(self):
        self.h.drop("a.json", reading())
        code, out = self.h.round()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.h.posts("climate"), [])
        [folder] = self.h.posts("dance")
        self.assertEqual(folder.name, "2026-12-08-linkedin-tango-night-on-friday-come-dance")
        meta, _ = sr.front(folder / "post.md")
        self.assertEqual((meta["address"], meta["status"]), ("https://example.org/p/1", "watching"))
        self.assertEqual((meta["channel"], meta["platform"], meta["origin"]), ("linkedin-alex-example", "linkedin", "found"))
        self.assertIn("2026-12-09T08:00,120,4,1,1", (folder / "numbers.csv").read_text(encoding="utf-8"))
        case, body = sr.front(folder / "comments" / "c1.md")
        self.assertEqual((case["status"], case["from"]["handle"], case["channel"]), ("new", "robin-sample", "linkedin"))
        self.assertTrue(body.startswith("Count me in!"))
        self.assertIn("## Proposal", body)
        self.assertIn("· dance · owner-heim:projects/dance/marketing/posts/2026-12-08-linkedin-", self.h.log())
        self.assertIn("round done: posts 1, records 1, numbers 1, cases 1, asked 0", self.h.log())
        self.assertFalse((self.h.readings / "a.json").exists())
        self.assertTrue((self.h.readings / "done" / "a.json").exists())

    def test_a_taken_folder_gets_a_number(self):
        post = reading()["posts"][0]
        self.h.drop("a.json", reading(posts=[post, post | {"address": "https://example.org/p/3", "comments": []}]))
        self.h.round()
        self.assertEqual([f.name for f in self.h.posts("dance")],
                         ["2026-12-08-linkedin-tango-night-on-friday-come-dance", "2026-12-08-linkedin-tango-night-on-friday-come-dance-2"])

    def test_only_posts_holds_post_folders(self):
        marketing = self.h.owner / "projects" / "dance" / "marketing"
        clicked = CLICKED.replace("{when}", "now").replace('address: ""', 'address: "https://example.org/p/1"')
        strays = [marketing / "campaigns" / "spring", marketing / "channels" / "linkedin-alex-example",
                  marketing / "actions" / "2026-12-10-stray",   # a folder in actions/ is never read either
                  marketing / "linkedin" / "2026-12-01-old-layout"]   # the layout before 2026-12-14 is not read either
        for stray in strays:
            (stray / "comments").mkdir(parents=True)
            (stray / "post.md").write_text(clicked, encoding="utf-8")
            (stray / "comments" / "c0.md").write_text("---\nchannel: linkedin\nstatus: new\n---\nHi\n\n## Proposal\n\n## Done\n",
                                                      encoding="utf-8")
        (marketing / "campaigns" / "spring.md").write_text("---\nkind: campaign\n---\n# Spring\n", encoding="utf-8")
        # An action is one document: its message and a version per channel as sections.
        (marketing / "actions" / "2026-12-10-spring-launch.md").write_text(
            "---\nkind: action\ncampaign: spring\n---\n# Spring launch\n\n## Message\n\nSpring.\n\n## linkedin-alex-example\n\n"
            + clicked, encoding="utf-8")
        self.h.drop("a.json", reading())  # the address is the strays': still placed by its words, as a new record
        self.h.round()
        [folder] = self.h.posts("dance")
        self.assertEqual(folder.parent.name, "posts")
        self.assertIn("record written (its words)", self.h.log())
        self.assertIn("0 posts waiting", self.h.run("posts")[1])
        cases = self.h.run("cases")[1]
        self.assertIn("1 case", cases)
        self.assertNotIn("c0.md", cases)
        for stray in strays:
            code, out = self.h.run("propose", str(stray / "comments" / "c0.md"), "--text", "Hi")
            self.assertEqual(code, 1)
            self.assertIn("not a case in a project Hugin and Munin follow", out)
            code, out = self.h.run("posted", str(stray / "post.md"), "--address", "https://example.org/p/9")
            self.assertEqual(code, 1)
            self.assertIn("not a post record in a project Hugin and Munin follow", out)

    def test_a_channels_name(self):
        self.assertEqual(sr.channel_name("YouTube", "Coastwind"), "youtube-coastwind")
        self.assertEqual(sr.channel_name("linkedin", "Alex Berg"), "linkedin-alex-berg")
        self.assertEqual(sr.platform_of({"channel": "linkedin-alex-berg"}), "linkedin")
        self.assertEqual(sr.platform_of({"channel": "youtube"}), "youtube")

    def test_a_profile_with_one_project_needs_no_words(self):
        self.h.drop("w.json", reading(account="Friends of the Wind"))
        self.h.round()
        [rec] = (self.h.wind / "marketing" / "posts").glob("*/post.md")
        self.assertEqual(sr.front(rec)[0]["channel"], "linkedin-friends-of-the-wind")
        self.assertEqual(self.h.posts("dance"), [])

    def test_the_record_written_at_publish_time_decides_and_is_watched(self):
        rec = self.h.owner / "projects" / "climate" / "marketing" / "posts" / "2026-12-08-linkedin-x"
        rec.mkdir(parents=True)
        (rec / "post.md").write_text('---\naddress: "https://example.org/p/1"\nplatform: linkedin\nposted_by: hugin\nstatus: posted\n---\nText\n', encoding="utf-8")
        self.h.drop("a.json", reading())  # its words say dance, its record says climate
        self.h.round()
        self.assertEqual(self.h.posts("dance"), [])
        meta, _ = sr.front(rec / "post.md")
        self.assertEqual((meta["status"], meta["posted_by"]), ("watching", "hugin"))
        self.assertTrue((rec / "comments" / "c1.md").is_file())

    def test_what_cannot_be_placed_is_asked_once_and_written_nowhere(self):
        post = reading()["posts"][0] | {"text": "Climate and dance, together", "address": "https://example.org/p/2"}
        self.h.drop("a.json", reading(posts=[post]))
        self.h.round()
        self.assertEqual(self.h.posts("climate") + self.h.posts("dance"), [])
        q = self.h.queue()
        self.assertIn("👂 Munin asks: which project is this linkedin post on Alex Example for?", q)
        self.assertIn("1 comment waiting", q)
        self.assertIn("several projects", q)
        self.h.drop("b.json", reading(posts=[post]))
        self.h.round(now="2026-12-09T14:00")
        self.assertEqual(self.h.queue().count("munin:linkedin:https://example.org/p/2"), 1)

    def test_a_profile_not_in_the_instructions_is_asked_about(self):
        self.h.drop("a.json", reading(account="Someone Else"))
        self.h.round()
        self.assertIn("is not in the instructions", self.h.queue())

    def test_a_second_reading_adds_numbers_and_never_rewrites_a_case(self):
        self.h.drop("a.json", reading())
        self.h.round()
        [folder] = self.h.posts("dance")
        case = folder / "comments" / "c1.md"
        case.write_text(case.read_text(encoding="utf-8").replace("status: new", "status: approved"), encoding="utf-8")
        self.h.drop("a.json", reading())  # the same reading again: nothing new
        self.h.round(now="2026-12-09T13:00")
        self.assertEqual(len((folder / "numbers.csv").read_text(encoding="utf-8").splitlines()), 2)
        self.h.drop("b.json", reading(read_at="2026-12-09T12:00"))
        self.h.round(now="2026-12-09T13:05")
        self.assertEqual(len((folder / "numbers.csv").read_text(encoding="utf-8").splitlines()), 3)
        self.assertIn("status: approved", case.read_text(encoding="utf-8"))

    def test_mentions_on_an_own_post_and_on_a_found_post(self):
        mentions = [
            {"id": "m1", "post": "https://example.org/p/1", "text": "@Alex see you there", "from": {"name": "Sam"}},
            {"id": "M2", "address": "https://example.org/other", "text": "Alex's climate talk was great", "received": "2026-12-09T07:00",
             "from": {"name": "Kim Doe", "handle": "kim-doe"}, "context": "A talk on the climate, with Alex Example"},
            {"id": "m3", "address": "https://example.org/other", "text": "Agreed, the climate talk!", "received": "2026-12-09T07:30"},
        ]
        self.h.drop("a.json", reading(mentions=mentions))
        self.h.round()
        [folder] = self.h.posts("dance")
        m1, _ = sr.front(folder / "comments" / "m1.md")
        self.assertEqual(m1["kind"], "mention")
        [found] = self.h.posts("climate")
        self.assertEqual(found.name, "2026-12-09-linkedin-mention-m2")
        meta, body = sr.front(found / "post.md")
        self.assertEqual((meta["origin"], meta["address"], meta["channel"], meta["status"]),
                         ("found", "https://example.org/other", "linkedin-alex-example", "watching"))
        self.assertEqual(meta["author"], {"channel": "linkedin", "name": "Kim Doe", "handle": "kim-doe"})
        self.assertIn("A talk on the climate", body)
        self.assertIn("**Mentioned in:** https://example.org/other", (found / "comments" / "M2.md").read_text(encoding="utf-8"))
        self.assertTrue((found / "comments" / "m3.md").is_file())  # the second mention of the same post: the same found post
        self.assertFalse((self.h.owner / "projects" / "climate" / "marketing" / "mentions").exists())
        self.h.drop("b.json", reading(mentions=mentions))
        self.h.round(now="2026-12-09T14:00")
        self.assertEqual(len(self.h.posts("climate")), 1)
        code, out = self.h.run("cases", "--json")
        self.assertEqual(sum(1 for c in json.loads(out) if c["project"] == "climate"), 2)

    def test_a_mention_on_a_post_with_no_address_is_written_once(self):
        mention = {"id": "m4", "text": "Climate notes, thanks to Alex", "received": "2026-12-09T07:00"}
        self.h.drop("a.json", reading(posts=[], mentions=[mention]))
        self.h.round()
        self.h.drop("b.json", reading(posts=[], mentions=[mention]))
        self.h.round(now="2026-12-09T14:00")
        [found] = self.h.posts("climate")
        self.assertEqual(found.name, "2026-12-09-linkedin-mention-m4")
        self.assertTrue((found / "comments" / "m4.md").is_file())

    def test_a_record_without_an_address_is_asked_about_first(self):
        rec = self.h.owner / "projects" / "climate" / "marketing" / "posts" / "2026-12-08-linkedin-y"
        rec.mkdir(parents=True)
        (rec / "post.md").write_text('---\naddress: ""\nplatform: linkedin\nstatus: approved\n---\n', encoding="utf-8")
        self.h.round()
        self.assertIn("Its record has no address", self.h.queue())

    def test_a_project_without_a_voice_is_asked_about(self):
        (self.h.owner / "projects" / "dance" / "brief.md").write_text("# dance\n", encoding="utf-8")
        self.h.drop("a.json", reading())
        self.h.round()
        self.assertIn("dance has no social media instructions", self.h.queue())


class Handed(unittest.TestCase):
    def setUp(self):
        self.h = Heims()
        self.addCleanup(self.h.tmp.cleanup)

    def test_a_case_handed_by_a_ping_is_taken_the_same_way(self):
        handed = self.h.base / "handed.json"
        handed.write_text(json.dumps(reading(account="Friends of the Wind")), encoding="utf-8")
        code, out = self.h.run("take", str(handed), "--issue", "HEI-1")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(list((self.h.wind / "marketing" / "posts").glob("*/comments/c1.md"))), 1)
        self.assertIn("handed case taken", self.h.log())
        self.assertIn("HEI-1 handed.json", self.h.log())


class Proposing(unittest.TestCase):
    def setUp(self):
        self.h = Heims()
        self.addCleanup(self.h.tmp.cleanup)
        self.h.drop("a.json", reading())
        self.h.round()
        [folder] = self.h.posts("dance")
        self.case = folder / "comments" / "c1.md"

    def test_the_proposal_is_written_in_the_case_marked_as_his(self):
        code, out = self.h.run("propose", str(self.case), "--text", "Wonderful, see you Friday!")
        self.assertEqual(code, 0, out)
        meta, body = sr.front(self.case)
        self.assertEqual(meta["status"], "proposed")
        self.assertIn("*Hugin's proposal, 2026-12-09 09:00.*\n\nWonderful, see you Friday!\n\n## Done", body)
        code, _ = self.h.run("propose", str(self.case), "--text", "Better: see you!")
        self.assertEqual(code, 0)
        self.assertEqual(self.case.read_text(encoding="utf-8").count("## Proposal"), 1)

    def test_a_decided_case_is_not_proposed_again(self):
        self.case.write_text(self.case.read_text(encoding="utf-8").replace("status: new", "status: approved"), encoding="utf-8")
        code, out = self.h.run("propose", str(self.case), "--text", "Other words")
        self.assertEqual(code, 1)
        self.assertIn("is approved", out)

    def test_no_proposal_without_the_projects_voice(self):
        (self.h.owner / "projects" / "dance" / "brief.md").write_text("# dance\n", encoding="utf-8")
        code, out = self.h.run("propose", str(self.case), "--text", "Hi")
        self.assertEqual(code, 1)
        self.assertIn("no social media instructions", out)
        voice = self.h.owner / "projects" / "dance" / "marketing" / "social.md"
        voice.write_text("# Social media\n\nWarm and short.\n", encoding="utf-8")
        (self.h.owner / "projects" / "dance" / "communication").mkdir()
        (self.h.owner / "projects" / "dance" / "communication" / "social.md").write_text("# Other\n", encoding="utf-8")
        self.assertEqual(sr.voice_of(sr.load_owner(str(self.h.owner), None).projects["dance"]).resolve(), voice.resolve())
        self.assertEqual(self.h.run("propose", str(self.case), "--text", "Hi")[0], 0)

    def test_a_file_outside_the_projects_is_refused(self):
        stray = self.h.base / "stray.md"
        stray.write_text("---\nstatus: new\n---\n## Proposal\n", encoding="utf-8")
        code, out = self.h.run("propose", str(stray), "--text", "Hi")
        self.assertEqual(code, 1)
        self.assertIn("not a case in a project Hugin and Munin follow", out)

    def test_cases_lists_what_waits(self):
        code, out = self.h.run("cases", "--status", "new")
        self.assertEqual(code, 0)
        self.assertIn("new       owner-heim:projects/dance/marketing/posts/2026-12-08-linkedin-", out)
        self.assertIn("1 case", out)


CLICKED = """---
address: ""
platform: "linkedin"
account: "Alex Example"
campaign: "dance"
approved_by: "alex"
approved: "2026-12-09T08:30+01:00"
posted_by: ""
status: approved
when: "{when}"
production: "2026-12-01-tango/teaser"
media: "teaser.mp4"
ordered_from: viska-studio
---
Tango night on Friday.
"""


class Posting(unittest.TestCase):
    """A post approved by a Post click in Viska Studio (Agents Quarters story 4.5): Hugin lists it, posts it and writes it."""

    def setUp(self):
        self.h = Heims()
        self.addCleanup(self.h.tmp.cleanup)

    def record(self, name="2026-12-09-linkedin-teaser", when="now", text=CLICKED):
        rec = self.h.owner / "projects" / "dance" / "marketing" / "posts" / name / "post.md"
        rec.parent.mkdir(parents=True)
        rec.write_text(text.replace("{when}", when), encoding="utf-8")
        return rec

    def test_posts_lists_the_clicked_records_and_due_only_those_whose_time_came(self):
        self.record()
        self.record("2026-12-12-linkedin-later", when="2026-12-12T09:30")
        code, out = self.h.run("posts")
        self.assertIn("2 posts waiting", out)
        code, out = self.h.run("posts", "--due")
        self.assertIn("1 post due", out)
        self.assertIn("2026-12-09-linkedin-teaser", out)
        code, out = self.h.run("posts", "--due", now="2026-12-12T09:30")
        self.assertIn("2 posts due", out)

    def test_posted_writes_the_record_at_publish_time(self):
        rec = self.record()
        code, out = self.h.run("posted", str(rec), "--address", "https://example.org/p/9", "--screenshot", "teaser-posted.png",
                               "--issue", "HEI-900")
        self.assertEqual(code, 0, out)
        meta, body = sr.front(rec)
        self.assertEqual((meta["address"], meta["posted_by"], meta["status"]), ("https://example.org/p/9", "hugin", "posted"))
        self.assertEqual(meta["approved_by"], "alex")
        self.assertIn("Tango night on Friday.", body)
        self.assertIn("Posted by Hugin on 2026-12-09 09:00; the confirmation: teaser-posted.png.", body)
        self.assertIn("posted on linkedin Alex Example: https://example.org/p/9 · HEI-900", self.h.log())
        self.assertIn("0 posts waiting", self.h.run("posts")[1])
        code, out = self.h.run("posted", str(rec), "--address", "https://example.org/p/10")
        self.assertEqual(code, 1)
        self.assertIn("never rewritten", out)

    def test_the_round_watches_it_once_posted(self):
        rec = self.record()
        self.h.run("posted", str(rec), "--address", "https://example.org/p/1")
        self.h.drop("r.json", reading())
        self.h.round()
        self.assertEqual(sr.front(rec)[0]["status"], "watching")
        self.assertTrue((rec.parent / "numbers.csv").is_file())

    def test_nothing_is_posted_without_the_click(self):
        rec = self.record(text=CLICKED.replace('approved_by: "alex"', 'approved_by: ""'))
        self.assertIn("0 posts waiting", self.h.run("posts")[1])
        code, out = self.h.run("posted", str(rec), "--address", "https://example.org/p/9")
        self.assertEqual(code, 1)
        self.assertIn("no approval", out)

    def test_a_clicked_record_is_not_asked_about(self):
        self.record()
        self.h.round()
        self.assertNotIn("Its record has no address", self.h.queue())

    def test_a_record_outside_the_projects_is_refused(self):
        rec = self.h.base / "elsewhere" / "post.md"
        rec.parent.mkdir()
        rec.write_text(CLICKED.replace("{when}", "now"), encoding="utf-8")
        code, out = self.h.run("posted", str(rec), "--address", "https://example.org/p/9")
        self.assertEqual(code, 1)
        self.assertIn("not a post record in a project Hugin and Munin follow", out)


def git(repo, *args, who="Munin"):
    subprocess.run(["git", "-C", str(repo), "-c", f"user.name={who}", "-c", "user.email=x@example.org",
                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)


class Carrying(unittest.TestCase):
    """A case approved in the glass (open-glass 3.29 AC5): Hugin checks the approval, writes its source, acts, keeps the receipt."""

    def setUp(self):
        self.h = Heims()
        self.addCleanup(self.h.tmp.cleanup)
        ins = self.h.owner / "ravens" / "instructions.md"
        ins.write_text(INSTRUCTIONS.replace("    projects: [climate, dance]\n", "    projects: [climate, dance]\n    way: api\n", 1),
                       encoding="utf-8")
        self.h.drop("a.json", reading())
        self.h.round()
        [folder] = self.h.posts("dance")
        self.case = folder / "comments" / "c1.md"
        self.h.run("propose", str(self.case), "--text", "Wonderful, see you Friday!")
        git(self.h.owner, "init", "-q")
        git(self.h.owner, "add", "-A")
        git(self.h.owner, "commit", "-q", "-m", "munin: round")
        self.shot = self.h.base / "confirmation.png"
        self.shot.write_bytes(b"\x89PNG fake")

    def approve(self, words=None, who="alex"):
        text = self.case.read_text(encoding="utf-8").replace("status: proposed", "status: approved")
        if words is not None:
            text = text.replace("Wonderful, see you Friday!", words)
        self.case.write_text(text, encoding="utf-8")
        (self.h.owner / "tasks").mkdir(exist_ok=True)
        rel = self.case.relative_to(self.h.owner).as_posix()
        (self.h.owner / "tasks" / "queue.md").write_text(
            f"- [ ] 💬 Approved for Hugin: dance · linkedin · Robin Sample: \"Count me in!\" · [c1.md]({rel}) · 2026-12-09 08:40\n",
            encoding="utf-8")
        git(self.h.owner, "commit", "-q", "-am", "glass: approved", who=who)

    def test_an_approved_answer_is_carried_out_and_marked_done(self):
        self.approve()
        code, out = self.h.run("approved")
        self.assertIn("an answer on linkedin as Alex Example through the api, on comment c1 on https://example.org/p/1", out)
        code, out = self.h.run("carry", str(self.case), "--issue", "HEI-901")
        self.assertEqual(code, 0, out)
        plan = json.loads(out[out.index("{"):])
        self.assertEqual((plan["act"], plan["text"], plan["approved_by"]), ("answer", "Wonderful, see you Friday!", "alex"))
        self.assertIn("*Approved by alex in the glass, ", self.case.read_text(encoding="utf-8"))
        code, out = self.h.run("carried", str(self.case), "--receipt", str(self.shot), "--address", "https://example.org/p/1#c9",
                               "--issue", "HEI-901", now="2026-12-09T10:00")
        self.assertEqual(code, 0, out)
        meta, body = sr.front(self.case)
        self.assertEqual(meta["status"], "done")
        self.assertIn("Carried out by Hugin, 2026-12-09 10:00: an answer on linkedin", body)
        self.assertIn("the receipt: [c1-20261209-1000.png](../receipts/c1-20261209-1000.png).", body)
        self.assertEqual((self.case.parent.parent / "receipts" / "c1-20261209-1000.png").read_bytes(), b"\x89PNG fake")
        self.assertIn("- [x] 💬 Approved for Hugin: dance", self.h.queue())
        self.assertIn("done: an answer on linkedin as Alex Example", self.h.log())
        self.assertIn("· HEI-901", self.h.log())
        code, out = self.h.run("carried", str(self.case), "--receipt", str(self.shot))
        self.assertEqual(code, 1)
        self.assertIn("is done", out)

    def test_hugins_steps_are_committed_in_his_name(self):
        self.approve()
        code, out = self.h.run("carry", str(self.case), "--commit")
        self.assertEqual(code, 0, out)
        subject = subprocess.run(["git", "-C", str(self.h.owner), "log", "-1", "--format=%s"],
                                 capture_output=True, text=True, check=True).stdout
        self.assertTrue(subject.startswith("hugin: case taken to carry out, "), subject)

    def test_a_like_is_one_act_and_no_answer_carries_nothing(self):
        self.approve(words="Like.")
        self.assertEqual(json.loads(self.h.run("approved", "--json")[1])[0]["act"], "like")
        self.assertEqual(sr.act_of("No answer: a bot."), "none")
        self.assertEqual(sr.act_of("Like it? Come Friday!"), "answer")

    def test_a_proposal_changed_after_the_approval_needs_a_new_one(self):
        self.approve()
        self.case.write_text(self.case.read_text(encoding="utf-8").replace("Friday!", "Saturday!"), encoding="utf-8")
        code, out = self.h.run("carry", str(self.case))
        self.assertEqual(code, 1)
        self.assertIn("changed after the approval", out)

    def test_an_approval_not_committed_or_not_made_is_refused(self):
        code, out = self.h.run("carry", str(self.case))
        self.assertIn("is proposed", out)
        self.case.write_text(self.case.read_text(encoding="utf-8").replace("status: proposed", "status: approved"), encoding="utf-8")
        code, out = self.h.run("carry", str(self.case))
        self.assertEqual(code, 1)
        self.assertIn("no committed approval", out)

    def test_nothing_is_done_before_the_approvals_source_is_written(self):
        self.approve()
        code, out = self.h.run("carried", str(self.case), "--receipt", str(self.shot))
        self.assertEqual(code, 1)
        self.assertIn("`carry` comes before acting", out)

    def test_no_receipt_no_done(self):
        self.approve()
        self.h.run("carry", str(self.case))
        code, out = self.h.run("carried", str(self.case), "--receipt", str(self.h.base / "missing.png"))
        self.assertEqual(code, 1)
        self.assertEqual(sr.front(self.case)[0]["status"], "approved")

    def test_the_way_is_the_owners_and_the_platforms(self):
        ins = self.h.owner / "ravens" / "instructions.md"
        self.approve(words="Like.")
        ins.write_text(ins.read_text(encoding="utf-8").replace("way: api", "way: browser"), encoding="utf-8")
        self.assertIn("needs the owner's yes to that risk", self.h.run("carry", str(self.case))[1])
        ins.write_text(ins.read_text(encoding="utf-8").replace("way: browser", 'way: browser\n    risk_accepted: "2026-12-09"'),
                       encoding="utf-8")
        self.assertEqual(self.h.run("carry", str(self.case))[0], 0)
        ins.write_text(INSTRUCTIONS, encoding="utf-8")
        self.assertIn("has no way", self.h.run("approved")[1])

    def test_instagrams_interface_cannot_like(self):
        self.assertNotIn("like", sr.API_CAN["instagram"])
        self.assertEqual(sr.API_CAN["tiktok"], set())

    def test_the_case_names_its_account(self):
        self.assertEqual(sr.front(self.case)[0]["account"], "Alex Example")


class Pace(unittest.TestCase):
    def setUp(self):
        self.h = Heims()
        self.addCleanup(self.h.tmp.cleanup)

    def test_the_round_keeps_its_own_pace(self):
        self.assertEqual(self.h.run("due")[0], 0)
        self.h.round(now="2026-12-09T09:00")
        self.assertEqual(self.h.run("due", now="2026-12-09T12:59")[0], 1)
        code, out = self.h.run("run", "--readings", str(self.h.readings), now="2026-12-09T10:00")
        self.assertIn("not due", out)
        self.assertEqual(self.h.run("due", now="2026-12-09T13:00")[0], 0)

    def test_instructions_naming_an_unlisted_project_are_refused(self):
        ins = self.h.owner / "ravens" / "instructions.md"
        ins.write_text(INSTRUCTIONS.replace("projects: [wind]", "projects: [northwind]"), encoding="utf-8")
        code, out = self.h.run("due")
        self.assertEqual(code, 1)
        self.assertIn("names projects not listed: northwind", out)

    def test_parse_pace(self):
        self.assertEqual(sr.parse_pace("30m").total_seconds(), 1800)
        self.assertEqual(sr.parse_pace("1d").days, 1)
        with self.assertRaises(sr.RoundError):
            sr.parse_pace("soon")


if __name__ == "__main__":
    unittest.main()
