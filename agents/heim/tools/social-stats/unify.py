"""Step 1: every post for one brand in one list, with category, local time and an index against the channel's median.

  python unify.py --settings <client>/communication/channels/social-stats.json --brand <id> \
                  --stats "<client drive>/projects/<project>/stats/<brand>" --work <work folder> \
                  --from 2026-10-01 --to 2026-10-31

The index (100 = the channel's median) is counted against the reference period, by default the twelve months
up to --to, so that one month is compared with an ordinary post in the channel and not only with itself.
Writes <work folder>/posts.json and lists the posts that fell into the catch-all category, so the rules can be tuned.
"""
import argparse, json, os, re, sys, statistics as st, collections as C, datetime as dt

sys.dont_write_bytecode = True
for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_exports as rx  # noqa: E402

a = argparse.ArgumentParser(description="Step 1 of social-stats: unify a brand's exports into posts.json (see tool.md).")
a.add_argument("--settings", required=True, help="the client's social-stats settings (JSON); see example/settings.json")
a.add_argument("--brand", required=True, help="a brand id in the settings")
a.add_argument("--stats", required=True, help="the brand's export folder, with linkedin/, facebook/, instagram/, tiktok/")
a.add_argument("--work", required=True, help="work folder; posts.json is written here")
a.add_argument("--from", dest="start", required=True, help="first day of the period, YYYY-MM-DD")
a.add_argument("--to", dest="end", required=True, help="last day of the period, YYYY-MM-DD")
a.add_argument("--reference-from", help="start of the period the index is counted against (default: twelve months before --to)")
A = a.parse_args()

S = json.load(open(A.settings, encoding="utf-8"))
brands = {b["id"]: b for b in S.get("brands", [])}
if A.brand not in brands:
    sys.exit(f"No brand '{A.brand}' in {A.settings}. Brands: {', '.join(brands) or '(none)'}")
vm = brands[A.brand]
cat_set = vm.get("categories", "default")
if cat_set not in S.get("categories", {}):
    sys.exit(f"No category set '{cat_set}' in {A.settings}.")
K = S["categories"][cat_set]
OTHER = K.get("other", "Other")
rx.set_timezone(S.get("timezone", "UTC"))
start, end = dt.date.fromisoformat(A.start), dt.date.fromisoformat(A.end)
ref = dt.date.fromisoformat(A.reference_from) if A.reference_from else end - dt.timedelta(days=365)

posts, days, missing = rx.brand(A.stats, vm["accounts"])
if missing:
    print("No exports for:", ", ".join(missing), file=sys.stderr)


def cat(t):
    for r in K.get("rules", []):
        if re.search(r["words"], t):
            return r["name"]
    return OTHER


for q in posts:
    q["cat"] = cat(q["text"][:160].lower())  # the category is decided by the start of the text, so baselines stay comparable
    q["er"] = q["eng"] / q["views"] if q["views"] else 0

refposts = [q for q in posts if ref <= dt.date.fromisoformat(q["date"]) <= end]
chans = [rx.NAMES[k["platform"]] for k in vm["accounts"] if rx.NAMES[k["platform"]] not in missing]
med = {}
for ch in chans:
    L = [q for q in refposts if q["ch"] == ch]
    med[ch] = (st.median(q["views"] for q in L), st.median(q["er"] for q in L)) if L else (0, 0)
for q in posts:
    mv, me = med.get(q["ch"], (0, 0))
    q["vi"] = round(q["views"] / mv * 100) if mv else None
    q["ei"] = round(q["er"] / me * 100) if me else None

period = [q for q in posts if start <= dt.date.fromisoformat(q["date"]) <= end]
print("Medians", f"{ref} to {end}", {k: (round(v[0]), round(v[1] * 100, 2)) for k, v in med.items()})
print("Posts in the period", dict(C.Counter(q["ch"] for q in period)))
print(dict(C.Counter((q["ch"], q["cat"]) for q in period)))
ov = [q for q in period if q["cat"] == OTHER]
print(f"\n== {OTHER}: {len(ov)} of {len(period)} ({round(len(ov) / max(1, len(period)) * 100)} %)")
for q in ov[:40]:
    print("   ", q["ch"][:2], q["date"], q["text"][:110])

os.makedirs(A.work, exist_ok=True)
out = os.path.join(A.work, "posts.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(dict(brand=dict(id=vm["id"], name=vm["name"], categories=cat_set, theme=vm.get("theme")),
                   accounts=vm["accounts"], channels=chans, missing=missing, start=A.start, end=A.end,
                   reference=[str(ref), str(end)], other=OTHER, hide=K.get("hide", []), locale=S.get("locale", "en-GB"),
                   posts=period, medians=med, days=days), fh, ensure_ascii=False)
print("\nWrote", out)
