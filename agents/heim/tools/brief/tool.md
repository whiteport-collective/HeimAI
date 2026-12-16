---
tool: brief
used_by: [saga]
skills: [brief]
tools: [heim/heim-floor, presentation]
needs: Python 3.10+
version: 0.1.0
---

# brief

Starts a brief from the suite templates and checks what is still open in one. `new` reads the language and the brand folder from the floor plan, puts the headings into that language from a table, and builds the deck from the script ([presentation](../presentation/tool.md)); `decide` points at what the person is to take a position on. `new` copies the chosen suite documents (decision 26: why 00-09, what 10-19, how 20-29) into a brief folder with the project, date, person, language and brand path filled in, and never overwrites a file. `check` lists, per document, what nobody has answered yet; it works on any brief, also one not made from the templates. The Heim and its brand folder are found through the floor plan ([heim-floor](../heim-floor/tool.md)); the templates in `templates/brief/` beside `tools/`. This is story 5.1 in the [PRD](../../../../../prd/prd.md).

## Commands

```bash
python agents/heim/tools/brief/brief.py new 01-brief --docs 01,10,11,20,21,22 --project "Sjöbod" --contact "Åsa Berg" --lang sv
python agents/heim/tools/brief/brief.py new 01-brief --brand
python agents/heim/tools/brief/brief.py new 00-pitch --quick --project "Harbour Steps" --contact "Alva Nord"
python agents/heim/tools/brief/brief.py new 01-brief --extra "Audiences and voices" --level what
python agents/heim/tools/brief/brief.py input 01-brief --title "First call" --date 2026-12-01 --file call.txt --participants "Åsa (owner), Nora (Example AB)"
python agents/heim/tools/brief/brief.py decide 01-brief --doc 01-brief.md --quote "The passage as the person reads it" --note "Is this the price you want?"
python agents/heim/tools/brief/brief.py deck 01-brief
python agents/heim/tools/brief/brief.py check 01-brief
```

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/brief/brief.py`.

**`new <brief-folder>`** writes the documents in `--docs` (default `01`), and always, when they are missing:

- `overview-script.md`: the deck's script, one `## Slide N` section per slide with its **Text** and what **Moves** (and the **Document** a slide opens), shown as a tab under the deck. It is written first: the title slide, then **a slide per topic of `01-brief.md`** (each `##` heading, in the brief's language, opening `01-brief.md`), then a slide per other document in the folder; when a document is written later, its slides are added. The person says "change slide 4" and the script is what is edited.
- `overview.html`: the deck the glass shows on top of the folder, **built from the script by `presentation.py build`** (never written by hand): a title slide, then a slide per section, with `data-doc="<file>"` where the section names a document, so the deck and the tabs move together (open-glass 3.25 AC7). The tool runs the build in the same run, and again whenever a section is added; after editing the script by hand, run `presentation.py build <folder>`. A brief with a deck but no script is left as it is, with a note to write the script first.
- `view.yaml`: `presentation: overview.html` (3.25 AC9), written with a new overview.
- `inputs/sources.md`: the table of what the brief builds on, our own copy here and where each original lives.

**Front matter** (Mårten, 2026-12-09, gaps 5 to 8 of HEI-219): every document `new` writes starts with `lang:` (the language above, as the session lines ask), and so do `overview-script.md`, `inputs/sources.md`, the brand pages and a filed call; `deck` adds `lang:` to a script that has none. The suite documents also get, when `--contact "<name>"` is given, `contact:` the client's person. The contact is the client's person, never the Heim's user (the person at the keyboard is in the session, not in the brief); with no `--contact` there is no `contact:` and the byline of an `--extra` document keeps `[needed: the client's person]`.

There is no `highlights.yaml`: each tab shows its whole document, and the presentation is the summary. It fills:

- `{{project}}`: `--project`, else `feature:` in the project's `feature.yaml`, else the Heim's name.
- `{{date}}`: today. `{{person}}` (the byline of an `--extra` document): `--contact`, else `[needed: the client's person]`. `{{lang}}`: `--lang`, else `language:` in the floor plan, else `en`.
- `{{brand}}`: the brand folder relative to the brief folder: `--brand-folder`, else the one the **floor plan** names: its own `brand:` key or `03-brand/`/`brand/` under heimdocs when that exists, else its parent's when it is a sub-Heim (`parent:`), else the `brand:` key's path or `03-brand/` under heimdocs, planned and marked `(does not exist yet)`. Never a guess from the brief's own folder: a root brief and a brief three folders down get the right `../` count (the wrong `../03-brand/` found on heimai.org's brief, 2026-12-09).
- **The language** is that `{{lang}}`. When `templates/brief/lang/<lang>.txt` exists, every heading of the documents, the brand pages, the sources page and the script's labels are written in it (`English => Translated`, one per line; `sv` is there). A language with no table keeps the English headings and the output says so; add the table, never translate a brief by hand. The table also holds the tool's fixed lines and labels: the script's title and intro lines, the sources page's text and table header, the word for a call in a sources row, "nothing" for a slide's Moves, and the byline of an `--extra` document. The script is translated before it is filled, so a key may hold a placeholder. The deck's kicker is "Brief" in both English and Swedish, as the table says. The guidance in `[needed: …]` stays English: it is for the agent.

**A sub-Heim's brand** is decided: a brief in a sub-Heim *reads* its own brand folder when it has one and otherwise its parent's (the root's), so the design system and tone of voice the root keeps apply until the sub-Heim has its own; `--brand` in a sub-Heim *makes its own* `03-brand/` under its heimdocs (`floor.own_brand_target`), never writing into the parent's, and from then on the brief points at it.

`--brand` also writes the brand's `tone-of-voice.md` and `design-system/visual-identity.md` with `{{organization}}` as the Heim's `name:`; with no brand folder it makes `03-brand/` under heimdocs (a sub-Heim's own, as above). `--extra "Title" --level why|what|how` adds `NN-title.md` with the next free number at that level, above the suite's own numbers (02, 12, 22 in an empty folder).

It prints the brief folder, the Heim, the brand path, the language, and one line per file: `wrote`, `added` (a section in an existing script), `deck` (what the build did) or `skipped (exists, left as it is)`.

**`new <pitch-folder> --quick`** (HEI-22, story 5.18 AC8) makes a quick pitch: `01-pitch.md` (five short sections: what we see, what we propose, what it gives, the path forward, the terms) and `10-term-sheet.md`, both from `templates/pitch/`, with `lang:`, the project, the date and `--contact` (the person the pitch is for) filled and the headings in the language's table. Nothing else is written: no brief, deck, `view.yaml` or `inputs/`, and `--docs`, `--extra`, `--brand` and `--brand-folder` are refused. The folder is `00-pitch/` in the Heim, or `<project>/00-pitch/` for a pitch under a project. `check` on it reads the pitch's own shape (`shape.pitch_shape`), never the brief's: it asks for `01-pitch.md`, numbers 00-29 and nothing unknown, and the foundation is not missing. Never overwrites. Later, `presentation.py build` can make the deck from `01-pitch.md` as the script.

**`input <brief-folder> --title "<the call>" [--file FILE | stdin] [--date D] [--participants "A (role), B"] [--held-by NAME] [--recording ID] [--original WHERE] [--lang L] [--project NAME]`** files a pasted call as the brief's own copy ([sources](../../templates/brief/inputs/sources.md): conversations disappear). It makes `inputs/<date>-<title-slug>.md` from the [meeting-report template](../../templates/meeting-report.md): its front matter (`lang:`, title, date, project, participants, recording; `--participants` is split on the commas outside parentheses, so "A (role, org), B" is two people, and with no `--participants` the line is left out, never guessed; `--held-by` writes `held_by:` the same way, only when given, since the text does not say who held the call; the Actions table's header and the recording's `[needed: …]` placeholder come in the brief's language from the heading table, test 1 gap B) and its Summary, Decisions, Actions and Open questions sections, each left as a `[needed: …]` marker for the agent to fill from the transcript, then `## Transcript` with the pasted text as it came; headings in the language's table. It adds the row `| <title> (call, <date>) | [<file>](<file>) | <original> |` (the word "call" in the language) to `inputs/sources.md` (replacing the template's first-source placeholder; the file is made if missing), and never overwrites: the same call again is `skipped` and the table is not touched. Exit 2 on an empty text. The call's text is the person's own, kept untouched; the markers are the agent's writing (`inputs/` is not read by `check`).

**`decide <brief-folder> --doc <file> --quote "<passage>" [--note "<a line>"]`** points at a passage the person is to take a position on, beside the document and never in it, with the code of [decide.py](../decide/tool.md), which takes any document ([proposals-are-marked](../../guardrails/proposals-are-marked.md)): it adds an entry to `.heimai/decide.yaml` at the repo's root (the nearest folder with `.git`, so a sub-Heim's entry holds the path from there), with the document's path from that root. The quote is checked: as the person reads it (no `**`, `#` or link addresses) it must be found once in the document, or the command stops with exit 2; the same passage twice is `skipped`. A line outside the brief's sections, the title slide's in `overview-script.md`, is covered the same way with `--doc overview-script.md` (test 1 gap E). The templates hold no `*(draft)*` marks and `check` counts one as open, with the command to use instead.

**`deck <brief-folder> [--lang L]`** (HEI-268, test 1 gap 4) makes the script's slides for `01-brief.md` match its topics, one per `##` heading in the brief's order, keeping the Text and Moves of a slide whose title is already there, replacing a single catch-all "Brief" slide, renumbering, and rebuilding `overview.html` from the script. Each slide's open Text is filled from its section's bold opening line (the `**…**` line right under the `##` heading), and its open Moves set to "nothing"; a section with no bold line gets its `###` headings (the personas) or, under Open Questions, how many there are; a Text someone wrote is kept, and the output names the slides still open. `new` fills the same way when `01-brief.md` already has its bold lines. In the deck each such slide shows the topic's name as its kicker and the point as its heading (`presentation.py build` alone shows the topic as the heading and the point as a list, so rebuild a brief's deck with `brief.py deck`). Run it when the brief's sections change or after writing `01-brief.md` by hand; `new` already does it for a new brief. Exit 2 with no script or no topics.

**The template's form** (HEI-268, gaps 1 to 3): `01-brief.md` is titled with the project's name (`{{project}}`), asks for personas (an alliterative name and a gender each) under Target Users, and ends with `## Open Questions`, where every open question is one line. `check` lists the lines there as open questions (not a failure), and reports each `[needed: …]` inside a sentence of `01-brief.md` as an inline marker to move.

**`check <brief-folder>`** reads every `.md` and `.yaml` in the folder (personal drafts `*.draft-<user>.md` are skipped and named) and prints per document:

- the sections whose body is empty or only `[needed: …]`, with their line;
- every `[needed: …]` marker and leftover `{{…}}` placeholder, with its line;
- **the slides' texts** (test 1 gap E): a slide of `01-brief.md` whose **Text** says something else than the section's bold opening line makes the script open, with the slide, its text and the opening line, so a deck cannot say what the brief no longer says; `deck` keeps a Text someone wrote and prints the same difference (`kept, but not the brief's opening line`), so the Text is edited in the script and `deck` run again;
- the `*(draft)*` marks, which make the brief open: the guardrail forbids a mark in the text, so point at the passage with `brief.py decide` and take the mark out;
- **the shape** first (story 5.18, `shape.py`): the folder keeps the brief template: `01-brief.md`, `view.yaml` naming a presentation that exists, `inputs/` (not `input/`), documents numbered 00-29 by level (decision 26), and nothing the template does not know unless the folder's `README.md` or `view.yaml` names it. A folder named `A-Product-Brief` or `B-Trigger-Map` is the old lettered shape, with the place to move to (`01-brief/`, `02-impact-map/`). Each finding says what the template expects; any finding makes the brief open;
- **the lines no input supports** (HEI-33, test 1 gap G): when `inputs/` holds a filed call or material besides `sources.md`, each statement of `01-brief.md` (outside the front matter, headings, Open Questions and `[needed]` lines) with fewer than half of its longer words and numbers found in `inputs/` is listed under `Inputs:` with its line, and makes the brief open. It is a word match on five-letter stems, so it finds a line beyond the call (an invented branch, number or name), not a wrong reading of one; the fix is to file the call it comes from with `brief.py input` or take the line out. A brief with nothing filed is not compared;
- the lines under Open Questions (in any language with a table, "Öppna frågor" in Swedish), as `open questions: N` and each line: they are left open for the person on purpose, so they do not make the brief open; a `[needed: …]` there still does;
- whether `01-brief.md` has more topics than the script has slides for it (run `brief.py deck`), and whether `overview-script.md` and `overview.html` have the same number of slides; a difference makes the brief open (the script says what the deck should be, so change the script and rebuild the deck).

Then where the design-system (`11-`) and marketing (`20-marketing.md`) documents point for the brand, and whether that folder exists, and a summary line ending `Open.` or `Nothing open.`

## Exit codes

- `new`, `decide`: 0 done (also when everything was skipped), 2 on an error (unknown document number, no templates, `--brand` outside a Heim, a quote not found once).
- `check`: 0 nothing open (open questions may stand), 1 something open (an off-template shape, an empty section, a marker, a placeholder, a draft mark, a script that differs from the deck or a missing brand folder, a line no input supports), 2 on an error.

## The shape of the other templates

`shape.py` also knows the impact map and a project: a folder with `impact-map.yaml`, or with `feature.yaml` and `00-intake.md`, must hold every file and folder its template folder (`templates/impact-map/`, `templates/project/`) holds, read from the template itself so it cannot drift. rule-check ([rule-check](../rule-check/tool.md)) checks every template folder a change adds (a finding) or touches (a warning), and the round prints the folders of every Heim on the computer ([paperclip](../paperclip/tool.md), `round`). A **sub-Heim** (a folder whose `.heimai/heimai.yaml` has `parent:`, made by `heim-scaffold sub-heim`, HEI-233) is checked too: its floor plan has `name:` and a `parent:` that reaches a Heim, that parent names the folder under `sections:` (or `brands:`), and the folder has none of a Heim's machinery (`AGENTS.md`, `CLAUDE.md`, `.heimai/users/`, `.heimai/06-sessions/`, `.heimai/tasks/inbox.md`) unless its floor plan has a `users:` key. The demo template is one file, not a folder; it is not checked here.
