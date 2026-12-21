---
app: folder
name: folder
api: 1
entry: index.html
used_by: [open-glass]
version: 0.1.3
---

# The folder app (`folder`)

The glass's default app (open-glass [story 8.4](../../../../../../open-glass/prd/prd.md#story-84-the-first-apps-the-folder-the-brief-the-impact-map) AC1, decision 62): every folder no other app owns is drawn by it. On top, the folder's presentation when it has one (`presentation.html`, else `overview.html`), drawn in the app's own frame; under it a line with what the folder holds, then a card per subfolder and per document: the document's title (its first heading), its short text (its first paragraph), its `status:` from the front matter as a badge, and its open tasks; Open goes to it in the glass. The presentation and its script (`<deck>-script.md`) are not carded, as before (HEI-31).

Plain HTML and ES modules on the [runtime](../_runtime/README.md), no build step: `index.html`, `folder.js`, `lang.js` (its words, English and Swedish). A Heim changes it by copying the folder into its own source's `apps/folder/` and editing it there.

**Not yet:** the order from heimai.yaml's `glass:` (the cards are in the files' order, numbered names by number), the tasks list under the cards, and the project's planning and agents board that today's folder page draws for a project; those come with story 8.5 (the start page and the threads as apps).
