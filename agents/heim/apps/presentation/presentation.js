// The presentation app (open-glass story 8.2 AC7 and AC10): a deck folder drawn as one presentation, its page with its
// images and assets written into it, and under it two tabs from the kit: Manus, the script as an ordinary document the
// glass draws and the person writes freely, its lines carried into the slides, and Assets, every other file of the folder.
import { fitHeight, heim, html, mount, translate, useEffect, useState } from "../_runtime/heim-app.js"
import { Deck, deckEntry, scriptEdits, scriptFrom, scriptHasSlides, scriptLines, slideTexts, withScript, withTexts } from "../_runtime/heim-deck.js"
import { Card, Tabs } from "../_runtime/heim-parts.js"
import words from "./lang.js"

const TYPES = { png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", gif: "image/gif", webp: "image/webp", svg: "image/svg+xml", avif: "image/avif" }
const OWN = new Set(["script.md", "heimapp.yaml"])
const kb = (n) => (n < 1024 * 1024 ? `${Math.max(1, Math.round(n / 1024))} kB` : `${(n / 1024 / 1024).toFixed(1)} MB`)

/**
 * The folder's files but its page, its script, its app file and what the Heim hides (a deck's old script, which glass-move
 * moves in with it): the deck's images, a PDF export, sound, film.
 */
export function assetsOf(entries, entry) {
  return entries.filter((e) => !e.hidden).map((e) => e.path).filter((p) => p !== entry && !OWN.has(p) && !p.split("/").some((s) => s.startsWith("."))).sort()
}

const SCRIPT = "script.md"

/**
 * Manus: the script, `script.md`, drawn under the deck as the glass's own document and written freely (story 8.2 AC10).
 * Written from the slides the first time; whenever it changes, its lines go back into the slides, the rest of the page
 * byte for byte as it was. The tab draws nothing of its own: the document is the glass's.
 */
function Manus({ t, entry, entries, changed }) {
  const [note, setNote] = useState(null)
  useEffect(() => {
    let alive = true
    ;(async () => {
      const sha = (p) => (entries.find((e) => e.path === p) || {}).sha || ""
      const page = await heim.read(entry)
      const slides = slideTexts(page).filter((s) => s.parts.length)
      const has = entries.some((e) => e.path === SCRIPT)
      const script = has ? await heim.read(SCRIPT).catch(() => "") : ""
      if (!slides.length) return alive && setNote(t("noSlidesText"))
      if (!scriptHasSlides(script)) {
        await heim.save(SCRIPT, withScript(script, scriptFrom(slides, (n) => t("slide").replace("{n}", n))), { sha: sha(SCRIPT), message: t("scriptMade") })
        return
      }
      const edits = scriptEdits(slides, scriptLines(script))
      if (Object.keys(edits).length) await heim.save(entry, withTexts(page, slides, edits), { sha: sha(entry), message: t("commit") })
      if (alive) heim.doc(SCRIPT).catch(() => setNote(t("scriptLater")))
    })().catch((e) => alive && setNote(e && e.code === "conflict" ? t("conflict") : t("failed")))
    return () => {
      alive = false
    }
  }, [entry, changed])
  return note ? html`<p class="muted">${note}</p>` : null
}

/** One file of the folder as a card, an image shown in it. */
function Asset({ path }) {
  const ext = (path.split(".").pop() || "").toLowerCase()
  const [src, setSrc] = useState(null)
  const [size, setSize] = useState(null)
  useEffect(() => {
    let url
    heim.file(path).then(
      (bytes) => {
        setSize(bytes.byteLength)
        if (TYPES[ext]) setSrc((url = URL.createObjectURL(new Blob([bytes], { type: TYPES[ext] }))))
      },
      () => setSize(-1)
    )
    return () => url && URL.revokeObjectURL(url)
  }, [path])
  return html`<${Card} icon="file" title=${path} text=${size > 0 ? kb(size) : ""}>${src && html`<img class="asset" src=${src} alt=${path} />`}<//>`
}

function Presentation({ hello, changed }) {
  const t = translate(words, hello.language)
  const [entries, setEntries] = useState(null)
  const [tab, setTab] = useState("manus")
  // Assets has no document under it; Manus asks for the script.
  useEffect(() => {
    if (tab !== "manus") heim.doc(null).catch(() => undefined)
  }, [tab])
  useEffect(() => {
    let alive = true
    heim.tree().then((e) => alive && setEntries(e))
    return () => {
      alive = false
    }
  }, [changed])
  useEffect(() => fitHeight(), [entries])
  if (entries === null) return null
  const entry = deckEntry(entries)
  if (!entry) return html`<main class="stack page"><${Card} icon="file" title=${t("emptyTitle")} text=${t("empty")} /></main>`
  const sha = (entries.find((e) => e.path === entry) || {}).sha || ""
  const assets = assetsOf(entries, entry)
  return html`<main class="stack page">
    <${Deck} path=${entry} changed=${`${changed}:${sha}`} />
    <div class="stack-sm">
      <${Tabs} line tabs=${[{ id: "manus", label: t("manus") }, { id: "assets", label: `${t("assets")} (${assets.length})` }]} value=${tab} onChange=${setTab} />
      ${tab === "manus"
        ? html`<${Manus} t=${t} entry=${entry} entries=${entries} changed=${changed} />`
        : assets.length
          ? html`<div class="assets">${assets.map((p) => html`<${Asset} key=${p} path=${p} />`)}</div>`
          : html`<${Card} icon="folder" title=${t("noAssets")} text=${t("noAssetsText")} />`}
    </div>
  </main>`
}

if (globalThis.heimPort) mount(Presentation)
