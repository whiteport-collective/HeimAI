// The folder app (open-glass story 8.4 AC1, decision 62): the folder's presentation on top, then a card per subfolder
// and per document, as the glass's folder page drew them. Everything is read through the glass, from this folder only.
import { fitHeight, heim, html, mount, translate, useEffect, useState } from "../_runtime/heim-app.js"
import { byName, docSummary, docTitle, frontmatter, inOrder, prettyName } from "../_runtime/heim-doc.js"
import { Button, Card } from "../_runtime/heim-parts.js"
import words from "./lang.js"

// A folder's presentation, the first of these names found in it (the folder-presentation skill writes presentation.html,
// the brief tool overview.html); its script is `<deck>-script.md` beside it.
const DECKS = ["presentation.html", "overview.html"]
const hidden = (name) => name.startsWith(".") || name.startsWith("_") || name === "heimai.yaml"
const openTasks = (text) => (text.match(/^\s*[-*] \[ \]/gm) || []).length

/** What the folder holds, from its tree: the deck, the documents at its first level, its subfolders and their counts. */
export function folderOf(entries) {
  const top = entries.filter((e) => !e.path.includes("/") && !hidden(e.path) && !e.hidden)
  const deck = DECKS.find((d) => top.some((e) => e.path === d))
  const script = deck && `${deck.replace(/\.html$/, "")}-script.md`
  const docs = inOrder(top.filter((e) => /\.md$/i.test(e.path) && e.path !== script).map((e) => e.path), entries)
  const counts = new Map()
  for (const e of entries) {
    const [first, ...rest] = e.path.split("/")
    if (!rest.length || hidden(first)) continue
    counts.set(first, (counts.get(first) || 0) + (/\.(md|ya?ml)$/i.test(e.path) ? 1 : 0))
  }
  const folders = [...counts.keys()].sort(byName).map((name) => ({ name, count: counts.get(name) }))
  return { deck, docs, folders }
}

function Deck({ path }) {
  const [page, setPage] = useState(null)
  useEffect(() => {
    heim.read(path).then(setPage, () => setPage(""))
  }, [path])
  if (!page) return null
  // Drawn in a frame of its own inside the app's, which keeps the app's opaque origin and policy: the deck reaches no more
  // than the app does.
  return html`<iframe class="deck" title=${prettyName(path)} sandbox="allow-scripts" srcdoc=${page}></iframe>`
}

function Folder({ hello, changed }) {
  const t = translate(words, hello.language)
  const [shape, setShape] = useState(null)
  const [docs, setDocs] = useState({})
  useEffect(() => {
    let alive = true
    heim.tree().then(async (entries) => {
      const s = folderOf(entries)
      if (!alive) return
      setShape(s)
      // Every document at the first level read once, for its title, short text, status and open tasks.
      const read = await Promise.all(s.docs.map((p) => heim.read(p).then((text) => [p, text], () => [p, ""])))
      if (!alive) return
      setDocs(Object.fromEntries(read.map(([p, text]) => [p, { title: docTitle(p, text, hello.language), summary: docSummary(text, hello.language), status: frontmatter(text).data.status, tasks: openTasks(text) }])))
    })
    return () => {
      alive = false
    }
  }, [changed, hello.language])
  useEffect(() => fitHeight(), [])
  if (!shape) return null
  // The line with the counts is the glass's, under the folder's heading above the app (story 8.8 AC5).
  return html`<main class="stack page">
    ${shape.deck && html`<${Deck} path=${shape.deck} />`}
    ${shape.docs.length || shape.folders.length
      ? html`<div class="cards">
          ${shape.folders.map(
            (f) => html`<${Card} key=${f.name} icon="folder" title=${prettyName(f.name)} text=${t("docCount", { n: f.count })} actions=${html`<${Button} onClick=${() => heim.open(`${f.name}/`)}>${t("open")}<//>`} />`,
          )}
          ${shape.docs.map((p) => {
            const d = docs[p] || { title: prettyName(p), summary: "", tasks: 0 }
            return html`<${Card} key=${p} icon="file" title=${d.title} text=${d.summary || prettyName(p)} status=${d.status} foot=${d.tasks ? t("openTasks", { n: d.tasks }) : p} actions=${html`<${Button} onClick=${() => heim.open(p)}>${t("open")}<//>`} />`
          })}
        </div>`
      : html`<p class="muted">${t("empty")}</p>`}
  </main>`
}

if (globalThis.heimPort) mount(Folder)
