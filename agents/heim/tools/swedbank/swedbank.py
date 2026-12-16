"""Swedbank status's fixed steps: since when to read, matching a reading against the Heim's threads, and writing it down.

  python swedbank.py since --status <file>
  python swedbank.py match <reading.json> --threads <folder>[,<folder>…] [--status <file>] [--out <result.json>]
  python swedbank.py write <result.json> --threads <folder>[,…] --status <file> [--check] [--commit]

The worker reads the bank's pages in the person's own Chrome and writes what it saw as a reading (the shape is in
tool.md). `match` does everything that has one right answer: a payment out against the threads' registered rows (by
amount, date and recipient or OCR), the e-invoices marked not to pay, the deposits by invoice number and between the
person's own accounts, the bills on a future date. What has no single answer is left for the worker to judge, with the
candidates it found. `write` checks the judgment, adds a row in each thread it concerns, rewrites the status file and
commits only those files. It reads and writes files; it never touches the bank. See tool.md beside this file.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True

WORKER = "swedbank-status"
OUT_KINDS = ("payment", "transfer", "autogiro", "card", "fee", "other")
MATCHED_KINDS = ("payment", "transfer")  # an unmatched one of these is judged; the rest are only listed
WINDOW = 45  # days from a registered row to the booking that pays it (a bill registered for up to a month ahead)
NOTE_MAX = 200
GENERIC = {
    # words in a thread's title or file name that say what kind of cost it is, not who is paid
    "and", "the", "for", "from", "with", "account", "accounts", "bank", "company", "private", "invoice", "invoices",
    "customer", "fee", "fees", "tax", "insurance", "electricity", "mobile", "broadband", "internet", "loan", "rent",
    "card", "credit", "payment", "repayment", "monthly", "set", "aside", "agreement", "framework", "grid", "water",
    "union", "fund", "car", "fine", "check", "checks", "review", "package", "consulting", "films", "visit", "study",
}


class BankError(Exception):
    pass


# ---------- small helpers ----------

def fold(text: str) -> str:
    """Lowercase, accents off, everything but letters and digits a space: 'TELE2 FÖRETAG' → 'tele2 foretag'."""
    t = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


AMOUNT = re.compile(r"(?<![\d,.])(-?\d{1,3}(?:[   ]\d{3})+(?:,\d{1,2})?|-?\d+(?:,\d{1,2})?)\s*kr\b")


def parse_amount(text: str) -> float | None:
    """The first Swedish kronor amount in a text ('7 360,60 kr' → 7360.6); None for none or another currency."""
    m = AMOUNT.search(text or "")
    if not m:
        return None
    return float(re.sub(r"[   ]", "", m.group(1)).replace(",", "."))


def kr(amount: float) -> str:
    """7360.6 → '7 360,60 kr', 1240 → '1 240 kr', as the threads write it."""
    sign = "-" if amount < 0 else ""
    a = abs(round(amount, 2))
    whole = int(a)
    cents = round((a - whole) * 100)
    s = f"{whole:,}".replace(",", " ")
    return f"{sign}{s},{cents:02d} kr" if cents else f"{sign}{s} kr"


def same(a: float | None, b: float | None) -> bool:
    return a is not None and b is not None and abs(abs(a) - abs(b)) < 0.005


def day(value: str, what: str) -> date:
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        raise BankError(f"{what}: {value!r} is not a date (YYYY-MM-DD)")


def digits(text: str) -> list[str]:
    return re.findall(r"\d+", text or "")


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def clean(text: str) -> str:
    return " ".join(str(text or "").replace("|", "/").split())


# ---------- the threads ----------

@dataclass
class Row:
    date: date | None
    what: str
    amount: float | None
    rest: str  # the other cells joined, to find "registered" in a Source column


@dataclass
class Thread:
    path: Path
    root: Path  # the thread folder it was found in
    rel: str  # <threads folder's name>/<path inside it>, the name the worker and the report use
    title: str
    text: str
    names: set[str]
    rows: list[Row]
    header: list[str]
    history_end: int | None  # the index of the line after the History table's last row
    not_to_pay: list[dict]  # {amount, ocr, text}
    invoice: str = ""  # a customer invoice's number, from its file name <number>-<customer>-….md
    open: list[Row] = field(default_factory=list)  # registered rows the bank has not shown paid yet

    def has_ocr(self, ocr: str) -> bool:
        return bool(ocr) and ocr in digits(self.text)


NOT_TO_PAY = re.compile(r"not to pay\b[^\n]*", re.I)
OCR_IN = re.compile(r"OCR[: ]+(\d{4,})", re.I)
PAY_NUMBER = re.compile(r"\b(?:bg|pg|bankgiro|plusgiro)\b[ :'\"]*([\d][\d \-]{3,})", re.I)


def is_registration(row: Row) -> bool:
    if row.amount is None:
        return False
    if re.match(r"\s*(paid|moved|done|signed|settled|missed|came in)\b", row.what, re.I):
        return False
    return bool(re.search(r"\bregistered\b", row.what + " " + row.rest, re.I))


def is_settled(row: Row) -> bool:
    return bool(re.match(r"\s*(paid|came in)\b", row.what, re.I))


def label_of(root: Path) -> str:
    """The name a thread folder goes by: its repo's folder and the path inside it ('alex-heim/tasks'), else its own name."""
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode == 0:
        top = Path(r.stdout.strip()).resolve()
        inner = root.resolve().relative_to(top).as_posix()
        return top.name if inner == "." else f"{top.name}/{inner}"
    return f"{root.resolve().parent.name}/{root.name}"


def load_thread(path: Path, root: Path, label: str | None = None) -> Thread:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = next((ln[2:].strip() for ln in lines if ln.startswith("# ")), path.stem)
    names = {w for w in fold(title + " " + path.stem.replace("-", " ")).split() if len(w) >= 3 and w not in GENERIC}
    for m in PAY_NUMBER.finditer(text):
        names.add(re.sub(r"\D", "", m.group(1)))
    rows, header, end = [], [], None
    in_history = False
    for i, ln in enumerate(lines):
        if ln.startswith("## "):
            if in_history:
                break
            in_history = ln.strip().lower() == "## history"
            continue
        if not in_history or not ln.strip().startswith("|"):
            continue
        c = cells(ln)
        if not header:
            header = [h.lower() for h in c]
            continue
        if set("".join(c)) <= set("-: "):
            end = i + 1
            continue
        end = i + 1
        rec = dict(zip(header, c))
        try:
            d = date.fromisoformat(c[0][:10])
        except ValueError:
            d = None
        what = rec.get("what", c[1] if len(c) > 1 else "")
        amount = parse_amount(rec["amount"]) if "amount" in rec else None
        if amount is None:
            amount = parse_amount(what)
        rest = " ".join(v for k, v in rec.items() if k not in ("date", "what"))
        rows.append(Row(d, what, amount, rest))
    not_to_pay = []
    for m in NOT_TO_PAY.finditer(text):
        ocr = OCR_IN.search(m.group(0))
        not_to_pay.append({"amount": parse_amount(m.group(0)), "ocr": ocr.group(1) if ocr else "", "text": m.group(0)})
    inv = re.match(r"(\d{3,})-", path.name)
    t = Thread(path, root, f"{label or root.name}/{path.relative_to(root).as_posix()}", title, text, names, rows, header, end,
               not_to_pay, inv.group(1) if inv else "")
    t.open = open_registrations(t.rows)
    return t


def open_registrations(rows: list[Row]) -> list[Row]:
    """Each registered row not yet closed by a later row saying it was paid, of the same amount."""
    open_ = []
    for r in rows:
        if is_registration(r):
            open_.append(r)
        elif is_settled(r) and r.amount is not None:
            for o in open_:
                if same(o.amount, r.amount) and (r.date is None or o.date is None or o.date <= r.date):
                    open_.remove(o)
                    break
    return open_


def load_threads(folders: list[Path]) -> list[Thread]:
    threads = []
    for folder in folders:
        if not folder.is_dir():
            raise BankError(f"no thread folder at {folder}")
        label = label_of(folder)
        for p in sorted(folder.rglob("*.md")):
            inner = p.relative_to(folder).as_posix()
            if p.name in ("field.md", "inbox.md", "queue.md") or inner.startswith(".") or "/." in inner:
                continue
            t = load_thread(p, folder, label)
            if t.header:  # a thread has a History table; an account statement or a note does not
                threads.append(t)
    if len({t.rel for t in threads}) < len(threads):
        raise BankError("two thread folders give the same names: give each once")
    return threads


# ---------- matching ----------

def name_hits(threads: list[Thread], *texts: str) -> list[Thread]:
    words = set(fold(" ".join(t or "" for t in texts)).split())
    nums = {re.sub(r"\D", "", d) for t in texts for d in re.findall(r"[\d][\d \-]{3,}", t or "")}
    scored = []
    for t in threads:
        n = len(t.names & words) + len(t.names & nums)
        if n:
            scored.append((n, t))
    if not scored:
        return []
    best = max(n for n, _ in scored)
    return [t for n, t in scored if n == best]


def already(t: Thread, when: date, amount: float) -> bool:
    """The thread already has a row saying this booking was paid or came in (written by hand or by an earlier run)."""
    for r in t.rows:
        if not (is_settled(r) or "paid twice" in r.what.lower()) or not same(r.amount, amount):
            continue
        if r.date == when or f"booked {when.isoformat()}" in r.what:
            return True
    return False


def thread_view(t: Thread) -> dict:
    return {"thread": t.rel, "title": t.title}


def match_out(tx: dict, threads: list[Thread], when: date) -> dict:
    amount, ocr = abs(tx["amount"]), str(tx.get("ocr") or "")
    texts = (tx.get("text", ""), tx.get("recipient", ""), tx.get("message", ""))
    # an e-invoice the threads mark not to pay, paid anyway
    for t in threads:
        for n in t.not_to_pay:
            if (ocr and n["ocr"] == ocr) or (not ocr and same(n["amount"], amount) and t in name_hits(threads, *texts)):
                if already(t, when, amount):
                    return {"status": "already", "thread": t.rel}
                return {"status": "anomaly", "anomaly": "paid twice?", "thread": t.rel,
                        "by": "OCR" if ocr else "amount and recipient",
                        "what": f"carries {'OCR ' + ocr if ocr else 'the amount'} of an e-invoice the thread marks not to pay"}
    # a registered row in a thread
    cands = [(t, r) for t in threads for r in t.open
             if same(r.amount, amount) and r.date and r.date <= when <= r.date + timedelta(days=WINDOW)]
    by = "amount and date"
    if ocr and len(cands) > 1:
        with_ocr = [(t, r) for t, r in cands if t.has_ocr(ocr)]
        if with_ocr:
            cands, by = with_ocr, "OCR"
    if len(cands) > 1:
        hits = name_hits([t for t, _ in cands], *texts)
        narrowed = [(t, r) for t, r in cands if t in hits]
        if narrowed:
            cands, by = narrowed, "amount, date and recipient"
    elif len(cands) == 1 and cands[0][0] in name_hits(threads, *texts):
        by = "amount, date and recipient"
    if len({t.rel for t, _ in cands}) == 1:
        t, r = cands[0]
        t.open.remove(r)  # one registered row pays one booking
        return {"status": "paid", "thread": t.rel, "by": by, "registered": r.date.isoformat()}
    if cands:
        return {"status": "judge", "why": "several registered rows fit", "candidates": [thread_view(t) for t, _ in cands]}
    hits = name_hits(threads, *texts)
    for t in threads:  # written before: by hand, or by an earlier run that matched it to this thread
        if already(t, when, amount) and (t in hits or t.has_ocr(ocr) or
                                         any(is_registration(r) and same(r.amount, amount) for r in t.rows)):
            return {"status": "already", "thread": t.rel}
    if tx.get("kind", "payment") not in MATCHED_KINDS:
        return {"status": "listed"}
    return {"status": "judge", "why": "no registered row fits", "candidates": [thread_view(t) for t in hits]}


INVOICE_WORD = re.compile(r"\b(?:nr|no|faktura|fakturanr|invoice)\.?\s*(\d{3,})", re.I)


def match_in(tx: dict, when: date, threads: list[Thread], outs: list[tuple[str, dict]], here: str) -> dict:
    amount = tx["amount"]
    for where, o in outs:
        if where != here and same(o["amount"], amount) and abs((day(o["date"], "date") - when).days) <= 1:
            return {"status": "own", "what": f"own transfer from {where}"}
    texts = " ".join(str(tx.get(k) or "") for k in ("text", "sender", "message", "ocr", "reference"))
    nums = digits(texts)
    for t in threads:
        if t.invoice and any(n == t.invoice or (n.startswith(t.invoice) and len(n) == len(t.invoice) + 1) for n in nums):
            if already(t, when, amount):
                return {"status": "already", "thread": t.rel, "by": f"invoice {t.invoice}"}
            return {"status": "identified", "thread": t.rel, "by": f"invoice {t.invoice}"}
    claimed = INVOICE_WORD.search(texts)
    if claimed:
        return {"status": "anomaly", "anomaly": "invoice without a thread",
                "what": f"names invoice {claimed.group(1)}, which has no thread in the Heim"}
    hits = name_hits(threads, tx.get("text", ""), tx.get("sender", ""), tx.get("message", ""))
    for t in threads:
        if already(t, when, amount):
            return {"status": "already", "thread": t.rel}
    return {"status": "judge", "why": "who paid it, and for what", "candidates": [thread_view(t) for t in hits]}


def match_waiting(item: dict, threads: list[Thread], today: date, kind: str) -> dict:
    out = dict(item)
    amount = abs(float(item.get("amount") or 0))
    texts = (item.get("recipient", ""), item.get("sender", ""))
    regs = [t for t in threads if any(same(r.amount, amount) for r in t.open)]
    hits = name_hits(regs, *texts) or (regs if len(regs) == 1 else []) or name_hits(threads, *texts)
    if len(hits) == 1:
        out["thread"] = hits[0].rel
    when = item.get("date") or item.get("due")
    if kind != "einvoice" and when and day(when, "date") > today and item.get("kind") != "standing":
        out["anomaly"] = "future date"
    return out


def match_einvoice(item: dict, threads: list[Thread]) -> dict:
    out = dict(item)
    ocr = str(item.get("ocr") or "")
    for t in threads:
        for n in t.not_to_pay:
            if ocr and n["ocr"] == ocr:
                out.update(status="not to pay", thread=t.rel, anomaly="not to pay, still listed")
                return out
    known = [t for t in threads if t.has_ocr(ocr)]
    if known:
        out.update(status="known", thread=known[0].rel)
        return out
    hits = name_hits(threads, item.get("sender", ""))
    out["status"] = "new"
    if len(hits) == 1:
        out["thread"] = hits[0].rel
    return out


# ---------- the reading ----------

def check_reading(r: dict) -> list[str]:
    errs = []
    if r.get("bank") != "swedbank":
        errs.append("bank: swedbank")
    for k in ("read_at", "since"):
        try:
            day(r.get(k, ""), k)
        except BankError as e:
            errs.append(str(e))
    if not r.get("profiles"):
        errs.append("profiles: at least one, as the bank's profile chooser names it")
    for p in r.get("profiles") or []:
        name = p.get("profile") or "?"
        if not p.get("profile"):
            errs.append("a profile without `profile`")
        if not p.get("accounts"):
            errs.append(f"{name}: no accounts")
        for a in p.get("accounts") or []:
            an = f"{name} · {a.get('account') or '?'}"
            for k in ("account", "booked", "available"):
                if a.get(k) in (None, ""):
                    errs.append(f"{an}: `{k}` is empty")
            for i, tx in enumerate(a.get("transactions") or []):
                for k in ("date", "text", "amount"):
                    if tx.get(k) in (None, ""):
                        errs.append(f"{an}, transaction {i + 1}: `{k}` is empty")
                if not isinstance(tx.get("amount"), (int, float)):
                    errs.append(f"{an}, transaction {i + 1}: `amount` is a number, negative out")
                elif tx["amount"] < 0 and tx.get("kind", "payment") not in OUT_KINDS:
                    errs.append(f"{an}, transaction {i + 1}: `kind` is one of {', '.join(OUT_KINDS)}")
        for k in ("scheduled", "to_approve", "einvoices"):
            if not isinstance(p.get(k, []), list):
                errs.append(f"{name}: `{k}` is a list (empty when the page shows none)")
    return errs


def match(reading: dict, threads: list[Thread]) -> dict:
    errs = check_reading(reading)
    if errs:
        raise BankError("the reading is not in the shape: " + "; ".join(errs))
    today = day(reading["read_at"], "read_at")
    since = day(reading["since"], "since")
    outs = [(f"{p['profile']} · {a['account']}", tx) for p in reading["profiles"] for a in p["accounts"]
            for tx in a.get("transactions") or [] if tx["amount"] < 0]
    res = {"bank": "swedbank", "read_at": reading["read_at"], "since": reading["since"], "accounts": [],
           "skipped": []}
    for p in reading["profiles"]:
        for a in p["accounts"]:
            where = f"{p['profile']} · {a['account']}"
            acc = {k: a.get(k) for k in ("account", "number", "booked", "available", "credit")}
            acc.update(profile=p["profile"], transactions=[])
            for tx in sorted(a.get("transactions") or [], key=lambda t: t["date"]):
                when = day(tx["date"], "date")
                if when < since:
                    res["skipped"].append(f"skipped {where} {tx['date']} {tx['text']}: before {reading['since']}")
                    continue
                m = match_out(tx, threads, when) if tx["amount"] < 0 else match_in(tx, when, threads, outs, where)
                item = dict(tx)
                item.update(m)
                if item["status"] == "judge":
                    item.update(thread="", note="")
                acc["transactions"].append(item)
            res["accounts"].append(acc)
        for k in ("scheduled", "to_approve"):
            res.setdefault(k, []).extend(dict(match_waiting(i, threads, today, k), profile=p["profile"])
                                         for i in p.get(k) or [])
        res.setdefault("einvoices", []).extend(dict(match_einvoice(i, threads), profile=p["profile"])
                                               for i in p.get("einvoices") or [])
    return res


def to_judge(res: dict) -> list[tuple[str, dict]]:
    return [(f"{a['profile']} · {a['account']}", t) for a in res["accounts"] for t in a["transactions"]
            if t.get("status") == "judge"]


# ---------- writing ----------

def check_result(res: dict, threads: list[Thread]) -> list[str]:
    rels = {t.rel for t in threads}
    errs = []
    for where, t in to_judge(res):
        label = f"{where} {t['date']} {t['text']} {kr(t['amount'])}"
        th = str(t.get("thread") or "").strip()
        note = str(t.get("note") or "").strip()
        if not th:
            errs.append(f"{label}: `thread` is empty: a thread from the list, or none")
        elif th != "none" and th not in rels:
            errs.append(f"{label}: `thread` {th!r} is not a thread here")
        elif th == "none" and t.get("already"):
            errs.append(f"{label}: `already` needs the thread that already records it")
        if not note:
            errs.append(f"{label}: `note` is empty: one line, what it is")
        elif len(note) > NOTE_MAX:
            errs.append(f"{label}: `note` is over {NOTE_MAX} characters")
    return errs


def history_row(t: Thread, when: date, what: str, amount: float, source: str) -> str:
    vals = []
    for h in t.header:
        if h == "date":
            vals.append(when.isoformat())
        elif h == "what":
            vals.append(clean(what if "amount" in t.header else f"{what} ({kr(abs(amount))})"))
        elif h == "amount":
            vals.append(kr(abs(amount)))
        elif h in ("source", "note"):
            vals.append(source)
        else:
            vals.append("")
    return "| " + " | ".join(vals) + " |"


def add_row(t: Thread, row: str) -> None:
    lines = t.path.read_text(encoding="utf-8").splitlines()
    if t.history_end is None:
        lines += ["", "## History", "", "| Date | What | Amount | Source |", "|---|---|---|---|", row]
        t.header = ["date", "what", "amount", "source"]
    else:
        lines.insert(t.history_end, row)
    t.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    reloaded = load_thread(t.path, t.root, t.rel[: -len(t.path.relative_to(t.root).as_posix()) - 1])
    t.history_end, t.rows, t.text = reloaded.history_end, reloaded.rows, reloaded.text


def mark_point_paid(t: Thread, amount: float) -> bool:
    """A customer invoice's `Paid: …` point set to done when its amount is the deposit's."""
    lines = t.path.read_text(encoding="utf-8").splitlines()
    for i, ln in enumerate(lines):
        c = cells(ln) if ln.strip().startswith("|") else []
        if c and c[0].lower().startswith("paid:") and c[-1] == "open" and same(parse_amount(c[0]), amount):
            c[-1] = "done"
            lines[i] = "| " + " | ".join(c) + " |"
            t.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return True
    return False


def account_label(a: dict) -> str:
    return f"{a['profile']} · {a['account']}"


def what_of(t: dict) -> str:
    s = t.get("status")
    if s == "paid":
        return f"paid: registered {t['registered']}, by {t['by']}"
    if s == "already":
        return "already in the thread"
    if s == "own":
        return t["what"]
    if s == "identified":
        return f"came in: {t['by']}"
    if s == "anomaly":
        return f"**{t['anomaly']}**: {t['what']}"
    if s == "judge":
        th = t.get("thread")
        if t.get("already"):
            return f"already in the thread: {t.get('note', '')}"
        if th == "none":
            return f"**no thread**: {t.get('note', '')}" if t["amount"] < 0 else f"came in, no thread: {t.get('note', '')}"
        return f"judged: {t.get('note', '')}"
    return t.get("kind", "")


def tables(res: dict) -> list[str]:
    out = []
    for a in res["accounts"]:
        credit = a.get("credit")
        bal = f"Booked {kr(float(a['booked']))} · available {kr(float(a['available']))}"
        if credit:
            bal += f" (of which credit {kr(float(credit))})"
        out += ["", f"## {account_label(a)}", "", bal, "", "| Date | Text | Amount | Thread | What |", "|---|---|---|---|---|"]
        for t in a["transactions"]:
            th = t.get("thread") if t.get("thread") not in (None, "", "none") else ""
            out.append(f"| {t['date']} | {clean(t['text'])} | {kr(t['amount'])} | {th} | {clean(what_of(t))} |")
        if not a["transactions"]:
            out.append(f"| | nothing booked since {res['since']} | | | |")
    waiting = [("Scheduled", res.get("scheduled", [])), ("To approve", res.get("to_approve", []))]
    out += ["", "## Waiting", "", "| Profile | List | Date | Recipient | Amount | Thread | Note |", "|---|---|---|---|---|---|---|"]
    n = 0
    for name, items in waiting:
        for i in items:
            n += 1
            note = "**future date**: move to Snarast" if i.get("anomaly") == "future date" else ""
            out.append(f"| {i['profile']} | {name} | {i.get('date', '')} | {clean(i.get('recipient', ''))} | "
                       f"{kr(float(i.get('amount') or 0))} | {i.get('thread', '')} | {note} |")
    for i in res.get("einvoices", []):
        n += 1
        note = {"not to pay": "**not to pay, still listed**", "new": "new e-invoice", "known": "known"}[i["status"]]
        out.append(f"| {i['profile']} | E-invoice | {i.get('due', '')} | {clean(i.get('sender', ''))} | "
                   f"{kr(float(i.get('amount') or 0))} | {i.get('thread', '')} | {note} OCR {i.get('ocr', '')} |")
    if not n:
        out.append("| | nothing waits | | | | | |")
    anomalies = anomaly_lines(res)
    out += ["", "## Anomalies", ""] + ([f"- {x}" for x in anomalies] or ["- none"])
    return out


def anomaly_lines(res: dict) -> list[str]:
    lines = []
    for a in res["accounts"]:
        for t in a["transactions"]:
            if t.get("status") == "anomaly":
                lines.append(f"{t['anomaly']}: {account_label(a)} {t['date']} {clean(t['text'])} {kr(t['amount'])}, "
                             f"{t['what']}" + (f" ({t['thread']})" if t.get("thread") else ""))
            elif t.get("status") == "judge" and t.get("thread") == "none" and t["amount"] < 0:
                lines.append(f"payment out on no thread: {account_label(a)} {t['date']} {clean(t['text'])} "
                             f"{kr(t['amount'])}, {t.get('note', '')}")
    for i in res.get("scheduled", []) + res.get("to_approve", []):
        if i.get("anomaly") == "future date":
            lines.append(f"bill on a future date: {i['profile']} {i.get('recipient', '')} {kr(float(i.get('amount') or 0))} "
                         f"on {i.get('date')}" + (f" ({i['thread']})" if i.get("thread") else ""))
    for i in res.get("einvoices", []):
        if i.get("anomaly"):
            lines.append(f"e-invoice marked not to pay, still listed: {i['profile']} {i.get('sender', '')} "
                         f"{kr(float(i.get('amount') or 0))} OCR {i.get('ocr', '')} ({i['thread']})")
    return lines


def status_text(res: dict) -> str:
    head = ["---", "bank: swedbank", f"last_run: {res['read_at']}", f"since: {res['since']}", f"read_by: {WORKER}",
            "lang: en", "---", f"# Swedbank, read {res['read_at'].replace('T', ' ')}", "",
            f"Written by the worker {WORKER} from what the bank showed; it changed nothing in the bank. "
            f"Every booking since {res['since']}, matched against the threads."]
    return "\n".join(head + tables(res)) + "\n"


def write(res: dict, threads: list[Thread], status: Path, commit: bool) -> list[str]:
    by_rel = {t.rel: t for t in threads}
    read_on = res["read_at"][:10]
    source = f"Swedbank, read {read_on} by {WORKER}"
    log, touched = [], []
    for a in res["accounts"]:
        where = account_label(a)
        for t in a["transactions"]:
            s, th = t.get("status"), by_rel.get(t.get("thread") or "")
            when = day(t["date"], "date")
            if th is None or s in ("already", "own", "listed") or (s == "judge" and t.get("already")):
                continue
            if s == "paid":
                what = f"Paid: shows on the account (booked {t['date']}), {where}"
            elif s == "anomaly":
                what = f"Paid twice? A payment out (booked {t['date']}), {where}, {t['what']}; check, and ask for it back"
            elif s == "identified":
                what = f"Paid: {kr(t['amount'])} in from {clean(t.get('sender') or t['text'])} (booked {t['date']}), {where}"
            elif s == "judge":
                verb = "Paid: drawn from the account" if t["amount"] < 0 else "Came in"
                what = f"{verb} (booked {t['date']}), {where}: {t['note']}"
            else:
                continue
            if t.get("ocr") and t["ocr"] not in what:
                what += f", OCR {t['ocr']}"
            add_row(th, history_row(th, when, what, t["amount"], source))
            touched.append(th.path)
            log.append(f"row {th.rel}: {clean(what)}")
            if s == "identified" and th.invoice and mark_point_paid(th, t["amount"]):
                log.append(f"point {th.rel}: Paid set to done")
    status.parent.mkdir(parents=True, exist_ok=True)
    status.write_text(status_text(res), encoding="utf-8")
    touched.append(status)
    log.append(f"status {status}")
    if commit:
        log += git_commit(touched, f"{WORKER}: Swedbank read {res['read_at']}")
    return log


def git_commit(paths: list[Path], message: str) -> list[str]:
    out, repos = [], {}
    for p in dict.fromkeys(paths):
        r = subprocess.run(["git", "-C", str(p.parent), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if r.returncode:
            out.append(f"not committed (not in a git repo): {p}")
            continue
        repos.setdefault(Path(r.stdout.strip()), set()).add(p.resolve())
    for repo, files in repos.items():
        names = [str(f) for f in sorted(files)]
        subprocess.run(["git", "-C", str(repo), "add", "--", *names], check=True, capture_output=True)
        r = subprocess.run(["git", "-C", str(repo), "commit", "-m", message, "--", *names], capture_output=True, text=True)
        out.append(f"committed in {repo.name}: {len(names)} files" if r.returncode == 0
                   else f"not committed in {repo.name}: {(r.stdout + r.stderr).strip().splitlines()[-1:]}")
    return out


# ---------- the status file ----------

def last_run(status: Path) -> str:
    if not status.is_file():
        return ""
    m = re.search(r"^last_run:\s*(\S+)", status.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else ""


# ---------- commands ----------

def folders(value: str) -> list[Path]:
    return [Path(v.strip()) for v in value.split(",") if v.strip()]


def summary(res: dict) -> list[str]:
    n = {}
    for a in res["accounts"]:
        for t in a["transactions"]:
            n[t["status"]] = n.get(t["status"], 0) + 1
    order = ("paid", "identified", "own", "already", "anomaly", "judge", "listed")
    return [", ".join(f"{k} {n[k]}" for k in order if k in n) or "nothing booked since " + res["since"]]


def cmd_since(a) -> int:
    print(last_run(Path(a.status)) or "no run yet: read the last 30 days")
    return 0


def cmd_match(a) -> int:
    reading = json.loads(Path(a.reading).read_text(encoding="utf-8"))
    threads = load_threads(folders(a.threads))
    res = match(reading, threads)
    out = Path(a.out or a.reading)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"matched {sum(len(x['transactions']) for x in res['accounts'])} bookings against {len(threads)} threads: "
          + summary(res)[0])
    for where, t in to_judge(res):
        found = [c["thread"] for c in t.get("candidates") or []]
        cands = ", ".join(found[:5]) + (f" and {len(found) - 5} more" if len(found) > 5 else "") if found else "none found"
        print(f"judge {where} {t['date']} {clean(t['text'])} {kr(t['amount'])}: {t['why']}; candidates: {cands}")
    for line in res["skipped"]:
        print(line)
    print(f"result: {out}")
    return 0


def cmd_write(a) -> int:
    res = json.loads(Path(a.result).read_text(encoding="utf-8"))
    threads = load_threads(folders(a.threads))
    errs = check_result(res, threads)
    if errs:
        for e in errs:
            print(f"refused: {e}")
        return 1
    if a.check or not a.commit:
        print("the result passes: write it with --commit")
        print("\n".join(tables(res)))
        return 0
    for line in write(res, threads, Path(a.status), commit=True):
        print(line)
    print("\n".join(tables(res)))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Swedbank status's fixed steps (see tool.md).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("since", help="the last run's time, from the status file")
    s.add_argument("--status", required=True)
    s = sub.add_parser("match", help="match a reading against the threads")
    s.add_argument("reading")
    s.add_argument("--threads", required=True)
    s.add_argument("--out")
    s = sub.add_parser("write", help="check the judged result, then write the rows and the status file")
    s.add_argument("result")
    s.add_argument("--threads", required=True)
    s.add_argument("--status", required=True)
    s.add_argument("--check", action="store_true")
    s.add_argument("--commit", action="store_true")
    a = ap.parse_args(argv)
    try:
        return {"since": cmd_since, "match": cmd_match, "write": cmd_write}[a.cmd](a)
    except BankError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
