"""Tests for payment.py on the made-up Heim in testdata/ (python -m unittest test_payment).

The list pays two bills: Fibra, a recipient the company has saved, and Norrby Vatten, a new one. Two scheduled bills
lie on a future date and a standing transfer keeps its day. See the worker's references/examples.md.
"""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import payment as pay  # noqa: E402
import swedbank as sb  # noqa: E402
from test_swedbank import Base  # noqa: E402

DATA = HERE / "testdata" / "payment"
PROMPT = HERE.parents[1] / "workers" / "swedbank-payment" / "prompt.md"


class PayBase(Base):
    def lst(self):
        lst = json.loads((DATA / "list.json").read_text(encoding="utf-8"))
        for p in lst["payments"]:
            p["thread"] = self.rel(p["thread"])
        return lst

    def bank(self, name):
        return json.loads((DATA / f"bank-{name}.json").read_text(encoding="utf-8"))

    def plan(self):
        return pay.plan(self.lst(), self.bank("before"), self.threads())

    def refused(self, change, want):
        lst = self.lst()
        change(lst["payments"][0])
        errs = pay.check_list(lst, self.threads())
        self.assertTrue(any(want in e for e in errs), errs)


class TestList(PayBase):
    def test_passes(self):
        self.assertEqual(pay.check_list(self.lst(), self.threads()), [])

    def test_future_date_refused(self):
        self.refused(lambda p: p.update(date="2026-12-28"), "is refused: every bill goes Snarast")

    def test_past_date_refused(self):
        self.refused(lambda p: p.update(date="2026-12-01"), "is refused: every bill goes Snarast")

    def test_note_over_the_banks_length_refused(self):
        self.refused(lambda p: p.update(note="Fibra decembr"), "13 characters; Swedbank's own note holds 12")
        lst = self.lst()
        lst["payments"][0]["note"] = "Hyra januari"  # 12, passed in the bank on 2026-12-10
        self.assertEqual(pay.check_list(lst, self.threads()), [])

    def test_numbers_checked(self):
        self.refused(lambda p: p.update(ocr="400400000098"), "is not an OCR number")
        self.refused(lambda p: p.update(plusgiro="472 31 01-5"), "is not a plusgiro number")
        self.refused(lambda p: p.update(bankgiro="731-0246"), "a bankgiro or a plusgiro, not both")

    def test_not_to_pay_and_already_registered_refused(self):
        fibra = self.tmp / "company/tasks/business-economy/broadband-fibra.md"
        fibra.write_text(fibra.read_text(encoding="utf-8").replace(
            "## Facts", "Not to pay: the e-invoice of 2026-12-28 (610 kr, OCR 400400000099) was sent by mistake.\n\n## Facts"),
            encoding="utf-8")
        self.refused(lambda p: None, "marks not to pay")
        lst = self.lst()  # the electricity is registered on 2026-12-06 and not yet shown paid
        lst["payments"].append({"profile": "Privat", "recipient": "Lumen Energi", "bankgiro": "5050-1741", "amount": 1720,
                                "ocr": "707012345674", "thread": "home/tasks/economy/electricity-lumen.md"})
        self.assertTrue(any("already has 1 720 kr registered" in e for e in pay.check_list(lst, self.threads())))


class TestPlan(PayBase):
    def test_saved_added_new_left(self):
        steps = {s["recipient"]: s for s in self.plan()["steps"]}
        self.assertEqual(steps["Fibra"]["do"], "add")
        self.assertEqual(steps["Fibra"]["bank_name"], "FIBRA AB")
        self.assertEqual(steps["Fibra"]["date"], "Snarast")
        self.assertEqual(steps["Norrby Vatten"]["do"], "leave")
        self.assertIn("new recipient", steps["Norrby Vatten"]["why"])
        self.assertIn("the person's own, with BankID", steps["Norrby Vatten"]["why"])

    def test_scheduled_moved_standing_kept(self):
        moves = {s["recipient"]: s for s in self.plan()["steps"] if s["do"] == "move"}
        self.assertEqual(set(moves), {"Lumen Energi", "Ringo"})
        self.assertEqual(moves["Ringo"]["thread"], self.rel("company/tasks/business-economy/mobile-ringo.md"))
        self.assertEqual(moves["Lumen Energi"]["was"], "2026-12-28")

    def test_move_no(self):
        steps = pay.plan(self.lst(), self.bank("before"), self.threads(), move=False)["steps"]
        self.assertEqual([s for s in steps if s["do"] == "move"], [])

    def test_already_in_the_bank_left(self):
        bank = self.bank("before")
        bank["profiles"][1]["to_approve"].append({"date": "Snarast", "recipient": "FIBRA AB", "amount": 610,
                                                  "ocr": "400400000099"})
        steps = {s["recipient"]: s for s in pay.plan(self.lst(), bank, self.threads())["steps"]}
        self.assertEqual(steps["Fibra"]["do"], "leave")
        self.assertIn("already in the bank", steps["Fibra"]["why"])

    def test_ends_at_att_godkanna(self):
        self.assertEqual(pay.plan_lines(self.plan())[-1], pay.STOP)


class TestReady(PayBase):
    def test_ready(self):
        ok, wrong = pay.ready(self.plan(), self.bank("ready"))
        self.assertEqual(wrong, [])
        self.assertEqual(len([x for x in ok if x.startswith("waits to be signed")]), 3)
        self.assertIn("also there, there before the run: Northwind Pottery AB: Lerverket 2 400 kr: left as it is", ok)

    def test_missing_or_dated_is_not_ready(self):
        bank = self.bank("ready")
        rows = bank["profiles"][1]["to_approve"]
        rows[1]["date"] = "2026-12-30"
        del rows[0]
        _, wrong = pay.ready(self.plan(), bank)
        self.assertIn("missing from Att godkänna: Northwind Pottery AB: Fibra 610 kr", wrong)
        self.assertIn("not Snarast: Northwind Pottery AB: Ringo 915 kr lies there for 2026-12-30", wrong)


class TestRegister(PayBase):
    def test_rows_after_signing_and_again(self):
        log = pay.register(self.plan(), self.bank("signed"), self.threads(), commit=True)
        fibra = (self.tmp / "company/tasks/business-economy/broadband-fibra.md").read_text(encoding="utf-8")
        self.assertIn("| 2026-12-16 | Registered in Swedbank, Snarast, signed, Northwind Pottery AB, OCR 400400000099 | 610 kr | "
                      "Swedbank, registered 2026-12-16 by swedbank-payment |", fibra)
        ringo = (self.tmp / "company/tasks/business-economy/mobile-ringo.md").read_text(encoding="utf-8")
        self.assertIn("Moved to Snarast in Swedbank and signed (was 2026-12-30), Northwind Pottery AB | 915 kr", ringo)
        lumen = (self.tmp / "home/tasks/economy/electricity-lumen.md").read_text(encoding="utf-8")
        self.assertNotIn("Moved", lumen)
        self.assertIn("not signed: Privat: Lumen Energi 1 720 kr: still under Att godkänna, nothing written", log)
        water = (self.tmp / "home/tasks/home/water-norrby.md").read_text(encoding="utf-8")
        self.assertNotIn("Registered", water)  # the new recipient was left to the person
        self.assertTrue(any(line.startswith("committed in ") for line in log), log)
        self.assertEqual(subprocess.run(["git", "-C", str(self.tmp / "company"), "status", "--porcelain"],
                                        capture_output=True, text=True).stdout.strip(), "")
        again = pay.register(self.plan(), self.bank("signed"), self.threads(), commit=False)
        self.assertEqual(len([x for x in again if x.startswith("already written")]), 2, again)
        self.assertEqual(fibra, (self.tmp / "company/tasks/business-economy/broadband-fibra.md").read_text(encoding="utf-8"))

    def test_the_status_run_sees_it_paid(self):
        pay.register(self.plan(), self.bank("signed"), self.threads(), commit=False)
        reading = {"bank": "swedbank", "read_at": "2026-12-17T10:00", "since": "2026-12-16", "profiles": [
            {"profile": "Northwind Pottery AB", "accounts": [{"account": "Företagskonto 1", "booked": -42000, "available": 58000,
             "transactions": [{"date": "2026-12-17", "text": "FIBRA", "amount": -610, "kind": "payment", "ocr": "400400000099"},
                              {"date": "2026-12-17", "text": "RINGO", "amount": -915, "kind": "payment"}]}]}]}
        res = sb.match(reading, self.threads())
        got = {t["amount"]: (t["status"], t.get("thread")) for t in res["accounts"][0]["transactions"]}
        self.assertEqual(got[-610], ("paid", self.rel("company/tasks/business-economy/broadband-fibra.md")))
        self.assertEqual(got[-915], ("paid", self.rel("company/tasks/business-economy/mobile-ringo.md")))


class TestNeverApproves(unittest.TestCase):
    def test_prompt(self):
        text = PROMPT.read_text(encoding="utf-8")
        allowed = re.search(r"\*\*You may click:\*\*(.*?)\n\n", text, re.S).group(1)
        rest = allowed.replace("*Godkänn senare*", "").replace("*Gå till godkänn*", "")
        for word in ("Godkänn", "Skriv under", "Signera"):
            self.assertNotIn(word, rest)
        never = re.search(r"\*\*You never click:\*\*(.*?)\n\n", text, re.S).group(1)
        for word in ("*Godkänn*", "*Skriv under och godkänn*", "*Signera*", "*Ny mottagare*"):
            self.assertIn(word, never)


class TestCommands(PayBase):
    def test_exit_codes(self):
        py = [sys.executable, str(HERE / "payment.py")]
        lst = self.tmp / "list.json"
        data = self.lst()
        lst.write_text(json.dumps(data), encoding="utf-8")
        r = subprocess.run(py + ["check", str(lst), "--threads", self.threads_arg], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        data["payments"][0]["date"] = "2026-12-28"
        lst.write_text(json.dumps(data), encoding="utf-8")
        r = subprocess.run(py + ["check", str(lst), "--threads", self.threads_arg], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("refused:", r.stdout)
        r = subprocess.run(py + ["ready", str(lst), "--bank", str(self.tmp / "none.json")], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
