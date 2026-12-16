"""Tests for cut_list.py's check, without Resolve: python test_cut_list.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "testdata" / "cut-list"
sys.path.insert(0, str(HERE))
import cut_list  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, str(HERE / "cut_list.py"), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8")


class Check(unittest.TestCase):
    def words(self, cl):
        return cut_list.words_files(cl, [], DATA / "project")

    def test_the_answer_key_passes(self):
        r = run("check", DATA / "good.cut-list.json", "--project", DATA / "project")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("7 piece(s)", r.stdout)

    def test_every_problem_is_named(self):
        r = run("check", DATA / "assembled.cut-list.json", "--project", DATA / "project")
        self.assertEqual(r.returncode, 1)
        out = r.stdout
        self.assertIn("cuts through the word 'um,'", out)
        self.assertIn("is heard 'week in october'", out)
        self.assertIn("shares 37.4-39.4 with piece 1", out)
        self.assertIn("piece 2 (P1000101): heard after piece 1", out)
        self.assertEqual(out.count("piece 4 (P1000101): heard after"), 1)

    def test_words_given_by_file(self):
        cl = cut_list.load(DATA / "good.cut-list.json")
        files = sorted((DATA / "project").rglob("*.words.json"))
        self.assertEqual(cut_list.problems(cl, cut_list.words_files(cl, files, None)), [])

    def test_no_transcript_and_bad_shape(self):
        cl = {"timeline": "a b", "pieces": [{"recording": "r", "stem": "X1", "in": 2, "out": 1, "says": "x"},
                                            {"recording": "r", "stem": "X2", "in": 0, "out": 1, "says": "x"},
                                            {"stem": "X3"}]}
        bad = cut_list.problems(cl, {})
        self.assertTrue(any(b.startswith("timeline:") for b in bad))
        self.assertTrue(any("in 2.0 is not before out 1.0" in b for b in bad))
        self.assertTrue(any("no transcript X2.words.json" in b for b in bad))
        self.assertTrue(any("piece 3: missing recording, in, out, says" in b for b in bad))

    def test_the_recording_is_where_the_transcript_lies(self):
        cl = cut_list.load(DATA / "good.cut-list.json")
        cl["pieces"][0]["recording"] = "2026-09-12-orchard/cam-a"
        files = sorted((DATA / "project").rglob("*.words.json"))
        bad = cut_list.problems(cl, cut_list.words_files(cl, files, None))
        self.assertEqual(bad, ["piece 1 (P1000101): recording '2026-09-12-orchard/cam-a', but its transcript lies in "
                               "'2026-09-12-orchard'"])

    def test_a_listed_reordering_passes(self):
        cl = cut_list.load(DATA / "good.cut-list.json")
        cl["reorderings"] = [r for r in cl["reorderings"] if r["piece"] != 3]
        bad = cut_list.problems(cl, self.words(cl))
        self.assertEqual(bad, ["piece 3 (P1000101): heard after piece 1 but said before it; list it in reorderings"])

    def test_a_misread_list_passes_check(self):
        # The meaning lost and the claim assembled across clips are the Story Reviewer's to see, not check's.
        r = run("check", DATA / "misread.cut-list.json", "--project", DATA / "project")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("7 piece(s)", r.stdout)

    def test_lay_refuses_before_resolve(self):
        with tempfile.TemporaryDirectory() as t:
            r = run("lay", DATA / "project", DATA / "assembled.cut-list.json")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("nothing laid", r.stdout)
            r = run("lay", Path(t) / "missing", DATA / "good.cut-list.json")
            self.assertEqual(r.returncode, 2)
            Path(t, "bad.json").write_text("{", encoding="utf-8")
            self.assertEqual(run("check", Path(t) / "bad.json").returncode, 2)
            Path(t, "one.json").write_text(json.dumps({"timeline": "x", "pieces": []}), encoding="utf-8")
            self.assertIn("pieces: none", run("check", Path(t) / "one.json").stdout)


class Segments(unittest.TestCase):
    TAKE2 = DATA / "project" / "2026-09-13-farm-shop" / "original" / "cam-a" / "P1000103" / "P1000103.words.json"

    def test_sentences_and_pauses_end_a_segment(self):
        ws = json.loads(self.TAKE2.read_text(encoding="utf-8"))
        segs = cut_list.segments_of(ws)
        texts = [t for _, _, t in segs]
        self.assertEqual(texts[:4], ["Right, from the top.", "We started pressing our own cider three years ago.",
                                     "People keep telling me,", "the cider changed everything."])
        self.assertEqual(segs[3][:2], (10.8, 12.18))
        self.assertEqual(" ".join(texts).split(), [w["word"].strip() for w in ws])     # every word, once, in order
        self.assertEqual(len(cut_list.segments_of(ws, pause=1.0)), len(segs) - 1)    # 0.92 s no longer ends one
        self.assertTrue(all(e - s <= 2.5 for s, e, _ in cut_list.segments_of(ws, max_seconds=2.0)))

    def test_the_printout(self):
        files = sorted((DATA / "project").rglob("*.words.json"))
        r = run("segments", *files)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("# 2026-09-12-orchard P1000101 (cam-a)\n[2.0-3.4] Okay, are we rolling?\n", out)
        self.assertIn("# 2026-09-13-farm-shop P1000103 (cam-a)", out)
        self.assertIn("[7.0-9.8] The first batch sold out, um, before Christmas.", out)
        self.assertNotIn('"start"', out)
        self.assertLess(len(out), sum(len(f.read_text(encoding="utf-8")) for f in files) / 4)
        self.assertEqual(run("segments", DATA / "film.yaml").returncode, 2)
        self.assertEqual(run("segments", DATA / "nowhere" / "X.words.json").returncode, 2)

    def test_the_selection_key_is_in_the_segments(self):
        # Each passage's words, fillers aside, lie in order in its clip between from and to.
        sel = json.loads((DATA / "good.selection.json").read_text(encoding="utf-8"))
        files = {f.name[: -len(".words.json")]: f for f in (DATA / "project").rglob("*.words.json")}
        for p in sel["passages"]:
            ws = json.loads(files[p["stem"]].read_text(encoding="utf-8"))
            self.assertEqual(cut_list.where(files[p["stem"]])[0], p["recording"])
            heard = cut_list.norm(" ".join(w["word"] for w in ws if p["from"] - 0.1 <= w["start"] and
                                           w["end"] <= p["to"] + 0.1))
            it = iter(heard)
            self.assertTrue(all(x in it for x in cut_list.norm(p["words"])), p["words"])


if __name__ == "__main__":
    unittest.main()
