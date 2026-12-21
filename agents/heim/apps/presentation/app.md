---
app: presentation
name: presentation
api: 1
entry: index.html
shown: file
used_by: [saga, viska, open-glass]
version: 0.3.3
---

# The presentation app (`presentation`)

A deck as one thing (open-glass [story 8.2](../../../../../../open-glass/prd/prd.md#story-82-apps-run-folders) AC7): it runs a deck folder, its page (`index.html`, else its first HTML page) with its images, style sheets, fonts and scripts beside it, and the menu shows the folder as one presentation, with no arrow and nothing under it (`shown: file`). The page is drawn whole in the app's frame, every file it names inside its folder written into it (`_runtime/heim-deck.js`), so nothing is reached from outside. Under the deck two tabs (story 8.2 AC10): **Manus**, the script `script.md` drawn under the deck as the glass's own document and written freely like any other, a heading per slide and a line per piece of text; written from the slides the first time, its lines carried back into the slides whenever it changes, the rest of the page byte for byte as it was; **Assets**, every other file of the folder (its images, a PDF export) as a card, an image shown in it, until the kit has Viska's lightbox (story 8.11 AC8). The deck's script (`script.md`), its `heimapp.yaml` and what the Heim hides (a deck's old script, which glass-move moves in with it) are not assets.

The folder carries its app (story 8.2 AC9): `heimapp.yaml` in it says `app: presentation` and where the app is fetched from (`source:`), so the deck moves to another Heim with what it needs; heimai.yaml's `apps:` is only its cache.

To run it on a folder, put `heimapp.yaml` in it (`app: presentation` and `source:`), and the same app in the folder's `apps:` in heimai.yaml as its cache, with its label and place: `documentation/brief/research/seo/presentation: { apps: [presentation], label: Översikt, order: -1, icon: presentation }`. On the apps' runtime, no build step: `index.html`, `presentation.js`, `lang.js`.

Today's decks, a single `overview.html` or `presentation.html` with its script beside it, are made deck folders by glass-move (story 8.2 AC7), and an app a folder fetched is copied into the Heim by [heimapp](../../tools/heimapp/tool.md).
