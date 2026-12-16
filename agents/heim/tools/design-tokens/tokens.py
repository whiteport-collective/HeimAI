"""
tokens.py: a brand's design tokens, brand.tokens.json in the W3C format (DTCG 2025.10), and what is built
from them: tokens.css and DESIGN.md. Part of Heim (agents/heim/tools/design-tokens/tool.md).

    python tokens.py build <brand folder>/design-system      # tokens.css and DESIGN.md beside brand.tokens.json
    python tokens.py test                                    # the tool's checks
"""

import json
import re
import sys
from pathlib import Path

TOKENS = "brand.tokens.json"
EXT = "org.heimai"  # the $extensions key for what the W3C format has no place for (tool.md)


# ── brand.tokens.json (W3C DTCG 2025.10) ────────────────────────────────

def read_tokens(path):
    """Every token in a DTCG file, by dot path: {type, value (aliases resolved), alias, ext, description}."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    flat = {}

    def walk(node, trail, inherited):
        for k, v in node.items():
            if k.startswith("$") or not isinstance(v, dict):
                continue
            t = v.get("$type", inherited)
            if "$value" in v:
                flat[".".join(trail + [k])] = {"type": t, "raw": v["$value"], "ext": v.get("$extensions", {}).get(EXT, {}),
                                               "description": v.get("$description")}
            else:
                walk(v, trail + [k], t)

    walk(data, [], data.get("$type"))

    def alias(v):
        if isinstance(v, str) and re.fullmatch(r"\{[^{}]+\}", v):
            return v[1:-1]
        if isinstance(v, dict) and isinstance(v.get("$ref"), str) and v["$ref"].startswith("#/"):
            parts = [p for p in v["$ref"][2:].split("/") if p != "$value"]
            return ".".join(parts)
        return None

    def resolve(v, seen):
        a = alias(v)
        if a is not None:
            if a in seen or a not in flat:
                raise ValueError(f"{path}: the alias {{{a}}} names no token, or loops")
            return resolve(flat[a]["raw"], seen | {a})
        if isinstance(v, dict):
            return {k: resolve(x, seen) for k, x in v.items()}
        if isinstance(v, list):
            return [resolve(x, seen) for x in v]
        return v

    for name, tok in flat.items():
        tok["alias"] = alias(tok["raw"])
        tok["value"] = resolve(tok["raw"], {name})
        if tok["type"] is None and tok["alias"]:  # a type comes with the token an alias names
            target = tok["alias"]
            while flat[target]["type"] is None and flat[target]["alias"]:
                target = flat[target]["alias"]
            tok["type"] = flat[target]["type"]
    root = data.get("$extensions", {}).get(EXT, {})
    return {"name": root.get("name"), "lang": root.get("lang"), "description": data.get("$description"), "tokens": flat}


def _num(x):
    return "none" if x == "none" else (f"{x:.4f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x))


def css_colour(v):
    """A DTCG colour ({colorSpace, components, alpha?, hex?}) as CSS; a hex string as it is."""
    if isinstance(v, str):
        return v
    space, comps, alpha = v.get("colorSpace", "srgb"), v.get("components", []), v.get("alpha")
    if v.get("hex") and space == "srgb" and alpha in (None, 1):
        return v["hex"]
    c = [_num(x) for x in comps]
    tail = f" / {_num(alpha)}" if alpha not in (None, 1) else ""
    if space in ("oklch", "oklab", "lab", "lch"):
        return f"{space}({' '.join(c)}{tail})"
    if space in ("hsl", "hwb"):
        return f"{space}({c[0]} {c[1]}% {c[2]}%{tail})"
    return f"color({space} {' '.join(c)}{tail})"


GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace", "ui-rounded", "math", "emoji"}
WEIGHTS = {"thin": 100, "hairline": 100, "extra-light": 200, "ultra-light": 200, "light": 300, "normal": 400, "regular": 400,
           "book": 400, "medium": 500, "semi-bold": 600, "demi-bold": 600, "bold": 700, "extra-bold": 800, "ultra-bold": 800,
           "black": 900, "heavy": 900, "extra-black": 950, "ultra-black": 950}


def families(v):
    return [v] if isinstance(v, str) else list(v)


def css_value(t, v):
    """A token's value as CSS, or None for a type CSS has no single value for (typography, gradient …)."""
    if t == "color":
        return css_colour(v)
    if t in ("dimension", "duration"):
        return f"{_num(v['value'])}{v['unit']}" if isinstance(v, dict) else str(v)
    if t == "fontFamily":
        return ", ".join(f if f in GENERIC else f'"{f}"' for f in families(v))
    if t == "fontWeight":
        return str(WEIGHTS.get(v, v))
    if t == "number":
        return _num(v)
    if t == "cubicBezier":
        return f"cubic-bezier({', '.join(_num(x) for x in v)})"
    if t == "shadow":
        layers = v if isinstance(v, list) else [v]
        return ", ".join(" ".join(filter(None, ["inset" if s.get("inset") else "", *(css_value("dimension", s[k]) for k in ("offsetX", "offsetY", "blur", "spread")),
                                               css_colour(s["color"])])) for s in layers)
    return None


def font_imports(tokens):
    """@import lines for the typefaces: Google Fonts by family name (the weights the token names, else those the file uses), or the brand's own CSS."""
    weights = sorted({int(css_value("fontWeight", t["value"])) for t in tokens.values() if t["type"] == "fontWeight"} | {400, 700})
    out = []
    for t in tokens.values():
        if t["type"] != "fontFamily" or t["alias"]:
            continue
        source, first = t["ext"].get("source"), families(t["value"])[0]
        if source == "google-fonts":
            w = sorted(t["ext"].get("weights") or weights)
            line = f'@import url("https://fonts.googleapis.com/css2?family={first.replace(" ", "+")}:wght@{";".join(map(str, w))}&display=swap");'
        elif isinstance(source, str) and source.endswith(".css"):
            line = f'@import url("{source}");'
        else:
            continue
        if line not in out:
            out.append(line)
    return out


def tokens_css(spec):
    """tokens.css from a read brand.tokens.json: every token as a CSS variable, an alias as var()."""
    toks = spec["tokens"]
    var = lambda name: "--" + name.replace(".", "-")
    lines = ["/* Generated by Heim's design-tokens tool from brand.tokens.json. Do not edit: change brand.tokens.json and run",
             "   python agents/heim/tools/design-tokens/tokens.py build <this folder>   (agents/heim/tools/design-tokens/tool.md)"
             + (f"\n   lang: {spec['lang']}" if spec.get("lang") else "") + " */",
             *font_imports(toks), "", ":root {"]
    group = None
    for name, t in toks.items():
        value = var(t["alias"]) if t["alias"] in toks and css_value(toks[t["alias"]]["type"], toks[t["alias"]]["value"]) else None
        value = f"var({value})" if value else css_value(t["type"], t["value"])
        if value is None:
            continue
        top = name.split(".")[0] if "." in name else ""
        if top != group:
            label = {"heim": "Heim roles", "": "The brand's own"}.get(top, top)
            lines.append(f"\n  /* {label} */" if group is not None else f"  /* {label} */")
            group = top
        lines.append(f"  {var(name)}: {value};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def design_md(spec, prose=None):
    """DESIGN.md (Google Labs, alpha) from a read brand.tokens.json: the tokens as YAML front matter, the prose from visual-identity.md (design-tokens.md before decision 51)."""
    toks, q = spec["tokens"], lambda x: json.dumps(x, ensure_ascii=False)
    role = lambda r: toks.get(f"heim.{r}")
    val = lambda t: css_value(t["type"], t["value"]) if t else None
    first = lambda r: families(role(r)["value"])[0] if role(r) else None
    fm = ["---", "version: alpha", f"name: {q(spec['name'] or 'Brand')}"]
    if spec["description"]:
        fm.append(f"description: {q(spec['description'])}")
    if spec.get("lang"):
        fm.append(f"lang: {spec['lang']}")
    colours = {n: t for n, t in toks.items() if t["type"] == "color"}
    if colours:
        fm.append("colors:")
        if role("accent"):
            fm.append(f"  primary: {q(val(role('accent')))}")
        groups = {}
        for n, t in colours.items():
            parts = n.split(".")
            groups.setdefault(parts[0] if len(parts) > 1 else "", []).append((parts[-1] if len(parts) == 2 else "-".join(parts[1:]) or parts[0], t))
        for g, items in groups.items():
            if g in ("", "color"):
                fm += [f"  {k}: {q(val(t))}" for k, t in items]
            else:
                fm.append(f"  {g}:")
                fm += [f"    {k}: {q(val(t))}" for k, t in items]
    # The typography: the Heim roles (display, body, mono), then each of the brand's own typefaces no role already
    # names, under its own name (`font.headline` becomes `headline`, with `size.headline` and `weight.headline` when
    # the file has them). A brand without Heim roles keeps its typography (Mårten, 2026-12-03: the glass keeps its
    # own look, so a brand may have no `heim` group at all).
    weight = val(role("heading-weight")) or "600"
    faces = [(key, first(r), w, None) for key, r, w in [("display", "font-display", weight), ("body", "font-body", "400"), ("mono", "font-mono", "400")] if role(r)]
    named = {f[1] for f in faces}
    for n, t in toks.items():
        if t["type"] != "fontFamily" or t["alias"] or n.startswith("heim.") or families(t["value"])[0] in named:
            continue
        name = n.split(".")[-1]
        key = name if name not in {f[0] for f in faces} else f"brand-{name}"
        size, wt = toks.get(f"size.{name}"), toks.get(f"weight.{name}")
        faces.append((key, families(t["value"])[0], val(wt) if wt else "400", val(size) if size and size["type"] == "dimension" else None))
    if faces:
        fm.append("typography:")
        for key, family, w, size in faces:
            fm.append(f"  {key}:\n    fontFamily: {q(family)}" + (f"\n    fontSize: {q(size)}" if size else "") + f"\n    fontWeight: {w}")
    if role("radius"):
        fm += ["rounded:", f"  md: {q(val(role('radius')))}"]
    fm.append("---")
    body = ["<!-- Generated by Heim's design-tokens tool from brand.tokens.json and visual-identity.md. Do not edit (agents/heim/tools/design-tokens/tool.md). -->", ""]
    if prose:
        body.append(re.sub(r"\A---\n.*?\n---\n", "", prose, flags=re.S).strip())
    else:
        body.append(f"# {spec['name'] or 'Brand'}\n\nThe visual identity belongs in visual-identity.md beside brand.tokens.json.")
    return "\n".join(fm) + "\n\n" + "\n".join(body) + "\n"


def build(target):
    """Writes tokens.css and DESIGN.md beside brand.tokens.json (a folder or the file)."""
    src = Path(target)
    src = src / TOKENS if src.is_dir() else src
    spec = read_tokens(src)
    # the visual identity; design-tokens.md is its name before decision 51
    prose = next((src.with_name(n) for n in ("visual-identity.md", "design-tokens.md") if src.with_name(n).exists()), src.with_name("visual-identity.md"))
    for name, text in (("tokens.css", tokens_css(spec)), ("DESIGN.md", design_md(spec, prose.read_text(encoding="utf-8") if prose.exists() else None))):
        src.with_name(name).write_text(text, encoding="utf-8", newline="\n")
        print(src.with_name(name))


def find_tokens(folder):
    folder = Path(folder).resolve()
    for level in [folder, *folder.parents]:
        for c in CANDIDATES:
            if (level / c).exists():
                return level / c
        if (level / ".git").exists():
            return None
    return None


def test():
    """The checks: the document's language is written when the tokens hold it, and only then."""
    import tempfile
    base = {"$extensions": {EXT: {"name": "T"}}, "ink": {"$type": "color", "$value": {"colorSpace": "srgb", "components": [0, 0, 0], "hex": "#000000"}}}
    with tempfile.TemporaryDirectory() as d:
        for lang in ("sv", None):
            doc = json.loads(json.dumps(base))
            if lang:
                doc["$extensions"][EXT]["lang"] = lang
            f = Path(d) / TOKENS
            f.write_text(json.dumps(doc), encoding="utf-8")
            spec = read_tokens(f)
            md, css = design_md(spec), tokens_css(spec)
            assert (("lang: sv\n" in md) and ("lang: sv" in css)) == bool(lang), (lang, md, css)
            assert lang or ("lang:" not in md and "lang:" not in css), (md, css)
            assert md == design_md(read_tokens(f)) and css == tokens_css(read_tokens(f))
    print("design-tokens: ok")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["test"]:
        test()
    elif len(args) >= 2 and args[0] == "build":
        build(args[1])
    else:
        print("python tokens.py build <brand folder>/design-system   # tokens.css and DESIGN.md from brand.tokens.json")
