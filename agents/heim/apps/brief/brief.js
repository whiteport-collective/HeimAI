// The brief app (open-glass story 8.4 AC2): the brief's presentation first, then each document of the folder as a tab,
// drawn on the runtime's shared parts. The chosen tab's document is the glass's own, drawn under the frame and written in
// place (story 8.4 AC2b); a glass that cannot do that gets it read only here, where a link opens its place in the glass.
// The deck and the tabs move together, both ways, as in the old brief (story 3.19 AC6): flipping the deck chooses its
// slide's tab, and choosing a tab turns the deck to that document's first slide. The deck has the old brief's ⋯.
import { fitHeight, heim, html, mount, translate, useEffect, useRef, useState } from "../_runtime/heim-app.js"
import { docTitle, inOrder, renderDoc } from "../_runtime/heim-doc.js"
import { Deck, deckEntry, shownTab, slideFor } from "../_runtime/heim-deck.js"
import { Tabs } from "../_runtime/heim-parts.js"
import words from "./lang.js"

const DECKS = ["overview.html", "presentation.html"]
const DECK_FOLDERS = ["overview", "presentation"]

/**
 * The brief's deck and its documents, in the Heim's order (`glass:`), else by name; the deck's script and hidden files left
 * out. The deck is a page in the folder (`overview.html`) or a deck folder (`overview/`, its page and images inside it, the
 * presentation app's, story 8.2 AC7), drawn whole either way.
 */
export function briefOf(entries) {
  const top = entries.filter((e) => !e.hidden).map((e) => e.path).filter((p) => !p.includes("/") && !p.startsWith(".") && !p.startsWith("_"))
  const page = DECKS.find((d) => top.includes(d))
  const folder = !page && DECK_FOLDERS.find((d) => deckEntry(entries, d))
  const deck = page || (folder ? deckEntry(entries, folder) : undefined)
  const script = page && `${page.replace(/\.html$/, "")}-script.md`
  return { deck, docs: inOrder(top.filter((p) => /\.md$/i.test(p) && p !== script), entries) }
}

function Brief({ hello, changed }) {
  const t = translate(words, hello.language)
  const [shape, setShape] = useState(null)
  const [texts, setTexts] = useState({})
  const [tab, setTab] = useState(null)
  useEffect(() => {
    let alive = true
    heim.tree().then(async (entries) => {
      const s = briefOf(entries)
      const read = await Promise.all(s.docs.map((p) => heim.read(p).then((x) => [p, x], () => [p, ""])))
      if (!alive) return
      setShape(s)
      setTexts(Object.fromEntries(read))
      setTab((now) => (now && s.docs.includes(now) ? now : s.docs[0]))
    })
    return () => {
      alive = false
    }
  }, [changed])
  useEffect(() => fitHeight(), [])
  // The glass draws the chosen document under the frame; `own` when it cannot, and the app shows it read only.
  const [own, setOwn] = useState(false)
  useEffect(() => {
    if (tab) heim.doc(tab).then(() => setOwn(false), () => setOwn(true))
  }, [tab, changed])

  const onClick = (e) => {
    const a = e.target.closest && e.target.closest("a")
    if (!a) return
    e.preventDefault()
    const to = a.getAttribute("href") || ""
    if (/^https?:/i.test(to)) return window.open(to, "_blank", "noopener")
    if (to.startsWith("#")) return
    heim.open(to)
  }

  // The deck as it last told its slide, and the turn asked of it (`k` grows with each ask).
  const deck = useRef(null)
  const [go, setGo] = useState(null)
  const titled = shape ? shape.docs.map((p) => ({ path: p, title: docTitle(p, texts[p] || "", hello.language) })) : []
  const onDeck = (d) => {
    deck.current = d
    const belongs = shownTab(d, titled)
    if (belongs) setTab(belongs)
  }
  const choose = (next) => {
    setTab(next)
    const to = deck.current && slideFor(next, deck.current, titled)
    if (to !== undefined && to !== null) setGo((g) => ({ slide: to, k: ((g && g.k) || 0) + 1 }))
  }

  if (!shape) return null
  return html`<main class="stack page">
    ${shape.deck && html`<${Deck} path=${shape.deck} changed=${changed} onDeck=${onDeck} go=${go} menu=${{ write: !!hello.write, language: hello.language }} />`}
    ${shape.docs.length
      ? html`<div class="stack-sm">
          <${Tabs} line tabs=${titled.map((d) => ({ id: d.path, label: d.title }))} value=${tab} onChange=${choose} />
          ${own && html`<article class="sheet prose" onClick=${onClick} dangerouslySetInnerHTML=${{ __html: renderDoc(texts[tab] || "", hello.language) }} />`}
        </div>`
      : html`<p class="muted">${t("empty")}</p>`}
  </main>`
}

if (globalThis.heimPort) mount(Brief)
