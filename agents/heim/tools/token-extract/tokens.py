#!/usr/bin/env python3
"""List the design values a built page uses, and compare them with the brand's tokens.

    extract <source>... [--json] [--top N]
    diff    <source>... [--tokens FILE] [--project P] [--heim DIR] [--json]

A source is a CSS or HTML file (also .scss, .less, .vue, .svelte), a folder of them,
or an http(s) URL (the page and its stylesheets are fetched). It reads the declared
CSS, not the browser's computed styles. The tokens file is --tokens, else `look:` in
the project's feature.yaml, else `look:` in the floor plan, else tokens.css or
design-tokens.md in the brand folder (../heim-floor/floor.py). See tool.md.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "heim-floor"))
import floor  # noqa: E402

EXTS = {".css", ".scss", ".less", ".html", ".htm", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", ".venv", "__pycache__", ".next", ".cache"}
MAX_BYTES = 2_000_000
MAX_SHEETS = 20

GROUPS = {
    "colour": "Colours", "font-family": "Font families", "font-size": "Font sizes",
    "font-weight": "Font weights", "line-height": "Line heights", "letter-spacing": "Letter spacing",
    "spacing": "Spacing", "radius": "Radii", "shadow": "Shadows",
}
SPACING_PROPS = re.compile(r"^(margin|padding)(-(top|right|bottom|left|block|inline)(-(start|end))?)?$|^(row-|column-)?gap$")
RADIUS_PROPS = re.compile(r"^border(-(top|bottom|start|end)-(left|right|start|end))?-radius$")

HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
FUNC = re.compile(r"\b(rgba?|hsla?)\(\s*([^)]*)\)", re.IGNORECASE)
LENGTH = re.compile(r"^-?(\d+\.?\d*|\.\d+)(px|rem|em|%|vw|vh|vmin|vmax|ch|ex|pt)$")
VAR = re.compile(r"var\(\s*(--[\w-]+)")


class Refused(Exception):
    pass


# ---------- normalising ----------

def hex_of(r: float, g: float, b: float, a: float = 1.0) -> str:
    rgb = "".join(f"{max(0, min(255, round(c))):02x}" for c in (r, g, b))
    return f"#{rgb}" if a >= 1 else f"#{rgb}{max(0, min(255, round(a * 255))):02x}"


def norm_hex(h: str) -> str:
    h = h.lower()[1:]
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    if len(h) == 8 and h.endswith("ff"):
        h = h[:6]
    return "#" + h


def num(part: str, scale: float) -> float:
    part = part.strip()
    return float(part[:-1]) * scale / 100 if part.endswith("%") else float(part)


def norm_func(kind: str, args: str) -> str | None:
    parts = [p for p in re.split(r"[\s,/]+", args.strip()) if p]
    if len(parts) < 3 or any("var(" in p or "calc" in p for p in parts):
        return None
    try:
        alpha = num(parts[3], 1) if len(parts) > 3 else 1.0
        if kind.lower().startswith("rgb"):
            return hex_of(num(parts[0], 255), num(parts[1], 255), num(parts[2], 255), alpha)
        hue = float(re.sub(r"deg$", "", parts[0])) / 360
        r, g, b = colorsys.hls_to_rgb(hue % 1, num(parts[2], 1) if parts[2].endswith("%") else float(parts[2]) / 100,
                                      num(parts[1], 1) if parts[1].endswith("%") else float(parts[1]) / 100)
        return hex_of(r * 255, g * 255, b * 255, alpha)
    except ValueError:
        return None


def colours_in(value: str) -> list[str]:
    value = re.sub(r"url\([^)]*\)", "", value)
    value = re.sub(r"var\([^()]*(\([^()]*\))?[^()]*\)", "", value)     # a var() and its fallback are token uses
    found = [norm_hex(m.group(0)) for m in HEX.finditer(value)]
    for m in FUNC.finditer(value):
        c = norm_func(m.group(1), m.group(2))
        if c:
            found.append(c)
    return found


def first_family(value: str) -> str:
    return value.split(",")[0].strip().strip("'\"").lower()


def px(value: str) -> float | None:
    m = re.fullmatch(r"(-?\d*\.?\d+)(px|rem)", value.strip().lower())
    if not m:
        return None
    return float(m.group(1)) * (16 if m.group(2) == "rem" else 1)


def lengths_in(value: str) -> list[str]:
    value = re.sub(r"var\([^()]*(\([^()]*\))?[^()]*\)", "", value)
    value = re.sub(r"calc\([^()]*(\([^()]*\))?[^()]*\)", "", value)
    return [t.lower() for t in value.split() if LENGTH.match(t.lower()) and float(re.match(r"-?[\d.]+", t).group()) != 0]


# ---------- reading sources ----------

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.css: list[str] = []
        self.sheets: list[str] = []
        self._in_style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "style":
            self._in_style = True
        if tag == "link" and "stylesheet" in (a.get("rel") or "").lower() and a.get("href"):
            self.sheets.append(a["href"])
        if a.get("style"):
            self.css.append("{" + a["style"] + "}")

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False

    def handle_data(self, data):
        if self._in_style:
            self.css.append(data)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "heim-token-extract/0.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:     # noqa: S310 (the person gave the URL)
        return resp.read(MAX_BYTES).decode(resp.headers.get_content_charset() or "utf-8", "replace")


def read_source(src: str, notes: list[str]) -> list[tuple[str, str]]:
    """[(label, css text)] for one source."""
    if re.match(r"https?://", src):
        html = fetch(src)
        p = PageParser()
        p.feed(html)
        out = [(src, "\n".join(p.css))]
        for href in p.sheets[:MAX_SHEETS]:
            u = urllib.parse.urljoin(src, href)
            try:
                out.append((u, fetch(u)))
            except OSError as e:
                notes.append(f"could not fetch {u}: {e}")
        return out
    path = Path(src)
    if path.is_dir():
        files = sorted(p for p in path.rglob("*") if p.suffix.lower() in EXTS and p.is_file()
                       and not (set(p.relative_to(path).parts) & SKIP_DIRS))
        if not files:
            notes.append(f"no CSS or HTML files in {src}")
        return [pair for f in files for pair in read_source(str(f), notes)]
    if not path.is_file():
        raise Refused(f"{src} is not a file, a folder or a URL")
    path = path.resolve()
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() in (".css", ".scss", ".less"):
        return [(str(path), text)]
    p = PageParser()
    p.feed(text)
    out = [(str(path), "\n".join(p.css))]
    for href in p.sheets:
        if re.match(r"(https?:)?//", href):
            notes.append(f"{path.name}: the stylesheet {href} is remote and not read (give the page's URL to include it)")
            continue
        sheet = (path.parent / href.split("?")[0]).resolve()
        if sheet.is_file():
            out.append((str(sheet), sheet.read_text(encoding="utf-8", errors="replace")))
        else:
            notes.append(f"{path.name}: the stylesheet {href} was not found")
    return out


def declarations(css: str):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    for block in re.findall(r"\{([^{}]*)\}", css):
        for decl in block.split(";"):
            if ":" in decl:
                prop, value = decl.split(":", 1)
                prop = prop.strip().lower()
                value = re.sub(r"\s*!important\s*$", "", value.strip())
                if prop and value and re.fullmatch(r"-{0,2}[a-z][\w-]*", prop):
                    yield prop, value


class Found:
    def __init__(self):
        self.values: dict[str, Counter] = defaultdict(Counter)
        self.defined: dict[str, str] = {}
        self.uses: Counter = Counter()

    def add(self, prop: str, value: str):
        for name in VAR.findall(value):
            self.uses[name] += 1
        if prop.startswith("--"):
            self.defined[prop] = value
            return
        for c in colours_in(value):
            self.values["colour"][c] += 1
        if "var(" in value:
            return
        if prop == "font-family":
            self.values["font-family"][value] += 1
        elif prop in ("font-size", "font-weight", "line-height", "letter-spacing"):
            if not re.fullmatch(r"inherit|initial|unset|normal|revert", value):
                self.values[prop][value.lower()] += 1
        elif SPACING_PROPS.match(prop):
            for v in lengths_in(value):
                self.values["spacing"][v] += 1
        elif RADIUS_PROPS.match(prop):
            for v in lengths_in(value):
                self.values["radius"][v] += 1
        elif prop == "box-shadow" and value != "none":
            self.values["shadow"][value] += 1


def scan(sources: list[str]) -> tuple[Found, list[str], list[str]]:
    found, notes, labels = Found(), [], []
    for src in sources:
        for label, css in read_source(src, notes):
            if label in labels:          # a stylesheet linked from a page and also in the folder
                continue
            labels.append(label)
            for prop, value in declarations(css):
                found.add(prop, value)
    return found, labels, notes


# ---------- tokens ----------

def read_tokens(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    tokens: dict[str, str] = {}
    if path.suffix.lower() == ".md":
        header = None
        for line in text.splitlines():
            if not line.strip().startswith("|"):
                header = None
                continue
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if header is None:
                header = [c.lower() for c in cells]
                continue
            if set("".join(cells)) <= set("-: ") or "token" not in header or "value" not in header:
                continue
            name, value = cells[header.index("token")], cells[header.index("value")]
            if name and value:
                tokens[name if name.startswith("--") else name] = value
    else:
        for prop, value in declarations(text):
            if prop.startswith("--"):
                tokens[prop] = value
    resolved = {}
    for name, value in tokens.items():
        v, seen = value, set()
        while (m := re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,[^)]*)?\)", v.strip())) and m.group(1) in tokens and m.group(1) not in seen:
            seen.add(m.group(1))
            v = tokens[m.group(1)]
        resolved[name] = v
    return resolved


def find_tokens_file(a) -> tuple[Path, str]:
    if a.tokens:
        p = Path(a.tokens)
        if not p.is_file():
            raise Refused(f"no tokens file at {a.tokens}")
        return p, "--tokens"
    f = floor.load(heim=a.heim)
    if a.project:
        for pf in f.projects:
            card = pf / a.project / "feature.yaml"
            if card.is_file():
                look = floor.read_yaml(card).get("look")
                if look and (card.parent / str(look)).is_file():
                    return card.parent / str(look), f"look: in {f.rel(card)}"
    look = f.config.get("look")
    if look:
        base = f.root if f.format == 2 else f.heimdocs
        if (base / str(look)).is_file():
            return base / str(look), f"look: in {f.rel(f.plan)}"
    brand = floor.brand_folder(f)
    if brand:
        for rel in ("design-system/tokens.css", "visual-identity/tokens.css", "design-system/design-tokens.md", "design-tokens.md"):
            if (brand / rel).is_file():
                return brand / rel, "the brand folder"
    raise Refused("no tokens file: pass --tokens, or set look: in the floor plan or the project's feature.yaml")


KINDS = (("radius", "radius"), ("weight", "font-weight"), ("leading", "line-height"), ("line-height", "line-height"),
         ("tracking", "letter-spacing"), ("letter", "letter-spacing"), ("space", "spacing"), ("gap", "spacing"),
         ("pad", "spacing"), ("margin", "spacing"), ("size", "font-size"), ("text", "font-size"), ("font", "font-size"))


def token_kind(name: str) -> str | None:
    """What a length token is for, from its name (--space-md, --radius); None when the name does not say."""
    n = name.lower()
    return next((kind for word, kind in KINDS if word in n), None)


def diff(found: Found, tokens: dict[str, str]) -> dict:
    by_colour = defaultdict(list)
    by_family = defaultdict(list)
    by_px = defaultdict(list)
    by_raw = defaultdict(list)
    for name, value in tokens.items():
        cs = colours_in(value)
        if cs and len(cs) == 1 and len(value.split()) == 1:
            by_colour[cs[0]].append(name)
        elif "," in value or re.search(r"[\"']", value):
            by_family[first_family(value)].append(name)
        elif px(value) is not None:
            by_px[px(value)].append(name)
        by_raw[value.strip().lower()].append(name)
    hard, unknown = [], []
    for group, counter in found.values.items():
        for value, n in counter.most_common():
            if group == "colour":
                match = by_colour.get(value)
            elif group == "font-family":
                match = by_family.get(first_family(value))
            elif px(value) is not None:
                match = by_px.get(px(value))
            else:
                match = by_raw.get(value.strip().lower())
            if match and group not in ("colour", "font-family"):
                match = [t for t in match if token_kind(t) in (None, group)]
            (hard if match else unknown).append({"group": group, "value": value, "count": n, "tokens": match or []})
    known = set(tokens) | set(found.defined)
    undefined = sorted(n for n in found.uses if n not in known)
    used = {n for n in found.uses if n in tokens}
    matched = {t for h in hard for t in h["tokens"]}
    unused = sorted(n for n in tokens if n not in used and n not in matched)
    return {"hard_coded": hard, "no_token": unknown, "undefined_vars": undefined,
            "token_uses": {n: found.uses[n] for n in sorted(used)}, "unused_tokens": unused}


# ---------- output ----------

def print_values(found: Found, top: int) -> None:
    for group, title in GROUPS.items():
        counter = found.values.get(group)
        if not counter:
            continue
        print(f"\n{title} ({len(counter)})")
        for value, n in counter.most_common(top):
            print(f"  {n:>4} x  {value}")
        if len(counter) > top:
            print(f"  … {len(counter) - top} more (--top)")
    if found.defined:
        print(f"\nCustom properties defined here ({len(found.defined)})")
        for name, value in list(found.defined.items())[:top]:
            print(f"  {name}: {value}")
    if found.uses:
        print(f"\nTokens used through var() ({len(found.uses)})")
        print("  " + ", ".join(f"{n} x{c}" for n, c in found.uses.most_common(top)))


def main() -> int:
    floor.utf8_stdout()
    ap = argparse.ArgumentParser(description="Design values in use, and how they meet the brand's tokens (see tool.md).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("extract", "diff"):
        s = sub.add_parser(name)
        s.add_argument("source", nargs="+", help="a CSS or HTML file, a folder, or a URL")
        s.add_argument("--json", action="store_true")
        s.add_argument("--top", type=int, default=15, help="values shown per group (default 15)")
        if name == "diff":
            s.add_argument("--tokens", help="the tokens file (CSS custom properties, or a markdown table Token | Value)")
            s.add_argument("--project", help="a project whose feature.yaml has its own look:")
            s.add_argument("--heim", help="the Heim's folder (default: the nearest at or above here)")
    a = ap.parse_args()
    try:
        found, labels, notes = scan(a.source)
        if a.cmd == "diff":
            tokens_path, why = find_tokens_file(a)
            tokens = read_tokens(tokens_path)
            if not tokens:
                raise Refused(f"{tokens_path} holds no tokens (no --custom-properties, no Token | Value table)")
    except Refused as e:
        print(f"Refused: {e}", file=sys.stderr)
        return 1
    except (floor.FloorError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    if a.cmd == "extract":
        if a.json:
            print(json.dumps({"sources": labels, "notes": notes,
                              "values": {g: dict(c.most_common()) for g, c in found.values.items()},
                              "defined": found.defined, "var_uses": dict(found.uses)}, ensure_ascii=False, indent=2))
            return 0
        print(f"Read {len(labels)} source{'s' if len(labels) != 1 else ''}: " + ", ".join(Path(l).name or l for l in labels[:6])
              + (" …" if len(labels) > 6 else ""))
        for n in notes:
            print(f"Note: {n}")
        print_values(found, a.top)
        return 0

    d = diff(found, tokens)
    if a.json:
        print(json.dumps({"tokens_file": str(tokens_path), "sources": labels, "notes": notes, **d}, ensure_ascii=False, indent=2))
    else:
        print(f"Tokens:  {tokens_path}  ({len(tokens)} tokens, from {why})")
        print(f"Sources: {len(labels)} read")
        for n in notes:
            print(f"Note: {n}")
        if d["hard_coded"]:
            print("\nHard-coded, but a token has the value: use the token")
            for h in d["hard_coded"][:a.top * 3]:
                print(f"  {GROUPS[h['group']]:15} {h['value'][:40]:40} x{h['count']:<4} = {', '.join(h['tokens'])}")
        if d["no_token"]:
            print("\nNo token has the value: a proposal for a new token, or a change to the page")
            for h in d["no_token"][:a.top * 3]:
                print(f"  {GROUPS[h['group']]:15} {h['value'][:40]:40} x{h['count']}")
        if d["undefined_vars"]:
            print("\nvar() names defined neither in the tokens nor in the sources")
            print("  " + ", ".join(d["undefined_vars"]))
        if d["token_uses"]:
            print("\nTokens used through var(): " + ", ".join(f"{n} x{c}" for n, c in d["token_uses"].items()))
        if d["unused_tokens"]:
            print("Tokens not used in these sources: " + ", ".join(d["unused_tokens"]))
        print(f"\n{len(d['hard_coded'])} hard-coded values that have a token, {len(d['no_token'])} values with no token, "
              f"{len(d['undefined_vars'])} undefined var() names. "
              + ("Clean." if not (d["hard_coded"] or d["no_token"] or d["undefined_vars"]) else "Findings."))
    return 1 if (d["hard_coded"] or d["no_token"] or d["undefined_vars"]) else 0


if __name__ == "__main__":
    sys.exit(main())
