"""Tests for swedbank.py on the made-up Heim in testdata/ (python -m unittest test_swedbank)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import swedbank as sb  # noqa: E402

# The answer key: what each booking in testdata/reading.json is, and the thread it lands in.
KEY = {
    ("2026-12-06", 10000): ("own", ""),
    ("2026-12-07", -4500): ("paid", "home/tasks/economy/credit-card-nordkredit.md"),
    ("2026-12-07", -2990): ("paid", "home/tasks/car/vehicle-tax.md"),
    ("2026-12-08", -212.5): ("listed", ""),
    ("2026-12-09", 8310): ("judge", ""),
    ("2026-12-06", -10000): ("paid", "company/tasks/business-economy/loan-repayment-to-sam.md"),
    ("2026-12-07", -790): ("paid", "company/tasks/business-economy/mobile-ringo.md"),
    ("2026-12-07", -1240): ("anomaly", "company/tasks/business-economy/mobile-ringo.md"),
    ("2026-12-07", -634): ("paid", "company/tasks/business-economy/broadband-fibra.md"),
    ("2026-12-07", -299): ("judge", ""),
    ("2026-12-08", 12500): ("identified", "company/tasks/business-economy/customer-invoices/2101-harbor-cafe-mugs.md"),
    ("2026-12-08", 4000): ("anomaly", ""),
    ("2026-12-08", 11400): ("judge", ""),
}
# The worker's judgment of the three it is left (references/examples.md).
JUDGED = {
    8310: ("home/tasks/economy/rent-from-alex-berg.md", "December's rent from Alex Berg", False),
    -299: ("none", "A Klarna payment for an online purchase; no thread names it", False),
    11400: ("company/tasks/business-economy/tax-account.md", "The final-tax refund for 2025 from the tax account", False),
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for part in ("home", "company"):
            shutil.copytree(HERE / "testdata" / part, self.tmp / part)
        git = ["git", "-C", str(self.tmp / "company")]
        subprocess.run(git + ["init", "-q"], check=True)
        subprocess.run(git + ["-c", "user.name=t", "-c", "user.email=t@example.com", "add", "-A"], check=True)
        subprocess.run(git + ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "start"], check=True)
        self.threads_arg = f"{self.tmp / 'home' / 'tasks'},{self.tmp / 'company' / 'tasks'}"
        self.status = self.tmp / "home" / "tasks" / "economy" / "swedbank-status.md"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def threads(self):
        return sb.load_threads(sb.folders(self.threads_arg))

    def reading(self):
        return json.loads((HERE / "testdata" / "reading.json").read_text(encoding="utf-8"))

    def rel(self, rel):
        # the company folder is a git repo here, so its threads go by the repo's name
        return rel.replace("company/tasks/", f"{(self.tmp / 'company').name}/tasks/") if rel.startswith("company/") else rel

    def judged(self):
        res = sb.match(self.reading(), self.threads())
        for a in res["accounts"]:
            for t in a["transactions"]:
                if t["status"] == "judge":
                    th, note, already = JUDGED[t["amount"]]
                    t.update(thread=self.rel(th), note=note)
        return res


class TestAmounts(unittest.TestCase):
    def test_parse_and_format(self):
        self.assertEqual(sb.parse_amount("Registered for 2026-12-28 | 7 360,60 kr"), 7360.6)
        self.assertEqual(sb.parse_amount("1 240 kr"), 1240)
        self.assertIsNone(sb.parse_amount("USD 1,051.39"))
        self.assertEqual(sb.kr(7360.6), "7 360,60 kr")
        self.assertEqual(sb.kr(-1240), "-1 240 kr")


class TestMatch(Base):
    def test_answer_key(self):
        res = sb.match(self.reading(), self.threads())
        got = {(t["date"], t["amount"]): (t["status"], t.get("thread", "")) for a in res["accounts"] for t in a["transactions"]}
        want = {k: (s, self.rel(th) if th else "") for k, (s, th) in KEY.items()}
        for k, (s, th) in want.items():
            self.assertEqual(got[k][0], s, k)
            if th:
                self.assertEqual(got[k][1], th, k)
        self.assertEqual(len(got), len(KEY))
        self.assertEqual(res["skipped"], ["skipped Privat · Privatkonto 2026-12-04 LUNCH: before 2026-12-06"])

    def test_waiting(self):
        res = sb.match(self.reading(), self.threads())
        future = {i["recipient"]: i.get("thread", "") for i in res["scheduled"] if i.get("anomaly") == "future date"}
        self.assertEqual(set(future), {"Lumen Energi", "Ringo"})  # the standing transfer keeps its day
        self.assertEqual(future["Ringo"], self.rel("company/tasks/business-economy/mobile-ringo.md"))
        e = {i["ocr"]: i for i in res["einvoices"]}
        self.assertEqual(e["528300000011"]["status"], "not to pay")
        self.assertEqual(e["400400000099"]["status"], "new")
        self.assertEqual(e["400400000099"]["thread"], self.rel("company/tasks/business-economy/broadband-fibra.md"))

    def test_bad_reading_refused(self):
        r = self.reading()
        r["profiles"][0]["accounts"][0]["transactions"][1]["amount"] = "10 000"
        with self.assertRaises(sb.BankError):
            sb.match(r, self.threads())


class TestWrite(Base):
    def test_unjudged_refused(self):
        res = sb.match(self.reading(), self.threads())
        errs = sb.check_result(res, self.threads())
        self.assertEqual(len([e for e in errs if "`thread` is empty" in e]), 3)

    def test_write_and_again(self):
        res = self.judged()
        threads = self.threads()
        self.assertEqual(sb.check_result(res, threads), [])
        log = sb.write(res, threads, self.status, commit=True)
        ringo = (self.tmp / "company/tasks/business-economy/mobile-ringo.md").read_text(encoding="utf-8")
        self.assertIn("| 2026-12-07 | Paid: shows on the account (booked 2026-12-07), Northwind Pottery AB · Företagskonto 1 | 790 kr | Swedbank, read 2026-12-10 by swedbank-status |  |", ringo)
        self.assertIn("Paid twice? A payment out (booked 2026-12-07)", ringo)
        tax = (self.tmp / "company/tasks/business-economy/tax-account.md").read_text(encoding="utf-8")
        self.assertIn("| 2026-12-08 | Came in (booked 2026-12-08), Northwind Pottery AB · Företagskonto 1: The final-tax refund for 2025 from the tax account (11 400 kr) |", tax)
        inv = (self.tmp / "company/tasks/business-economy/customer-invoices/2101-harbor-cafe-mugs.md").read_text(encoding="utf-8")
        self.assertIn("| Paid: 12 500 kr from Harbor Café | 2026-12-05 | done |", inv)
        status = self.status.read_text(encoding="utf-8")
        self.assertIn("last_run: 2026-12-10T13:30", status)
        self.assertIn("## Northwind Pottery AB · Företagskonto 1", status)
        self.assertIn("payment out on no thread: Northwind Pottery AB · Företagskonto 1 2026-12-07 KLARNA -299 kr", status)
        self.assertIn("invoice without a thread", status)
        self.assertIn("(of which credit 100 000 kr)", status)
        self.assertTrue(any(line.startswith("committed in ") for line in log), log)
        self.assertTrue(any("not committed (not in a git repo)" in line for line in log), log)
        clean = subprocess.run(["git", "-C", str(self.tmp / "company"), "status", "--porcelain"], capture_output=True, text=True)
        self.assertEqual(clean.stdout.strip(), "")
        self.assertEqual(sb.last_run(self.status), "2026-12-10T13:30")
        # the same reading again: every row it wrote is found, nothing new to write
        before = {p: p.read_text(encoding="utf-8") for p in self.tmp.rglob("*.md") if p != self.status}
        again = sb.match(self.reading(), self.threads())
        statuses = [t["status"] for a in again["accounts"] for t in a["transactions"]]
        self.assertNotIn("paid", statuses)
        self.assertNotIn("identified", statuses)
        self.assertEqual(statuses.count("judge"), 1)  # the Klarna payment, which no thread holds
        for a in again["accounts"]:
            for t in a["transactions"]:
                if t["status"] == "judge":
                    t.update(thread="none", note="A Klarna payment for an online purchase")
        sb.write(again, self.threads(), self.status, commit=True)
        after = {p: p.read_text(encoding="utf-8") for p in before}
        self.assertEqual(before, after)

    def test_already_judged_writes_nothing(self):
        res = self.judged()
        for a in res["accounts"]:
            for t in a["transactions"]:
                if t["amount"] == 11400:
                    t["already"] = True
        sb.write(res, self.threads(), self.status, commit=False)
        tax = (self.tmp / "company/tasks/business-economy/tax-account.md").read_text(encoding="utf-8")
        self.assertNotIn("Came in", tax)


class TestCommands(Base):
    def test_since_and_exit_codes(self):
        py = [sys.executable, str(HERE / "swedbank.py")]
        r = subprocess.run(py + ["since", "--status", str(self.status)], capture_output=True, text=True)
        self.assertIn("no run yet", r.stdout)
        out = self.tmp / "result.json"
        r = subprocess.run(py + ["match", str(HERE / "testdata/reading.json"), "--threads", self.threads_arg, "--out", str(out)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("paid 5, identified 1, own 1, anomaly 2, judge 3, listed 1", r.stdout)
        r = subprocess.run(py + ["write", str(out), "--threads", self.threads_arg, "--status", str(self.status), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        r = subprocess.run(py + ["match", str(self.tmp / "nothing.json"), "--threads", "/no/such/folder"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
