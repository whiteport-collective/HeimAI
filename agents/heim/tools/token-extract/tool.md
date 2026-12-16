---
tool: token-extract
used_by: [freya, mimir]
skills: [ux-design]
needs: Python 3.10+
version: 0.1.0
---

# token-extract

Lists the design values a built page actually uses (colours, font families, sizes, weights, line heights, letter spacing, spacing, radii and shadows, each with how often) and compares them with the brand's tokens. The agent keeps the judgment: naming a new token, seeing a component in a repeated pattern, deciding whether a stray value is a mistake or a decision. It replaces the earlier token-extractor subagent. When it runs is in [ux-design](../../skills/ux-design/SKILL.md#tokens): once to take the tokens, then `diff` on each built page. The Heim and its tokens file are found through the floor plan ([heim-floor](../heim-floor/tool.md)). This is story 5.2 in the [PRD](../../../../../prd/prd.md).

## Commands

```bash
python agents/heim/tools/token-extract/tokens.py extract projects/walkies/07-design/pages/start-page/prototype
python agents/heim/tools/token-extract/tokens.py extract https://staging.example.org/
python agents/heim/tools/token-extract/tokens.py diff dist/ --project walkies
python agents/heim/tools/token-extract/tokens.py diff page.html --tokens 03-brand/design-system/tokens.css --json
```

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/token-extract/tokens.py`. `--heim <folder>` names the Heim when the command runs outside it.

**Sources.** A CSS file (also `.scss`, `.less`), an HTML file (also `.vue`, `.svelte`) with its `<style>` blocks, `style=""` attributes and the local stylesheets it links, a folder of them (skipping `node_modules`, `.git` and caches), or an `http(s)` URL: the page is fetched with the stylesheets it links, from any host, at most 20. Several sources can be given. It reads the CSS as declared, not the styles a browser computes, so values set by scripts are not seen. A remote stylesheet linked from a local file is named in a note, not fetched.

**What counts.** Colours are normalised to hex (`rgb()`, `hsl()` and short hex included; an alpha below 1 keeps its two extra digits); named colours are not counted. A value inside `var(…)`, its fallback included, is a token use, not a hard-coded value. Custom properties the sources define are listed apart. Lengths of 0 and values inside `calc()` are skipped.

**`extract <source>…`** prints the sources read, any notes, and per group the values with their counts, the most used first (`--top N`, default 15), then the custom properties defined and the `var()` names used. `--json` gives all of it as data.

**`diff <source>…`** compares the values with a tokens file:

- the file is `--tokens`, else `look:` in the project's `feature.yaml` (`--project`), else `look:` in the floor plan (relative to heimdocs in `heim.yaml`, to the root in `heimai.yaml`), else `design-system/tokens.css`, `visual-identity/tokens.css` or `design-tokens.md` in the brand folder;
- it reads CSS custom properties (following `var()` chains) or a markdown table with `Token` and `Value` columns;
- colours match by hex, font families by their first family, lengths by size (`1rem` is `16px`), and a length token only matches the use its name says (`--space-*`, `--radius`, `--text-*`, `--weight`; a name that says nothing matches any).

It prints the tokens file and why it was chosen, then: the values that are hard-coded although a token has them (use the token), the values no token has (a proposal for a new token, or a change to the page), the `var()` names defined nowhere, the tokens used and the tokens these sources never use, and a summary line ending `Clean.` or `Findings.`

## Exit codes

- `extract`: 0 read, 1 refused (a source that is not a file, a folder or a URL), 2 a file or URL that cannot be read.
- `diff`: 0 clean, 1 findings or refused (no tokens file, or one without tokens), 2 no Heim when one is needed, or a file or URL that cannot be read.
