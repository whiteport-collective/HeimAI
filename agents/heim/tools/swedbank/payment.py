"""Swedbank payment's fixed steps: check the list, plan it against the bank, check what waits to be signed, write it down.

  python payment.py check <list.json> --threads <folder>[,<folder>…]
  python payment.py plan <list.json> --bank <reading.json> --threads <folders> [--move yes|no] [--out <plan.json>]
  python payment.py ready <plan.json> --bank <reading.json>
  python payment.py register <plan.json> --bank <reading.json> --threads <folders> [--check] [--commit]

The worker prepares payments in the person's own Chrome and never approves them: the person signs. This script does
what has one right answer around that: it refuses a list that asks for a date, a note over the bank's length, a wrong
bankgiro, plusgiro or OCR, a bill a thread marks not to pay, or one already registered; it decides from the bank's saved
recipients which payment is added and which is left to the person (a new recipient is theirs, with BankID), and which
scheduled payments move to Snarast; it checks that what waits under Att godkänna is what was planned; and after the
person has signed, it writes a registered row in each payment's thread, so the next swedbank-status run finds it paid.
It reads and writes files; it never touches the bank. See tool.md beside this file.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import swedbank as sb  # noqa: E402

WORKER = "swedbank-payment"
NOTE_MAX = 12  # Swedbank's own note (Egen anteckning): "Hyra januari" passed, "Hyra januari och februari" did not (bank-web, 2026-12-10)
SNARAST = "snarast"
STOP = "Stop at Att godkänna: the person reviews and signs. Never press Godkänn, Skriv under or Signera."


# ---------- numbers ----------

def luhn(number: str) -> bool:
    """The mod 10 check digit bankgiro, plusgiro and OCR numbers end with."""
    total = 0
    for i, ch in enumerate(reversed(number)):
        n = int(ch) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def only_digits(text) -> str:
    return re.sub(r"\D", "", str(text or ""))


def payee(p: dict) -> tuple[str, str]:
    """('bankgiro', '50516822') or ('plusgiro', …) or ('', '')."""
    for k in ("bankgiro", "plusgiro"):
        if p.get(k):
            return k, only_digits(p[k])
    return "", ""


# ---------- the list ----------

def check_list(lst: dict, threads: list[sb.Thread]) -> list[str]:
    errs = []
    if lst.get("bank") != "swedbank":
        errs.append("bank: swedbank")
    pays = lst.get("payments")
    if not isinstance(pays, list) or not pays:
        errs.append("payments: a list of at least one payment")
        return errs
    rels = {t.rel: t for t in threads}
    seen = set()
    for i, p in enumerate(pays, 1):
        name = f"payment {i} ({p.get('recipient') or '?'})"
        for k in ("profile", "recipient", "thread"):
            if not str(p.get(k) or "").strip():
                errs.append(f"{name}: `{k}` is empty")
        kind, num = payee(p)
        if p.get("bankgiro") and p.get("plusgiro"):
            errs.append(f"{name}: a bankgiro or a plusgiro, not both")
        if not kind:
            errs.append(f"{name}: `bankgiro` or `plusgiro` is needed: a saved recipient is found by its number")
        elif kind == "bankgiro" and not (7 <= len(num) <= 8 and luhn(num)):
            errs.append(f"{name}: bankgiro {p['bankgiro']!r} is not a bankgiro number (7 or 8 digits, the last a check digit)")
        elif kind == "plusgiro" and not (2 <= len(num) <= 8 and luhn(num)):
            errs.append(f"{name}: plusgiro {p['plusgiro']!r} is not a plusgiro number (2 to 8 digits, the last a check digit)")
        amount = p.get("amount")
        if not isinstance(amount, (int, float)) or isinstance(amount, bool) or amount <= 0:
            errs.append(f"{name}: `amount` is a number of kronor above 0")
        elif round(amount, 2) != amount:
            errs.append(f"{name}: `amount` has at most two decimals (öre)")
        ocr = str(p.get("ocr") or "").strip()
        if ocr and not (ocr.isdigit() and 2 <= len(ocr) <= 25 and luhn(ocr)):
            errs.append(f"{name}: OCR {ocr!r} is not an OCR number (digits only, the last a check digit)")
        if not ocr and not str(p.get("message") or "").strip():
            errs.append(f"{name}: an `ocr` or a `message` to the recipient is needed")
        note = str(p.get("note") or "")
        if len(note) > NOTE_MAX:
            errs.append(f"{name}: `note` is {len(note)} characters; Swedbank's own note holds {NOTE_MAX} "
                        f"(bank-web, 2026-12-10: 'Hyra januari' passed)")
        when = str(p.get("date") or SNARAST).strip().lower()
        if when != SNARAST:
            errs.append(f"{name}: `date` {p.get('date')!r} is refused: every bill goes Snarast, never on a date "
                        f"(the bills rule, 2026-12-10)")
        th = rels.get(str(p.get("thread") or "").strip())
        if p.get("thread") and th is None:
            errs.append(f"{name}: `thread` {p['thread']!r} is not a thread here")
        if th is not None and isinstance(amount, (int, float)):
            for t in threads:
                for n in t.not_to_pay:
                    if ocr and n["ocr"] == ocr:
                        errs.append(f"{name}: OCR {ocr} is one {t.rel} marks not to pay")
            for r in th.open:
                if sb.same(r.amount, amount):
                    errs.append(f"{name}: {th.rel} already has {sb.kr(amount)} registered on {r.date} and not yet shown "
                                f"paid: run swedbank-status first, or take it off the list")
        key = (num, ocr, amount)
        if key in seen:
            errs.append(f"{name}: the same payment twice in the list")
        seen.add(key)
    return errs


# ---------- what the bank showed ----------

def check_bank(r: dict) -> list[str]:
    errs = []
    if r.get("bank") != "swedbank":
        errs.append("bank: swedbank")
    try:
        sb.day(r.get("read_at", ""), "read_at")
    except sb.BankError as e:
        errs.append(str(e))
    if not r.get("profiles"):
        errs.append("profiles: at least one")
    for p in r.get("profiles") or []:
        if not p.get("profile"):
            errs.append("a profile without `profile`")
        for k in ("recipients", "scheduled", "to_approve", "transactions"):
            if not isinstance(p.get(k, []), list):
                errs.append(f"{p.get('profile') or '?'}: `{k}` is a list (empty when the page shows none)")
    return errs


def load_bank(path: str) -> dict:
    r = json.loads(Path(path).read_text(encoding="utf-8"))
    errs = check_bank(r)
    if errs:
        raise sb.BankError("the reading is not in the shape: " + "; ".join(errs))
    return r


def profile(r: dict, name: str) -> dict | None:
    return next((p for p in r["profiles"] if sb.fold(p["profile"]) == sb.fold(name)), None)


def fits(item: dict, step: dict) -> bool:
    """A row on the bank's page is this payment: the amount, and the OCR or the recipient (by name or number)."""
    if not sb.same(sb_amount(item.get("amount")), step["amount"]):
        return False
    if item.get("ocr") and step.get("ocr"):
        return only_digits(item["ocr"]) == only_digits(step["ocr"])
    if item.get("number") and step.get("number"):
        return only_digits(item["number"]) == only_digits(step["number"])
    names = {sb.fold(step.get("bank_name") or ""), sb.fold(step.get("recipient") or "")} - {""}
    return sb.fold(item.get("recipient") or "") in names


def sb_amount(v) -> float | None:
    try:
        return abs(float(v))
    except (TypeError, ValueError):
        return None


# ---------- plan ----------

def plan(lst: dict, bank: dict, threads: list[sb.Thread], move: bool = True) -> dict:
    today = sb.day(bank["read_at"], "read_at")
    out = {"bank": "swedbank", "planned_at": bank["read_at"], "steps": [], "waiting_before": []}
    for p in lst["payments"]:
        kind, num = payee(p)
        step = {"do": "add", "profile": p["profile"], "recipient": p["recipient"], kind: p[kind], "number": num,
                "amount": p["amount"], "ocr": str(p.get("ocr") or ""), "message": str(p.get("message") or ""),
                "note": str(p.get("note") or ""), "date": "Snarast", "thread": p["thread"]}
        prof = profile(bank, p["profile"])
        if prof is None:
            step.update(do="leave", why=f"the profile {p['profile']!r} was not read: the person may not have it")
        else:
            saved = [x for x in prof.get("recipients") or [] if only_digits(x.get("number")) == num]
            waiting = [x for x in (prof.get("scheduled") or []) + (prof.get("to_approve") or [])
                       if fits(x, dict(step, bank_name=saved[0].get("name") if saved else ""))]
            if waiting:
                step.update(do="leave", why=f"already in the bank: {waiting[0].get('recipient', '')} "
                                            f"{sb.kr(step['amount'])} on {waiting[0].get('date', '?')}")
            elif not saved:
                step.update(do="leave", why=f"new recipient: {p['recipient']}, {kind} {p[kind]}, is not saved in "
                                            f"{p['profile']}; adding a recipient is the person's own, with BankID")
            else:
                step["bank_name"] = saved[0].get("name") or p["recipient"]
        out["steps"].append(step)
    if move:
        for prof in bank["profiles"]:
            for x in prof.get("scheduled") or []:
                when = x.get("date")
                if not when or x.get("kind") == "standing" or sb.day(when, "date") <= today:
                    continue
                m = sb.match_waiting(x, threads, today, "scheduled")
                out["steps"].append({"do": "move", "profile": prof["profile"], "recipient": x.get("recipient", ""),
                                     "amount": sb_amount(x.get("amount")), "ocr": str(x.get("ocr") or ""),
                                     "was": when, "date": "Snarast", "thread": m.get("thread", "")})
    for prof in bank["profiles"]:
        for x in prof.get("to_approve") or []:
            out["waiting_before"].append(dict(x, profile=prof["profile"]))
    return out


def plan_lines(pl: dict) -> list[str]:
    lines = []
    for s in pl["steps"]:
        what = f"{s['profile']}: {s['recipient']} {sb.kr(s['amount'])}"
        if s["do"] == "add":
            ref = f"OCR {s['ocr']}" if s["ocr"] else f"message {s['message']!r}"
            lines.append(f"add   {what}, {s.get('bankgiro') and 'bg ' + s['bankgiro'] or 'pg ' + s.get('plusgiro', '')}, "
                         f"{ref}, Snarast" + (f", note {s['note']!r}" if s["note"] else "") + f" (saved as {s['bank_name']})")
        elif s["do"] == "move":
            lines.append(f"move  {what}, from {s['was']} to Snarast" + (f" ({s['thread']})" if s["thread"] else ""))
        else:
            lines.append(f"leave {what}: {s['why']}")
    lines.append(STOP)
    return lines


# ---------- ready and register ----------

def ours(pl: dict) -> list[dict]:
    return [s for s in pl["steps"] if s["do"] in ("add", "move")]


def ready(pl: dict, bank: dict) -> tuple[list[str], list[str]]:
    """Each added or moved payment lies under Att godkänna; what else lies there and was not there before is named."""
    ok, wrong = [], []
    for s in ours(pl):
        prof = profile(bank, s["profile"])
        rows = (prof or {}).get("to_approve") or []
        hit = next((x for x in rows if fits(x, s)), None)
        label = f"{s['profile']}: {s['recipient']} {sb.kr(s['amount'])}"
        if hit is None:
            wrong.append(f"missing from Att godkänna: {label}")
        elif str(hit.get("date") or SNARAST).strip().lower() not in (SNARAST, "så snart som möjligt", bank["read_at"][:10]):
            wrong.append(f"not Snarast: {label} lies there for {hit.get('date')}")
        elif s.get("ocr") and hit.get("ocr") and only_digits(hit["ocr"]) != s["ocr"]:
            wrong.append(f"another OCR: {label} lies there with OCR {hit['ocr']}")
        else:
            ok.append(f"waits to be signed: {label}")
    before = {waiting_key(b["profile"], b) for b in pl.get("waiting_before") or []}
    for prof in bank["profiles"]:
        for x in prof.get("to_approve") or []:
            if any(fits(x, s) for s in ours(pl) if sb.fold(s["profile"]) == sb.fold(prof["profile"])):
                continue
            how = "there before the run" if waiting_key(prof["profile"], x) in before else "not ours"
            ok.append(f"also there, {how}: {prof['profile']}: {x.get('recipient', '')} "
                      f"{sb.kr(sb_amount(x.get('amount')) or 0)}: left as it is")
    return ok, wrong


def waiting_key(prof: str, x: dict) -> tuple:
    return sb.fold(prof), sb.fold(x.get("recipient") or ""), sb_amount(x.get("amount")), only_digits(x.get("ocr"))


def signed(pl: dict, bank: dict) -> list[tuple[dict, str]]:
    """Each planned payment and what the bank shows of it after the person said they signed."""
    out = []
    for s in ours(pl):
        prof = profile(bank, s["profile"]) or {}
        if any(fits(x, s) for x in prof.get("to_approve") or []):
            out.append((s, "not signed"))
        elif any(fits(x, s) for x in (prof.get("scheduled") or []) + (prof.get("transactions") or [])):
            out.append((s, "signed"))
        else:
            out.append((s, "not found"))
    return out


def row_what(s: dict) -> str:
    if s["do"] == "move":
        return f"Moved to Snarast in Swedbank and signed (was {s['was']}), {s['profile']}"
    ref = f", OCR {s['ocr']}" if s["ocr"] else f", message {s['message']}"
    return f"Registered in Swedbank, Snarast, signed, {s['profile']}{ref}"


def register(pl: dict, bank: dict, threads: list[sb.Thread], commit: bool) -> list[str]:
    by_rel = {t.rel: t for t in threads}
    when = sb.day(bank["read_at"], "read_at")
    source = f"Swedbank, registered {when.isoformat()} by {WORKER}"
    log, touched = [], []
    for s, state in signed(pl, bank):
        label = f"{s['profile']}: {s['recipient']} {sb.kr(s['amount'])}"
        if state != "signed":
            log.append(f"{state}: {label}" + (": still under Att godkänna, nothing written" if state == "not signed"
                                              else ": not under Att godkänna nor among the payments; check the bank"))
            continue
        th = by_rel.get(s.get("thread") or "")
        if th is None:
            log.append(f"signed, no thread: {label}: nothing written")
            continue
        what = row_what(s)
        if any(r.date == when and sb.same(r.amount, s["amount"]) and r.what.startswith(what.split(",")[0])
               for r in th.rows):
            log.append(f"already written: {label} ({th.rel})")
            continue
        sb.add_row(th, sb.history_row(th, when, what, s["amount"], source))
        touched.append(th.path)
        log.append(f"row {th.rel}: {sb.clean(what)}")
    if commit and touched:
        log += sb.git_commit(touched, f"{WORKER}: {len(touched)} payments signed in Swedbank {bank['read_at']}")
    return log


# ---------- commands ----------

def read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def checked_list(a) -> tuple[dict, list[sb.Thread]]:
    lst = read_json(a.list)
    threads = sb.load_threads(sb.folders(a.threads))
    errs = check_list(lst, threads)
    if errs:
        raise Refused(errs)
    return lst, threads


class Refused(Exception):
    def __init__(self, errs):
        self.errs = errs


def cmd_check(a) -> int:
    lst, _ = checked_list(a)
    print(f"the list passes: {len(lst['payments'])} payments, every one Snarast")
    return 0


def cmd_plan(a) -> int:
    lst, threads = checked_list(a)
    pl = plan(lst, load_bank(a.bank), threads, move=a.move == "yes")
    out = Path(a.out or a.list)
    out.write_text(json.dumps(pl, ensure_ascii=False, indent=2), encoding="utf-8")
    for line in plan_lines(pl):
        print(line)
    print(f"plan: {out}")
    return 0


def cmd_ready(a) -> int:
    pl = read_json(a.plan)
    ok, wrong = ready(pl, load_bank(a.bank))
    for line in ok + wrong:
        print(line)
    if wrong:
        print("not ready: say which differ to the person; they remove or change it, the worker does not")
        return 1
    print(f"ready: {len(ours(pl))} payments wait under Att godkänna. {STOP}")
    return 0


def cmd_register(a) -> int:
    pl, bank = read_json(a.plan), load_bank(a.bank)
    threads = sb.load_threads(sb.folders(a.threads))
    if a.check or not a.commit:
        for s, state in signed(pl, bank):
            print(f"{state}: {s['profile']}: {s['recipient']} {sb.kr(s['amount'])}" + (f" ({s['thread']})" if s.get("thread") else ""))
        print("write it with --commit")
        return 0
    for line in register(pl, bank, threads, commit=True):
        print(line)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Swedbank payment's fixed steps (see tool.md).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("check", help="check the list from the Heim")
    s.add_argument("list")
    s.add_argument("--threads", required=True)
    s = sub.add_parser("plan", help="what to add, leave and move, from the bank's saved recipients and scheduled payments")
    s.add_argument("list")
    s.add_argument("--bank", required=True)
    s.add_argument("--threads", required=True)
    s.add_argument("--move", choices=["yes", "no"], default="yes", help="the order's move_scheduled (default yes)")
    s.add_argument("--out")
    s = sub.add_parser("ready", help="check that what waits under Att godkänna is the plan")
    s.add_argument("plan")
    s.add_argument("--bank", required=True)
    s = sub.add_parser("register", help="after the person signed: write the registered rows in the threads")
    s.add_argument("plan")
    s.add_argument("--bank", required=True)
    s.add_argument("--threads", required=True)
    s.add_argument("--check", action="store_true")
    s.add_argument("--commit", action="store_true")
    a = ap.parse_args(argv)
    try:
        return {"check": cmd_check, "plan": cmd_plan, "ready": cmd_ready, "register": cmd_register}[a.cmd](a)
    except Refused as e:
        for err in e.errs:
            print(f"refused: {err}")
        return 1
    except sb.BankError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
