---
lang: en
---
# The apps' runtime

Shared by every app (open-glass stories 8.3 and 8.4, decision 62): `heim-app.js`, the app's side of the message interface. Not an app itself: a folder whose name starts with `_` is never one. An app imports it with a relative path from its own folder, and the glass links it in at the commit it draws, so an agent edits it, pushes, and every app has the change at its next reload.

**What an app may ask the glass** is listed with each message in open-glass's `shared/app-protocol.ts`; `heim` in `heim-app.js` has one call for each. Besides reading and saving its folder: `heim.people()`, the Heim's known people wherever their documents lie; `heim.commit(changes, { line, message })`, several files of the folder written, moved or taken out in one commit with one line in the queue (a content made, a campaign saved with its contents renamed, a content moved between campaigns); `heim.deliver(path, to, line)` and `heim.queued(to)`, a turn sent to a person's own Heim and that Heim's queue read (issue #128, SoMe Studio as an app).

`heim-deck.js` draws a deck whole: a page alone or a deck folder with its images and assets, every file the page names inside its folder written into it (open-glass story 8.2 AC7); the brief and presentation apps use it. Into the page it also writes a small bridge, so the deck tells the app its shown slide and each slide's `data-doc` and turns to the slide the app asks for (`onDeck` and `go`, story 3.19 AC6), with `tabOf`, `shownTab` and `slideFor` matching slides to tabs by the old glass's rule; and with `menu` it draws the old glass's ⋯ at the deck's top right (`DeckMenu`: Full screen, Open in a new tab through `heim.tab`, Prompt about this slide through `heim.prompt`, story 3.25 AC6 and AC10).

`yaml.js` is the glass's own YAML parser (yaml 2.6.1) as one module, so an app reads a folder's yaml as the glass does (the impact map app, story 8.4 AC3); `heim-doc.js`'s `renderInline` draws one line of markdown, as a value in a yaml.
