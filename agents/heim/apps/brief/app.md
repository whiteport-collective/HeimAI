---
app: brief
name: brief
api: 1
entry: index.html
used_by: [saga, open-glass]
version: 0.4.1
---

# The brief app (`brief`)

A brief's folder as the glass drew it (open-glass [story 8.4](../../../../../../open-glass/prd/prd.md#story-84-the-first-apps-the-folder-the-brief-the-impact-map) AC2): its presentation first (`overview.html`, which the brief tool writes, else `presentation.html`, or a deck folder `overview/` or `presentation/` with its images beside its page, story 8.2 AC7), drawn whole in the app's own frame (`_runtime/heim-deck.js`), then every document of the folder as a tab, numbered names by their number; the deck's script (`<deck>-script.md`) is not a tab. The chosen tab's document is the glass's own, drawn under the frame and written in place as before (AC2b, `heim.doc`); a glass that cannot shows it read only in the frame, where a link opens its place in the glass.

**The deck and the tabs follow each other** (story 3.19 AC6), as in the old brief: flipping the deck chooses the tab of the document its slide names (`data-doc` on the slide, by the old glass's rule), and choosing a tab turns the deck to that document's first slide, unless it already shows one of them. **The deck's ⋯** at its top right, as the old brief drew it (story 3.25 AC6 and AC10): Full screen, Open in a new tab, and, where the person may write, Prompt about this slide, one 💭 line in the queue naming the deck, the slide and its script's section. Both from the runtime (`_runtime/heim-deck.js`).

To run it on a folder, the folder carries it in `heimapp.yaml` (story 8.2 AC9), with heimai.yaml's `glass:` as its cache, written together (glass-move writes both):

```yaml
# documentation/brief/heimapp.yaml
app: brief
source: github:whiteport-collective/HeimAI/agents/heim/apps/brief@brief-v0.4.0
```

and in heimai.yaml `documentation/brief: { apps: [brief] }`. Where they differ, the folder's file wins. On the apps' runtime and its shared parts, no build step: `index.html`, `brief.js`, `lang.js`.
