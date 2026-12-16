"""Tests for offline.py's pure parts. Run: python -m unittest discover -s <this folder>"""
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offline  # noqa: E402

SESSION = "---\nsession: x\nstatus: active\noffline:\n  - G:\\My Drive\\Video\\Job 1\n  - G:\\My Drive\\Video\\Job 2\nuser: m\n---\n\n## In progress\n"


class Lists(unittest.TestCase):
    def test_block_and_inline_lists_are_read(self):
        fm, _ = offline.front_matter(SESSION)
        self.assertEqual(offline.listed(fm), ["G:\\My Drive\\Video\\Job 1", "G:\\My Drive\\Video\\Job 2"])
        self.assertEqual(offline.listed(["offline: [G:\\A, G:\\B]"]), ["G:\\A", "G:\\B"])
        self.assertEqual(offline.listed(["offline:", "user: m"]), [])

    def test_rewriting_keeps_the_other_keys(self):
        fm, _ = offline.front_matter(SESSION)
        out = offline.with_listed(fm, ["G:\\X"])
        self.assertEqual(out, ["session: x", "status: active", "offline:", "  - G:\\X", "user: m"])
        self.assertEqual(offline.with_listed(["a: 1"], []), ["a: 1", "offline:"])


class Holding(unittest.TestCase):
    def test_a_folder_is_held_by_itself_a_parent_or_a_child(self):
        self.assertTrue(offline.protected("G:\\My Drive\\Video", ["g:/my drive/video"]))
        self.assertTrue(offline.protected("G:\\My Drive\\Video\\Job 1", ["G:\\My Drive\\Video"]))
        self.assertTrue(offline.protected("G:\\My Drive\\Video", ["G:\\My Drive\\Video\\Job 1"]))
        self.assertFalse(offline.protected("G:\\My Drive\\Video2", ["G:\\My Drive\\Video"]))

    def test_the_round_frees_what_no_session_or_keep_list_holds(self):
        pinned = ["G:\\My Drive\\Video\\Job 1", "G:\\My Drive\\Old", "G:\\My Drive\\Thumbnails\\2026"]
        sessions = [(Path("a-active.md"), ["G:\\My Drive\\Video"])]
        self.assertEqual(offline.to_free(pinned, sessions, ["G:\\My Drive\\Thumbnails"]), ["G:\\My Drive\\Old"])

    def test_release_leaves_out_the_sessions_own_list(self):
        me = Path("me-active.md")
        self.assertEqual(offline.to_free(["G:\\A"], [(me, ["G:\\A"])], [], own=me), ["G:\\A"])


class Sessions(unittest.TestCase):
    def test_only_a_running_session_holds_folders(self):
        with tempfile.TemporaryDirectory() as t:
            live, old, done = Path(t) / "live-active.md", Path(t) / "old-active.md", Path(t) / "done-active.md"
            live.write_text(SESSION, encoding="utf-8")
            old.write_text(SESSION, encoding="utf-8")
            done.write_text(SESSION.replace("status: active", "status: open"), encoding="utf-8")
            past = time.time() - 5 * 86400
            os.utime(old, (past, past))
            found = offline.active_sessions([Path(t)])
            self.assertEqual([p.name for p, _ in found], ["live-active.md"])


if __name__ == "__main__":
    unittest.main()
