---
tool: design-tokens
used_by: [freya, mimir]
skills: [ux-design, onboarding]
needs: Python 3.10+
version: 0.1.1
---

# design-tokens

A brand's design tokens: one file in the W3C format that people, agents, Figma and the glass all read, and the files built from it. [token-extract](../token-extract/tool.md) compares a built page with them.

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/design-tokens/tokens.py`.

## A brand's tokens: one file, in the W3C format

A brand's design tokens are stored in **`<brand>/design-system/brand.tokens.json`** (the brand folder is `brand:` in the floor plan, else the folder named `brand` or `NN-brand`), in the W3C Design Tokens Community Group format, version 2025.10 ([format](https://www.designtokens.org/tr/2025.10/format/)), the first stable version, which Figma, Penpot, Sketch, Tokens Studio, Style Dictionary and Terrazzo read and write. It is the only place a token's value is written, and it changes only at the brand's level, never in a project (Mårten, 2026-11-25, decision 43: the W3C format in `brand.tokens.json`, with `tokens.css` and `DESIGN.md` built from it; it must work for every visual identity program and design system).

`<brand>/design-system/` is the brand's whole design system, in three parts (decision 51): the **visual identity**, the **visual assets**, and the **design tokens with the component library**. The tone of voice lies beside it in the brand folder, not in it.

| File | Part | What | Written by |
|---|---|---|---|
| `visual-identity.md` | Visual identity | How everything looks and moves, with sections in DESIGN.md's order (Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Motion, Components, Do's and Don'ts). It names tokens by path (`ink`, `heim.radius`) and never repeats a value. Named `design-tokens.md` before decision 51, which the tool still reads | People and agents |
| `DESIGN.md` | Visual identity | Google's [DESIGN.md](https://github.com/google-labs-code/design.md) (alpha) for Stitch and coding agents: the tokens as YAML, the prose from `visual-identity.md`. Its typography holds the Heim roles (display, body, mono) and each of the brand's own typefaces no role names, under its own name (`font.headline` as `headline`, with `size.headline` and `weight.headline` when they exist), so a brand with no `heim` group keeps its type (2026-12-03) | **Built**, never edited |
| `assets/` | Visual assets | The logo, the fonts (`assets/fonts/fonts.css`), the images and objects the brand reuses, and the moodboard (`assets/moodboard/`) | People and agents |
| `brand.tokens.json` | Tokens | The values, in three tiers: the brand's own (raw values), semantic aliases, component tokens | People and agents; Figma and Tokens Studio can export it |
| `tokens.css` | Tokens | Every token as a CSS variable, an alias as `var()`, with the typefaces' `@import` | **Built**, never edited |
| `components/` | Component library | The coded building blocks built from the tokens and the assets, used on the web and in films; `film.css` (motion-graphics) is one | People and agents |

```bash
python agents/heim/tools/design-tokens/tokens.py build <brand>/design-system     # tokens.css and DESIGN.md, after every change
```

Other platforms (Tailwind, iOS, Android, Flutter) are built from the same file with [Style Dictionary](https://styledictionary.com/info/dtcg/) or [Terrazzo](https://terrazzo.app/) when a project needs them.

### What the file holds

- **The brand's own tokens,** under the brand's own names (`paper`, `gilt`, `serif`), at the top level or in groups. Their CSS variable is the path with dashes (`gilt` is `--gilt`, `color.ocean.1` is `--color-ocean-1`).
- **The Heim roles,** in the group `heim`, each an alias of the brand's own token (below). This is what the glass (open-glass 7.15), the decks and the rendered artefacts read. **Ask before writing them** (decision 38): when a design system is added, ask the person once whether Heim, the glass, should wear it too or keep the default design. Yes: write the `heim` group. No: leave it out, and the glass keeps HeimAI's look while the brand's own tokens still serve its presentation, brand book, site and films. A look still proposed in a brief gets no `heim` group and no question yet. The person can change their mind later the same way.
- **Each token** has `$value` and `$type` (or takes its group's `$type`), and `$description` for what it is for. A colour is `{"colorSpace": "srgb", "components": [r, g, b], "hex": "#RRGGBB"}`; a dimension is `{"value": 6, "unit": "px"}`; a typeface is a list of family names.
- **What the W3C format has no place for** goes in `$extensions` under `org.heimai`:
  - `source` on a typeface: `google-fonts`, or the path of the brand's own font CSS from this folder (`assets/fonts/fonts.css`; `../visual-identity/fonts/fonts.css` in a brand from before decision 51); `weights` for the weights to load. The glass (open-glass 7.15 AC11) loads a typeface whose `source` is a font stylesheet: an `https` stylesheet address (an Adobe Fonts kit, say) as it is, or the brand's own CSS file, of which it takes only the `@import` lines; each only on a host its CSP names (`use.typekit.net` today), so a new font service is a change to the glass. `google-fonts` is loaded as before.
  - Print colours on a colour: `cmyk` (`[0, 0, 0, 85]`), `pantone` (`"383 C"`), `ncs`, `ral`. Every visual identity program has them, and the screen format does not.
  - `usage` and `rules` on any token, for agents: when to use it, when not.
  - `name` at the top of the file: the brand's name.
  - `lang` at the top of the file: the language of the brand's documents (`sv`). `build` writes it as `lang:` in `DESIGN.md`'s front matter and in `tokens.css`'s header comment, so it survives every generation (those files are not edited by hand); a brand without it gets none, and lang-check stays quiet. `python tokens.py test` runs the tool's checks, with and without the key.
- **Light and dark, or several brands,** go in a resolver file beside it ([resolver](https://www.designtokens.org/tr/2025.10/resolver/)) when a brand needs them; until then one set.

### The roles

| Role | Type | Used for |
|---|---|---|
| `heim.paper`, `heim.surface` | color | Background |
| `heim.ink`, `heim.ink-2`, `heim.ink-3` | color | Text, supporting text, labels |
| `heim.line` | color | Hairlines, borders, connectors |
| `heim.accent`, `heim.accent-ink` | color | Accent graphics; accent as text and links |
| `heim.positive`, `heim.negative` | color | Forces toward and away from |
| `heim.font-display`, `heim.font-body`, `heim.font-mono` | fontFamily | Headings, body, labels and figures |
| `heim.radius` | dimension | Corner radius |
| `heim.heading-weight` | fontWeight | Weight of headings (600 by default; 300 for a light brand like Whiteport) |

A role the file leaves out keeps the neutral value. Dark blocks (such as the product on the trigger map) use ink with paper text, so contrast holds whatever the accent is.

### Example

```json
{
  "$description": "<Client>: the design tokens. The visual identity: visual-identity.md.",
  "$extensions": { "org.heimai": { "name": "<Client>" } },
  "paper": { "$type": "color", "$value": { "colorSpace": "srgb", "components": [0.996, 0.996, 0.992], "hex": "#FEFEFD" } },
  "gilt": { "$type": "color", "$value": { "colorSpace": "srgb", "components": [0.722, 0.584, 0.353], "hex": "#B8955A" },
            "$extensions": { "org.heimai": { "pantone": "7562 C" } } },
  "serif": { "$type": "fontFamily", "$value": ["Baskervville", "Georgia", "serif"],
             "$extensions": { "org.heimai": { "source": "google-fonts" } } },
  "heim": {
    "paper": { "$value": "{paper}" },
    "accent": { "$value": "{gilt}" },
    "font-display": { "$value": "{serif}" },
    "radius": { "$type": "dimension", "$value": { "value": 0, "unit": "px" } }
  }
}
```

The names `heim` and `org.heimai` replaced the older names on 2026-11-27 (Mårten's yes), while only HeimAI-Dev used them; the `$extensions` key is a reverse domain name, as the format asks.

## Moving a repo over

Write `brand.tokens.json` from the old `tokens.css` (the brand's own variables at the top level, the `--wds-*` roles of an older repo as aliases in `heim`), move the values from `design-tokens.md`'s tables into it, keep the prose, run `build`, and point what linked the old `tokens.css` to the built one.

A brand from before decision 51 moves in three steps, with every link fixed in the same commit: `design-tokens.md` becomes `design-system/visual-identity.md`, with the old `visual-identity/visual-direction.md` merged into its Overview; the folder `visual-identity/` (the logo, the fonts, the images, the moodboard) becomes `design-system/assets/`; the project's `11-visual-direction.md` becomes `design-system.md` (no number in the name, open-glass story 8.8 AC6). Then run `build`.
