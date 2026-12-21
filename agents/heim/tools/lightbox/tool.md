---
tool: lightbox
source: heim
owner: idun
used_by: [viska, freya, saga]
skills: [image-generation]
tools: [image-to-glass]
needs: Python 3.9+ and Pillow (through image-to-glass), git, the GitHub CLI or GITHUB_TOKEN for R2
version: 0.1.3
---

# Lightbox

Run it with the plain `python`, not `python -I`: isolated mode cannot see Pillow installed in the user site, and `lightbox.py add` fails on the import (found 2026-12-19). The tool sends its own User-Agent, since the storage Worker answers 403 to Python-urllib's.

`lightbox.py` next to this file puts pictures into the glass's lightbox: a Media Archive gallery, or an action's `## Media`, as candidates in their piece's folder, the way [where-things-lie](../../../../../ravens/where-things-lie.md) (*A piece as a folder*) writes them. Built 2026-12-18 from Coastwind's higgsfield-generator (Mårten, translated: "Every gallery item needs to be able to become a folder where candidates and versions can be put, where I can choose one or more to use"), so any agent and any image source puts its variants in the same place the same way.

```
python lightbox.py add <document.md> <file> [<file> ...] --piece <heading> [--text "..."] [--kind AI-bild]
                       [--title "..."] [--originals <the Heim's drive folder>] [--mark "<note>"] [--refresh] [--dry]
```

- Each file goes through [image-to-glass](../image-to-glass/tool.md): the original to the Heim's drive at the document's mirrored path, the glass version (2000 px, for the viewer) and the thumbnail (480 px, for the cards) to R2.
- Its block goes under `#### <ID>` at the end of `### <piece>`, the ID being the file's name without its extension. A new piece is added at the end with `--kind` and `--text`; a new document is made as a gallery with `--title`.
- A candidate already there with the same picture is left as it is; `--refresh` gives it the new block (a card made with only a thumbnail gets its glass version). **An ID already there with another picture fails that file** (exit 1) and uploads nothing: name a new round's files so they cannot meet an earlier round's (`branden-1219-01`), since the image tool numbers only from its own folder.
- **`--mark "<note>"`** puts an entry per candidate added in the repo's `.heimai/decide.yaml`, so the glass draws it in yellow and its folder's card counts it (Mårten, 2026-12-18, translated: "marks in yellow the ones that are new, the same way we mark new text"). The agent takes the entries out once the person has seen them, as with any mark.
- The `Valt:` and `Bortvalda:` lines are the person's, written by the glass; the tool never writes them. Read `Bortvalda:` before making more: it says what not to make again.

The drive is `--originals`, else `HEIM_ORIGINALS`: the Heim's drive folder on this computer, which `storage.originals:` names and the person's own Heim maps per computer. Commit the document and `decide.yaml` afterwards, so the glass shows them.

## Not yet

- A film as a candidate: image-to-glass takes pictures only; a film's still would need the media-archive tool's frame.
- Moving a candidate between pieces.
