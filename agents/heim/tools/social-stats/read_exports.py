"""Reads the platforms' statistics exports into one shape. Used by unify.py and linkedin_detail.py.

A brand's export folder holds one subfolder per platform (linkedin/, facebook/, instagram/, tiktok/).
Several exports in one folder are merged and the same post is counted once, so each month's new export
is simply put beside the old ones. The file names are in tool.md.

A post: dict(ch, date, wd, hour, fmt, views, eng, clicks, comments, text, id)
A day series: {"2026-01-01": number, ...}
"""
import csv, glob, os, re, datetime as dt
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def zone(name):
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        raise SystemExit(f"No time zone data for {name}. Windows has none of its own: pip install tzdata")


PT = None                              # Meta gives publish times in Pacific Time; loaded by set_timezone()
LOCAL = dt.timezone.utc                # the client's time zone, from the settings
NAMES = {"linkedin": "LinkedIn", "facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok"}


def set_timezone(name):
    global LOCAL, PT
    LOCAL = zone(name or "UTC")
    PT = zone("America/Los_Angeles")


def num(x):
    try:
        return float(str(x).replace(" ", "").replace(" ", "").replace(",", "")) if x not in (None, "") else 0.0
    except ValueError:
        return 0.0


def _post(ch, d, fmt, views, eng, clicks, comments, text, pid, hour=True):
    return dict(ch=ch, date=d.strftime("%Y-%m-%d"), wd=d.isoweekday(), hour=(d.hour + d.minute / 60) if hour else None,
                fmt=fmt, views=views, eng=eng, clicks=clicks, comments=comments,
                text=" ".join(str(text or "").split())[:300], id=str(pid))


def _uniq(posts):
    """The same post in several exports: the latest export wins (files are read in name order)."""
    out = {}
    for q in posts:
        out[q["id"]] = q
    return list(out.values())


def sheets(path):
    """{sheet name: rows} for an .xls (needs xlrd) or .xlsx (openpyxl) workbook."""
    if path.lower().endswith(".xls"):
        try:
            import xlrd
        except ImportError:
            raise SystemExit(f"Reading {os.path.basename(path)} needs xlrd (pip install xlrd), or save the file as .xlsx.")
        wb = xlrd.open_workbook(path)
        return {s.name: [s.row_values(r) for r in range(s.nrows)] for s in wb.sheets()}
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return {ws.title: [["" if c is None else c for c in r] for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}


def _sheet(path, name):
    s = sheets(path)
    if name not in s:
        raise SystemExit(f"{os.path.basename(path)}: no sheet '{name}'. Sheets: {list(s)}")
    return s[name]


def us_date(x):
    """LinkedIn's dates: text as 10/31/2026, or a date cell."""
    if isinstance(x, dt.datetime):
        return x
    if isinstance(x, dt.date):
        return dt.datetime(x.year, x.month, x.day)
    return dt.datetime.strptime(str(x).strip(), "%m/%d/%Y")


# ---------- LinkedIn: the page's admin view, Analytics, Export (.xls) ----------

def linkedin_posts(d):
    posts = []
    for f in sorted(glob.glob(os.path.join(d, "*_content_*.xls*"))):
        rows = _sheet(f, "All posts"); h = rows[1]
        for r in rows[2:]:
            q = dict(zip(h, r))
            if q.get("Post type") != "Organic":
                continue
            day = us_date(q["Created date"])
            posts.append(_post("LinkedIn", day, "Video" if q.get("Content Type") == "Video" else "Text, image or document",
                               num(q["Impressions"]), num(q["Likes"]) + num(q["Comments"]) + num(q["Reposts"]),
                               num(q["Clicks"]), num(q["Comments"]), q["Post title"],
                               q.get("Post link") or f"{day:%F}{str(q['Post title'])[:40]}", hour=False))
    return _uniq(posts)


def linkedin_days(d):
    """Views (organic and sponsored) and new followers per day."""
    views, spons, follows = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(d, "*_content_*.xls*"))):
        rows = _sheet(f, "Metrics"); h = rows[1]
        for r in rows[2:]:
            v = dict(zip(h, r)); k = us_date(v["Date"]).strftime("%Y-%m-%d")
            views[k] = num(v["Impressions (organic)"]); spons[k] = num(v["Impressions (sponsored)"])
    for f in sorted(glob.glob(os.path.join(d, "*_followers_*.xls*"))):
        rows = _sheet(f, "New followers"); h = rows[0]
        col = h.index("Total followers") if "Total followers" in h else 4
        for v in rows[1:]:
            follows[us_date(v[0]).strftime("%Y-%m-%d")] = num(v[col])
    return dict(views=views, sponsored=spons, follows=follows)


# ---------- Facebook and Instagram: Meta Business Suite, Insights ----------

META = {
    "facebook": dict(text="Title", fmt={"Photos": "Image", "Videos": "Video", "Links": "Link", "Events": "Event", "Text": "Text"},
                     eng=["Reactions", "Comments", "Shares"]),
    "instagram": dict(text="Description", fmt={"IG image": "Image", "IG carousel": "Carousel", "IG reel": "Reel"},
                      eng=["Likes", "Comments", "Shares", "Saves"]),
}


def meta_posts(d, platform):
    m = META[platform]; posts = []
    for f in sorted(glob.glob(os.path.join(d, "posts-*.csv"))):
        with open(f, encoding="utf-8-sig") as fh:
            for q in csv.DictReader(fh):
                day = dt.datetime.strptime(q["Publish time"], "%m/%d/%Y %H:%M").replace(tzinfo=PT).astimezone(LOCAL)
                posts.append(_post(NAMES[platform], day, m["fmt"].get(q["Post type"], q["Post type"]), num(q["Views"]),
                                   sum(num(q.get(k)) for k in m["eng"]), num(q.get("Total clicks", 0)), num(q["Comments"]),
                                   q.get(m["text"]) or q.get("Description") or "", q.get("Post ID") or q.get("Permalink")))
    return _uniq(posts)


def meta_series(path):
    """One chart under Results, exported as CSV (UTF-16 with a sep=, line): "2026-01-01T00:00:00","12"."""
    out = {}
    raw = open(path, "rb").read()
    txt = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig")
    for line in txt.splitlines():
        r = re.match(r'"?(\d{4}-\d{2}-\d{2})T[^",]*"?,"?([\d.]+)"?', line)
        if r:
            out[r.group(1)] = num(r.group(2))
    return out


def meta_days(d):
    """results-views*.csv and results-follows*.csv. Several files (one per month) are merged."""
    res = {}
    for key in ("views", "follows"):
        s = {}
        for f in sorted(glob.glob(os.path.join(d, f"results-{key}*.csv"))):
            s.update(meta_series(f))
        res[key] = s
    return res


# ---------- TikTok: TikTok Studio, Analytics, Download data ----------
# Not tried on a real export yet. The column names are guessed broadly, with aliases for an export in
# another interface language (Swedish shown). If they are not found the script stops and prints the
# headings, so they can be added here after the first export (see the tiktok-studio tool).

TT = dict(
    date=["Date posted", "Post time", "Posted on", "Publish time", "Date", "Datum"],
    text=["Video title", "Title", "Caption", "Description", "Videotitel"],
    views=["Video views", "Views", "Total views", "Visningar"],
    likes=["Likes", "Gilla-markeringar"], comments=["Comments", "Kommentarer"], shares=["Shares", "Delningar"],
    saves=["Saves", "Favorites", "Add to Favorites", "Sparade"], link=["Video link", "Link", "URL", "Video ID", "Post ID"],
    new_followers=["New followers", "Follower growth", "Followers gained", "Nya följare"],
)


def _rows(f):
    if f.lower().endswith((".xlsx", ".xlsm")):
        rows = next(iter(sheets(f).values()))
    else:
        with open(f, encoding="utf-8-sig") as fh:
            rows = list(csv.reader(fh))
    for i, r in enumerate(rows[:10]):  # the heading row is the first with both a date and a views column
        names = [str(c).strip() for c in r]
        if any(n in names for n in TT["views"]) and any(n in names for n in TT["date"]):
            return [dict(zip(names, x)) for x in rows[i + 1:]]
    raise SystemExit(f"TikTok: cannot find the columns in {f}. Headings: {rows[0] if rows else '(empty)'}. "
                     "Add them to TT in read_exports.py.")


def _pick(q, keys):
    for k in keys:
        if k in q and q[k] not in ("", None):
            return q[k]
    return None


def _date(x):
    if isinstance(x, dt.datetime):
        return x
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%m/%d/%Y %H:%M", "%m/%d/%Y", "%d/%m/%Y", "%B %d"):
        try:
            return dt.datetime.strptime(str(x).strip(), f)
        except ValueError:
            pass
    raise SystemExit(f"TikTok: unknown date format {x!r}. Add it to _date in read_exports.py.")


def tiktok_posts(d):
    posts = []
    for f in sorted(glob.glob(os.path.join(d, "posts-*.*"))):
        for q in _rows(f):
            if not _pick(q, TT["date"]):
                continue
            day = _date(_pick(q, TT["date"])); text = _pick(q, TT["text"]) or ""
            posts.append(_post("TikTok", day, "Video", num(_pick(q, TT["views"])),
                               sum(num(_pick(q, TT[k])) for k in ("likes", "comments", "shares", "saves")), 0,
                               num(_pick(q, TT["comments"])), text, _pick(q, TT["link"]) or f"{day:%F}{str(text)[:40]}",
                               hour=bool(day.hour or day.minute)))
    return _uniq(posts)


def tiktok_days(d):
    """overview-*.csv/xlsx: views and new followers per day, if the export has them."""
    views, follows = {}, {}
    for f in sorted(glob.glob(os.path.join(d, "overview-*.*"))):
        for q in _rows(f):
            x = _pick(q, TT["date"])
            if not x:
                continue
            k = _date(x).strftime("%Y-%m-%d")
            views[k] = num(_pick(q, TT["views"]))
            nf = _pick(q, TT["new_followers"])
            if nf is not None:
                follows[k] = num(nf)
    return dict(views=views, follows=follows)


# ---------- Everything for one brand ----------

def brand(statdir, accounts):
    """accounts: the brand's accounts in the settings. Returns (posts, day series per channel, missing channels)."""
    posts, days, missing = [], {}, []
    for k in accounts:
        p = k["platform"]; d = os.path.join(statdir, p); ch = NAMES[p]
        if not os.path.isdir(d) or not os.listdir(d):
            missing.append(ch); continue
        if p == "linkedin":
            posts += linkedin_posts(d); days[ch] = linkedin_days(d)
        elif p in META:
            posts += meta_posts(d, p); days[ch] = meta_days(d)
        elif p == "tiktok":
            posts += tiktok_posts(d); days[ch] = tiktok_days(d)
    return posts, days, missing
