"""Step 3: builds the report from the template, the brand's theme, the numbers and the texts.

  python report.py --data <work folder>/agg.json --texts <project>/reports/<report>/texts.json \
                   --out <project>/reports/<report>/report.html [--settings <social-stats.json>] [--theme <id>] [--pdf <file.pdf>]

--settings: the client's settings, where the brand's theme (colours, fonts, logo) is. Without a theme the
            template's neutral colours are used.
--theme:    a theme id in the settings (default: the brand's own).
--pdf:      also writes an A4 PDF with headless Chrome (Chrome must be installed; nothing else).
"""
import argparse, base64, io, json, os, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))

a = argparse.ArgumentParser(description="Step 3 of social-stats: build the HTML (and PDF) report (see tool.md).")
a.add_argument("--data", required=True, help="agg.json from aggregate.py")
a.add_argument("--texts", required=True, help="the report's texts.json (start from example/texts-*.json)")
a.add_argument("--out", required=True, help="the HTML file to write; an existing file is refused unless --force")
a.add_argument("--settings", help="the client's social-stats settings, for the theme")
a.add_argument("--theme", help="a theme id in the settings (default: the brand's)")
a.add_argument("--pdf", help="also write an A4 PDF here with headless Chrome")
a.add_argument("--force", action="store_true", help="overwrite an existing --out or --pdf")
A = a.parse_args()

for path in (A.out, A.pdf):
    if path and os.path.exists(path) and not A.force:
        sys.exit(f"{path} exists. Choose another name, or pass --force to overwrite it.")

D = json.load(open(A.data, encoding="utf-8")); T = json.load(open(A.texts, encoding="utf-8"))
S = json.load(open(A.settings, encoding="utf-8")) if A.settings else {}
base = os.path.dirname(os.path.abspath(A.settings)) if A.settings else HERE
theme_id = A.theme or (D.get("brand") or {}).get("theme")
themes = S.get("themes", {})
if A.theme and A.theme not in themes:
    sys.exit(f"No theme '{A.theme}' in the settings. Themes: {', '.join(themes) or '(none)'}")
theme = themes.get(theme_id or "", {})
if not theme:
    print("No theme for this brand: the template's neutral colours are used.", file=sys.stderr)
if theme.get("provisional") and "provisional" not in T:
    T["provisional"] = "The colours are provisional: " + theme["provisional"].split(". ")[0].rstrip(".") + "."


def block(sel, v):
    return sel + "{" + " ".join(f"{k}:{x};" for k, x in v.items()) + "}"


css = ""
if theme.get("light"):
    css = block(":root", theme["light"])
if theme.get("dark"):
    dark = dict(theme["dark"], **{"color-scheme": "dark"})
    css += "\n@media (prefers-color-scheme: dark){" + block(':root:not([data-theme="light"])', dark) + "}\n" + block(':root[data-theme="dark"]', dark)
fonts = (f'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="stylesheet" href="{theme["fonts"]}">'
         if theme.get("fonts") else "")
logo = None
lp = os.path.join(base, theme["logo"]) if theme.get("logo") else None
if lp and os.path.exists(lp) and lp.lower().endswith(".svg"):
    logo = re.sub(r'\s(width|height)="[^"]*"', "", open(lp, encoding="utf-8").read().strip())
    logo = re.sub(r"<\?xml[^>]*>", "", logo)
elif lp and os.path.exists(lp):  # PNG or JPG: shrunk and embedded in the page
    try:
        from PIL import Image
        im = Image.open(lp); im.thumbnail((360, 360)); buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
        logo = f'<img alt="" src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">'
    except ImportError:
        print("A PNG or JPG logo needs Pillow (pip install pillow); use an SVG, or the report goes without the logo.", file=sys.stderr)
elif lp:
    print(f"The theme's logo {lp} does not exist; the report goes without it.", file=sys.stderr)
extra = theme.get("css", "")  # the theme's own rules, last in the style so they win over the template's


def js(x):  # JSON that is safe inside <script>
    return json.dumps(x, ensure_ascii=False).replace("</", "<\\/")


left = re.findall(r"‹[^›]*›", json.dumps(T, ensure_ascii=False))
if left:
    print(f"Placeholders left in the texts ({len(left)}), e.g. {left[0]}: replace everything inside ‹ › before showing it.", file=sys.stderr)

title = re.sub(r"<[^>]+>", "", T.get("tab") or T["title"])
lang = (T.get("locale") or D.get("locale") or "en-GB").split("-")[0]
html = open(os.path.join(HERE, "report-template.html"), encoding="utf-8").read()
html = html.replace("</style>", (extra + "\n" if extra else "") + "</style>", 1)
for k, v in [("__LANG__", lang), ("__TITLE__", title), ("__FONTS__", fonts), ("__THEME__", css),
             ("__DATA__", js(D)), ("__TEXTS__", js(T)), ("__LOGO__", js(logo))]:
    html = html.replace(k, v, 1)
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(html)
print("Wrote", A.out)

if A.pdf:
    chrome = next((c for c in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("google-chrome") or "", shutil.which("chromium") or ""] if c and os.path.exists(c)), None)
    if not chrome:
        sys.exit("Cannot find Chrome for the PDF.")
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "report.html")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(html)
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                        f"--print-to-pdf={os.path.abspath(A.pdf)}", "file:///" + src.replace(os.sep, "/").lstrip("/")],
                       check=True, capture_output=True)
    print("Wrote", A.pdf)
