"""Step 2: adds up the posts and day series into what the report shows.

  python aggregate.py --work <work folder> [--readings <project>/follow-up/readings.json] [--goals <project>/follow-up/goals.json]

Reads <work folder>/posts.json (from unify.py) and writes <work folder>/agg.json.
--readings: followers and other numbers read by hand, per brand and month.
--goals: the goals followed up. Without --goals the report is a status report with no goals.
"""
import argparse, json, os, re, sys, statistics as st, collections as C, datetime as dt

sys.dont_write_bytecode = True
for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="replace")
a = argparse.ArgumentParser(description="Step 2 of social-stats: aggregate posts.json into agg.json (see tool.md).")
a.add_argument("--work", required=True, help="the work folder unify.py wrote posts.json to")
a.add_argument("--readings", help="numbers read by hand: {brand: {YYYY-MM: {channel or goal id: value}}}")
a.add_argument("--goals", help="the goals file; without it the report has no goals")
A = a.parse_args()

src = os.path.join(A.work, "posts.json")
if not os.path.exists(src):
    sys.exit(f"No {src}: run unify.py first.")
d = json.load(open(src, encoding="utf-8"))
P = d["posts"]; CH = d["channels"]; brand = d["brand"]["id"]
start, end = dt.date.fromisoformat(d["start"]), dt.date.fromisoformat(d["end"])
weeks = max(1.0, ((end - start).days + 1) / 7)


def med(L, k):
    v = [q[k] for q in L if q.get(k) is not None]
    return round(st.median(v)) if v else None


def months_between(a, b):
    out, y, m = [], a.year, a.month
    while (y, m) <= (b.year, b.month):
        out.append(f"{y}-{m:02d}"); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


MONTHS = months_between(start, end)
inper = lambda k: start <= dt.date.fromisoformat(k) <= end  # noqa: E731


def series_month(s):
    c = C.Counter()
    for k, v in s.items():
        if inper(k):
            c[k[:7]] += v
    return [int(c[m]) for m in MONTHS]


out = dict(brand=d["brand"], channels=CH, missing=d["missing"], start=d["start"], end=d["end"], medians=d["medians"],
           reference=d["reference"], accounts=d["accounts"], locale=d.get("locale", "en-GB"), other=d.get("other", "Other"))

# Readings by hand: followers on the last day of the month, and the like
rd = (json.load(open(A.readings, encoding="utf-8")).get(brand, {}) if A.readings and os.path.exists(A.readings) else {})


def last_reading(key, upto=None):
    best = None
    for m in sorted(rd):
        if (upto is None or m <= upto) and key in rd[m] and rd[m][key] is not None:
            best = (m, rd[m][key])
    return best


# Key figures per channel
out["kpi"] = {}
for ch in CH:
    L = [q for q in P if q["ch"] == ch]; ds = d["days"].get(ch, {})
    fr = last_reading(ch, MONTHS[-1])
    out["kpi"][ch] = dict(
        posts=len(L), perweek=round(len(L) / weeks, 1), med_views=med(L, "views"), med_eng=med(L, "eng"),
        er=round(st.median(q["er"] for q in L) * 100, 2) if L else None,
        comments_per_post=round(sum(q["comments"] for q in L) / len(L), 2) if L else None,
        video_share=round(len([q for q in L if q["fmt"] in ("Video", "Reel")]) / len(L) * 100) if L else None,
        views=int(sum(v for k, v in ds.get("views", {}).items() if inper(k))) or None,
        sponsored=int(sum(v for k, v in ds.get("sponsored", {}).items() if inper(k))) or None,
        new_follows=int(sum(v for k, v in ds.get("follows", {}).items() if inper(k))) or None,
        followers=fr[1] if fr else None, followers_month=fr[0] if fr else None)

out["monthly"] = dict(months=MONTHS,
                      views={ch: series_month(d["days"].get(ch, {}).get("views", {})) for ch in CH},
                      follows={ch: series_month(d["days"].get(ch, {}).get("follows", {})) for ch in CH},
                      posts={ch: [len([q for q in P if q["ch"] == ch and q["date"][:7] == m]) for m in MONTHS] for ch in CH})

# Categories, largest first
out["cats"] = []
for c, _ in C.Counter(q["cat"] for q in P).most_common():
    row = {"cat": c, "hidden": c in d.get("hide", [])}
    for ch in CH:
        L = [q for q in P if q["ch"] == ch and q["cat"] == c]; N = len([q for q in P if q["ch"] == ch]) or 1
        best = max(L, key=lambda q: q["views"]) if L else None
        row[ch] = dict(n=len(L), share=round(len(L) / N * 100), vi=med(L, "vi"), ei=med(L, "ei"), views=med(L, "views"),
                       cm=round(sum(q["comments"] for q in L) / len(L), 1) if L else None,
                       best=dict(t=best["text"][:120], v=int(best["views"]), date=best["date"]) if best else None)
    out["cats"].append(row)
out["cats_hidden_n"] = len([q for q in P if q["cat"] in d.get("hide", [])])
out["posts_n"] = len(P)

# Formats, largest first
out["fmt"] = {}
for ch in CH:
    fm = C.Counter(q["fmt"] for q in P if q["ch"] == ch)
    out["fmt"][ch] = [dict(fmt=f, n=n, vi=med(L, "vi"), ei=med(L, "ei"), views=med(L, "views"))
                      for f, n in fm.most_common() for L in [[q for q in P if q["ch"] == ch and q["fmt"] == f]]]

# Weekdays and time of day
out["wd"] = {ch: {str(w): dict(n=len(L), vi=med(L, "vi"), ei=med(L, "ei")) for w in range(1, 8)
                  for L in [[q for q in P if q["ch"] == ch and q["wd"] == w]]} for ch in CH}
bands = [(0, 9, "before 9"), (9, 10, "9-10"), (10, 11, "10-11"), (11, 12, "11-12"), (12, 14, "12-14"), (14, 16, "14-16"), (16, 24, "after 16")]
out["hours"] = {ch: [dict(b=lab, n=len(L), vi=med(L, "vi"), ei=med(L, "ei")) for lo, hi, lab in bands
                     for L in [[q for q in P if q["ch"] == ch and q["hour"] is not None and lo <= q["hour"] < hi]]]
                for ch in CH if any(q["hour"] is not None for q in P if q["ch"] == ch)}

# Posts per week against reach
out["freq"] = {}
for ch in CH:
    wk = C.defaultdict(list)
    for q in P:
        if q["ch"] == ch and q["vi"] is not None:
            wk[dt.date.fromisoformat(q["date"]).isocalendar()[:2]].append(q)
    g = C.defaultdict(list)
    for L in wk.values():
        n = len(L); g["1-4" if n <= 4 else "5-7" if n <= 7 else "8+"].append(st.median(q["vi"] for q in L))
    out["freq"][ch] = {b: dict(weeks=len(v), vi=round(st.median(v))) for b, v in sorted(g.items())}

# The period's best posts per channel: longest reach, and most engagement among posts that reached at least a third of the median
out["top"] = {}
for ch in CH:
    L = [q for q in P if q["ch"] == ch and q["vi"] is not None]
    reach = sorted(L, key=lambda q: -q["views"])[:3]
    eng = sorted([q for q in L if q["vi"] >= 33 and q not in reach], key=lambda q: -(q["ei"] or 0))[:2]
    out["top"][ch] = [dict(t=q["text"][:160], date=q["date"], views=int(q["views"]), vi=q["vi"], ei=q["ei"], fmt=q["fmt"], cat=q["cat"],
                           why="reach" if q in reach else "engagement") for q in reach + eng]


# Goals
def same_post(a, b):
    n = lambda s: re.sub(r"[\W_]", "", s.lower())[:50]  # noqa: E731
    return a["date"] == b["date"] and n(a["text"]) == n(b["text"])


def unique(L):
    """The same post in several channels counts once (same day and the same start of the text)."""
    u = []
    for q in sorted(L, key=lambda q: CH.index(q["ch"])):
        if not any(same_post(q, x) for x in u):
            u.append(q)
    return u


if A.goals:
    M = json.load(open(A.goals, encoding="utf-8")); rd_goals = M.get("readings", {})
    goals = []
    for g in M["goals"]:
        vals = []
        for m in MONTHS:
            v, est = None, False
            if g["type"] == "category":
                v = len(unique([q for q in P if q["date"][:7] == m and q["cat"] in g["categories"]]))
            elif g["type"] == "views":
                v = out["monthly"]["views"].get(g["platform"], [None] * len(MONTHS))[MONTHS.index(m)]
            elif g["type"] in ("followers", "manual"):
                key = g.get("platform", g["id"])
                v = (rd.get(m, {}) or {}).get(key, rd_goals.get(m, {}).get(key))
                if v is None and g["type"] == "followers":  # estimate: the last reading plus new followers since
                    fr = last_reading(key, m)
                    if fr:
                        nf = d["days"].get(key, {}).get("follows", {})
                        v = int(fr[1] + sum(x for k, x in nf.items() if fr[0] < k[:7] <= m)); est = True
            vals.append(dict(m=m, v=v, est=est))
        cur = next((x for x in reversed(vals) if x["v"] is not None), None)
        if g.get("accumulate"):
            ytd = [x["v"] for x in vals if x["m"][:4] == MONTHS[-1][:4] and x["v"] is not None]
            now = sum(ytd) if ytd else None
        else:
            now = cur["v"] if cur else None
        if now is None:
            pct = None
        elif g.get("per") == "month" or g.get("accumulate"):
            pct = round(now / g["target"] * 100)
        else:  # from the start value towards the target
            span = g["target"] - g["start_value"]
            pct = round((now - g["start_value"]) / span * 100) if span else None
        goals.append(dict(g, values=vals, now=now, now_estimated=bool(cur and cur["est"]), percent=pct))
    out["goals"] = dict(status=M.get("status"), year=M.get("year"), list=goals)

dst = os.path.join(A.work, "agg.json")
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=0)
print("Wrote", dst)
for ch in CH:
    print(ch, out["kpi"][ch])
if "goals" in out:
    for g in out["goals"]["list"]:
        print("Goal", g["id"], g["title"], "now", g["now"], "target", g["target"], f'{g["percent"]} %', [x["v"] for x in g["values"]])
