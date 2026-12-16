"""LinkedIn's numbers in detail, for the year's analysis: months, sponsored and organic, the top posts,
followers and visitors. Prints plain text; nothing is written.

  python linkedin_detail.py "<client drive>/projects/<project>/stats/<brand>/linkedin"

Reads the newest *_content_*, *_followers_* and *_visitors_* export in the folder (.xls needs xlrd; .xlsx works as is).
"""
import argparse, glob, os, sys, statistics as st, collections as C

sys.dont_write_bytecode = True
for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_exports as rx  # noqa: E402

a = argparse.ArgumentParser(description="Print LinkedIn's export in detail for the year's analysis (see tool.md).")
a.add_argument("folder", help="the brand's linkedin/ export folder")
A = a.parse_args()


def book(kind):
    files = sorted(glob.glob(os.path.join(A.folder, f"*_{kind}_*.xls*")))
    return rx.sheets(files[-1]) if files else None


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def date(s):
    return rx.us_date(s).date()


content = book("content")
if not content:
    sys.exit(f"No *_content_* export in {A.folder}.")

# Daily metrics per month
rows = content["Metrics"]; hdr = rows[1]; days = [dict(zip(hdr, r)) for r in rows[2:]]
COLS = ["Impressions (organic)", "Impressions (sponsored)", "Clicks (total)", "Reactions (total)", "Comments (total)", "Reposts (total)"]
mon = C.defaultdict(C.Counter)
for r in days:
    k = date(r["Date"]).strftime("%Y-%m")
    for c in COLS:
        mon[k][c] += f(r.get(c))
print("MONTH impr_org impr_spons clicks reactions comments reposts eng%")
tot = C.Counter()
for k in sorted(mon):
    v = mon[k]; tot.update(v)
    eng = (v["Clicks (total)"] + v["Reactions (total)"] + v["Comments (total)"] + v["Reposts (total)"]) / \
        max(1, v["Impressions (organic)"] + v["Impressions (sponsored)"]) * 100
    print(k, *[int(v[c]) for c in COLS], f"{eng:.1f}")
print("TOTAL", dict(tot))

# Posts
rows = content["All posts"]; hdr = rows[1]; posts = [dict(zip(hdr, r)) for r in rows[2:]]
for q in posts:
    q["d"] = date(q["Created date"]); q["imp"] = f(q.get("Impressions")); q["er"] = f(q.get("Engagement rate"))
    q["cl"] = f(q.get("Clicks")); q["lk"] = f(q.get("Likes")); q["cm"] = f(q.get("Comments")); q["rp"] = f(q.get("Reposts"))
if not posts:
    sys.exit("No posts in the export.")
print("\nPOSTS", len(posts), "types", dict(C.Counter(q.get("Post type") for q in posts)),
      "audience", dict(C.Counter(q.get("Audience") for q in posts)))
print("content type", dict(C.Counter(q.get("Content Type") or "(empty)" for q in posts)))
print("posted by", C.Counter(q.get("Posted by") for q in posts).most_common())
pm = C.defaultdict(list)
for q in posts:
    pm[q["d"].strftime("%Y-%m")].append(q)
print("MONTH n median_imp mean_imp median_er% sum_likes")
for k in sorted(pm):
    L = pm[k]
    print(k, len(L), int(st.median(x["imp"] for x in L)), int(st.mean(x["imp"] for x in L)),
          f'{st.median(x["er"] for x in L) * 100:.1f}', int(sum(x["lk"] for x in L)))
print("overall median imp", st.median(q["imp"] for q in posts), "mean", round(st.mean(q["imp"] for q in posts)),
      "median er", st.median(q["er"] for q in posts))


def grp(key, label):
    g = C.defaultdict(list)
    for q in posts:
        g[key(q)].append(q)
    print(f"\nBY {label}: n median_imp median_er% median_likes")
    for k, L in sorted(g.items(), key=lambda kv: -len(kv[1])):
        print(" ", k, len(L), int(st.median(x["imp"] for x in L)), f'{st.median(x["er"] for x in L) * 100:.1f}', st.median(x["lk"] for x in L))


grp(lambda q: q.get("Content Type") or "(empty: text/image/link)", "CONTENT TYPE")
grp(lambda q: q["d"].strftime("%a"), "WEEKDAY")
grp(lambda q: q.get("Posted by"), "POSTED BY")
grp(lambda q: q.get("Post type"), "POST TYPE")


def show(L, n=12):
    for q in L[:n]:
        t = " ".join(str(q.get("Post title")).split())[:110]
        print(f'  {q["d"]} imp={int(q["imp"])} er={q["er"] * 100:.1f}% lk={int(q["lk"])} cm={int(q["cm"])} '
              f'rp={int(q["rp"])} cl={int(q["cl"])} [{q.get("Content Type")}] {t}')


print("\nTOP impressions"); show(sorted(posts, key=lambda q: -q["imp"]), 15)
print("\nTOP engagement rate (imp>=500)"); show(sorted([q for q in posts if q["imp"] >= 500], key=lambda q: -q["er"]), 12)
print("\nTOP likes"); show(sorted(posts, key=lambda q: -q["lk"]), 10)
print("\nBOTTOM impressions"); show(sorted(posts, key=lambda q: q["imp"]), 10)
print("\nSponsored"); show([q for q in posts if q.get("Post type") != "Organic"], 20)


def breakdown(wb):
    for name, rows in list(wb.items())[1:]:
        vals = sorted(((r[0], f(r[1])) for r in rows[1:] if len(r) > 1), key=lambda x: -x[1]); T = sum(v for _, v in vals) or 1
        print(" ", name, "total", int(T), [(a, int(b), f"{b / T * 100:.0f}%") for a, b in vals[:8]])


followers = book("followers")
if followers:
    rows = followers["New followers"]; h = rows[0]
    col = h.index("Total followers") if "Total followers" in h else 4
    fm = C.Counter()
    for v in rows[1:]:
        fm[date(v[0]).strftime("%Y-%m")] += f(v[col])
    print("\nNEW FOLLOWERS per month", sorted(fm.items()), "sum", sum(fm.values()))
    breakdown(followers)
else:
    print("\n(no *_followers_* export)")

visitors = book("visitors")
if visitors:
    rows = visitors["Visitor metrics"]; h = rows[0]
    VC = ["Total page views (total)", "Total page views (mobile)", "Overview page views (total)", "Jobs page views (total)", "Life page views (total)"]
    vm = C.defaultdict(C.Counter)
    for r in rows[1:]:
        v = dict(zip(h, r)); k = date(v["Date"]).strftime("%Y-%m")
        for c in VC:
            vm[k][c] += f(v.get(c))
    print("\nVISITORS month: views mobile overview jobs life")
    for k in sorted(vm):
        print(" ", k, *[int(vm[k][c]) for c in VC])
    breakdown(visitors)
else:
    print("\n(no *_visitors_* export)")
