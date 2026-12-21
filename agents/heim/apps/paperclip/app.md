---
app: paperclip
name: paperclip
api: 1
entry: index.html
server: tools/paperclip/paperclip.py talk   # its server half, in the round every five minutes
used_by: [idun, open-glass]
version: 0.1.2
---

# Paperclip's conversations (`paperclip`)

What the agents in Paperclip are talking about, in the glass, with no login to Paperclip (Mårten, 2026-12-18, translated: "an app in the HeimAI-Dev Heim that shows what Paperclip is talking about, I don't want to log into Paperclip separately"). It runs the folder `paperclip/issues` (`.heimai/paperclip/issues/` in the repo), which its server half writes: `paperclip.py talk` in the round puts every issue of the last 30 days and every open one there as a document, and `index.json` with one line each ([the paperclip tool](../../tools/paperclip/tool.md), What the chain says, in the glass).

**The page:** the issues on the left, what waits for the person first, then what runs, what is planned and what is done, each with its number, title, agent and when it last moved; the chosen issue's conversation on the right (under the list on a narrow screen), with its stories linked to their PRD and every issue number in it opening that issue. `?` none: the newest that waits for the person is chosen first.

On the apps' runtime and its shared parts ([_runtime](../_runtime/README.md)), no build step: `index.html`, `paperclip.js`, `lang.js`. Read only: an answer to an agent still goes through Paperclip or `paperclip.py answer`.

To run it on the folder, heimai.yaml's `glass:` names it: `paperclip/issues: { apps: [paperclip] }`.
