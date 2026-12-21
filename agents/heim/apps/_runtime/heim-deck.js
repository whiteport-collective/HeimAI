// A deck as the apps draw it (open-glass story 8.2 AC7): an HTML page, alone or in a folder of its own with its images and
// assets beside it. The page is read through the glass and every file it names inside its folder (an image, a style
// sheet, a script, a font) is written into it, so it draws whole in the app's frame with nothing reached from outside.
// The deck tells the app its shown slide and turns to the slide the app asks for (story 3.19 AC6, as the files origin's
// shell did for the old glass), and carries the old glass's ⋯ at its top right (story 3.25 AC6 and AC10).
import { heim, html, translate, useEffect, useRef, useState } from "./heim-app.js"

const TYPES = {
  png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", gif: "image/gif", webp: "image/webp", svg: "image/svg+xml",
  avif: "image/avif", ico: "image/x-icon", css: "text/css", js: "text/javascript", mjs: "text/javascript",
  woff: "font/woff", woff2: "font/woff2", ttf: "font/ttf", otf: "font/otf", mp4: "video/mp4", webm: "video/webm",
  mp3: "audio/mpeg", json: "application/json",
}

/** The deck's page in a deck folder: `index.html`, else its only or first HTML page; none when it holds none. */
export function deckEntry(entries, folder = "") {
  const base = folder ? `${folder.replace(/\/$/, "")}/` : ""
  const pages = entries.map((e) => e.path).filter((p) => p.startsWith(base) && !p.slice(base.length).includes("/") && /\.html?$/i.test(p))
  return pages.find((p) => p.slice(base.length).toLowerCase() === "index.html") ?? pages.sort()[0]
}

/** A path the page names, from the folder the app runs; null for one outside it, an address, an anchor or data. */
export function resolveIn(dir, ref) {
  if (!ref || /^(?:[a-z][a-z0-9+.-]*:|\/\/|#|\/)/i.test(ref)) return null
  const parts = (dir ? dir.split("/") : []).concat(ref.split(/[?#]/)[0].split("/"))
  const out = []
  for (const p of parts) {
    if (!p || p === ".") continue
    if (p === "..") {
      if (!out.length) return null
      out.pop()
    } else out.push(p)
  }
  return out.join("/")
}

function dataUrl(path, bytes) {
  const type = TYPES[(path.split(".").pop() || "").toLowerCase()] || "application/octet-stream"
  const view = new Uint8Array(bytes)
  let bin = ""
  for (let i = 0; i < view.length; i += 0x8000) bin += String.fromCharCode.apply(null, view.subarray(i, i + 0x8000))
  return `data:${type};base64,${btoa(bin)}`
}

const ATTR = /(\s(?:src|href|poster|data)\s*=\s*)(["'])([^"']*)\2/gi
const URL_IN_CSS = /url\(\s*(["']?)([^"')]+)\1\s*\)/gi

/** The page at `path` with every file it names inside its folder written into it, so it draws whole. */
export async function deckHtml(path) {
  const dir = path.includes("/") ? path.slice(0, path.lastIndexOf("/")) : ""
  const page = await heim.read(path)
  const refs = new Set()
  for (const m of page.matchAll(ATTR)) refs.add(m[3])
  for (const m of page.matchAll(URL_IN_CSS)) refs.add(m[2])
  const files = new Map()
  await Promise.all(
    [...refs].map(async (ref) => {
      const at = resolveIn(dir, ref)
      if (!at) return
      // A file the page names that cannot be read keeps its name, and the console says why.
      const bytes = await heim.file(at).catch((e) => (console.warn(`heim-deck: ${at} not read (${e && e.code})`), null))
      if (bytes) files.set(ref, dataUrl(at, bytes))
    })
  )
  return withBridge(
    page
      .replace(ATTR, (all, lead, q, ref) => (files.has(ref) ? `${lead}${q}${files.get(ref)}${q}` : all))
      .replace(URL_IN_CSS, (all, q, ref) => (files.has(ref) ? `url(${q}${files.get(ref)}${q})` : all))
  )
}

// ---------- The deck and its tabs (story 3.19 AC6, 3.25 AC7) ----------

// The deck's side, written into its page: its slides are the page's `.slide` elements, the shown one marked `active` (or
// `aria-current`, or the page's `#<n>` from 1). It tells the app `{ heimDeck: { at, docs } }` as they change, `docs` each
// slide's `data-doc`, and turns to the slide the app asks with `{ heimDeckGo: n }` through its `#<n>`. Nothing else of
// the page crosses; the shell on the files origin did the same for the old glass (files/public/shell.js).
const BRIDGE = `(() => {
  let said = ""
  const tell = () => {
    const slides = Array.from(document.querySelectorAll(".slide"))
    if (!slides.length) return
    let at = slides.findIndex((s) => s.classList.contains("active") || s.hasAttribute("aria-current"))
    if (at < 0) {
      const h = parseInt(location.hash.slice(1), 10)
      at = h >= 1 && h <= slides.length ? h - 1 : 0
    }
    const deck = { at, docs: slides.map((s) => s.getAttribute("data-doc")) }
    const now = JSON.stringify(deck)
    if (now === said) return
    said = now
    parent.postMessage({ heimDeck: deck }, "*")
  }
  const start = () => {
    new MutationObserver(tell).observe(document.body, { attributes: true, attributeFilter: ["class", "aria-current"], subtree: true })
    addEventListener("hashchange", tell)
    tell()
  }
  if (document.readyState === "loading") addEventListener("DOMContentLoaded", start)
  else start()
  addEventListener("message", (e) => {
    const n = e.source === parent && e.data ? e.data.heimDeckGo : undefined
    if (Number.isInteger(n) && n >= 0) location.hash = "#" + (n + 1)
  })
})()`

/** The page with the deck's side of the bridge at the end of its body. */
export function withBridge(page) {
  const tag = `<script>${BRIDGE}</script>`
  return /<\/body\s*>/i.test(page) ? page.replace(/<\/body\s*>(?![\s\S]*<\/body\s*>)/i, (end) => tag + end) : page + tag
}

/** Lower case, without accents, words split at anything else: "Résumé" and "resume" agree. */
const plain = (s) =>
  s
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim()

/** What a document may be named by on a slide: its file name, that without the extension or the number, and its title. */
function namesOf(doc) {
  const file = doc.path.split("/").pop() || ""
  const stem = file.replace(/\.[^.]+$/, "")
  return [file, stem, stem.replace(/^\d+[-_. ]*/, ""), doc.title || ""].map(plain).filter((n) => n.length >= 3)
}

/** The most a slide's name may run past a document's name and still be it: Swedish "Briefen" for "brief". */
const ENDING = 3

/**
 * The tab a slide's `data-doc` names, among `docs` ([{ path, title }]): a document whose file name, name or title it is,
 * or that with a short ending; the exact name first, then the longest. Undefined when none does. The old glass's rule
 * (open-glass web/src/lib/deck.ts `tabOf`), so a deck's tabs turn as they did.
 */
export function tabOf(name, docs) {
  if (!name) return undefined
  const asked = plain(name.split("/").pop() || "")
  if (!asked) return undefined
  let best
  for (const d of docs) {
    for (const n of namesOf(d)) {
      const score = asked === n ? 1000 + n.length : asked.startsWith(n) && !asked.slice(n.length).includes(" ") && asked.length - n.length <= ENDING ? n.length : 0
      if (score && (!best || score > best.score)) best = { path: d.path, score }
    }
  }
  return best && best.path
}

/** The tab of the slide the deck shows; undefined on a slide of no document (the title, a closing slide). */
export const shownTab = (deck, docs) => tabOf(deck.docs[deck.at], docs)

/** The slide a chosen tab turns the deck to: the tab's first; none when the deck already shows one of the tab's, or has none. */
export function slideFor(tab, deck, docs) {
  if (shownTab(deck, docs) === tab) return undefined
  const at = deck.docs.findIndex((d) => tabOf(d, docs) === tab)
  return at < 0 ? undefined : at
}

// ---------- The ⋯ at the deck's top right (story 3.25 AC6 and AC10) ----------

const WORDS = {
  en: {
    menu: "More for the page",
    full: "Full screen",
    tab: "Open in a new tab",
    blocked: "The browser blocked the new tab. Allow pop-ups for the glass and try again.",
    prompt: "Prompt about this slide",
    promptTitle: "What is the agent to do with slide {n}?",
    promptHint: "It goes to the queue; the agent changes the deck's script first and rebuilds the deck from it. Ctrl+Enter sends.",
    placeholder: "In your own words. It goes to the queue, and the agent takes it when it next wakes.",
    cancel: "Cancel",
    send: "To the queue",
    writing: "Writing…",
    failed: "It could not be sent ({code}).",
  },
  sv: {
    menu: "Mer för sidan",
    full: "Helskärm",
    tab: "Öppna i en ny flik",
    blocked: "Webbläsaren stoppade den nya fliken. Tillåt popup-fönster för glaset och försök igen.",
    prompt: "Prompta om den här bilden",
    promptTitle: "Vad ska agenten göra med bild {n}?",
    promptHint: "Det går till kön; agenten ändrar presentationens manus först och bygger om presentationen från det. Ctrl+Enter skickar.",
    placeholder: "Med dina egna ord. Det går till kön, och agenten tar det nästa gång den vaknar.",
    cancel: "Avbryt",
    send: "Till kön",
    writing: "Skriver…",
    failed: "Det gick inte att skicka ({code}).",
  },
}

const svg = (paths) =>
  html`<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`
const Ellipsis = () => svg(html`<circle cx="12" cy="12" r="1" /><circle cx="19" cy="12" r="1" /><circle cx="5" cy="12" r="1" />`)
const Maximize = () => svg(html`<path d="M8 3H5a2 2 0 0 0-2 2v3" /><path d="M21 8V5a2 2 0 0 0-2-2h-3" /><path d="M3 16v3a2 2 0 0 0 2 2h3" /><path d="M16 21h3a2 2 0 0 0 2-2v-3" />`)
const External = () => svg(html`<path d="M15 3h6v6" /><path d="M10 14 21 3" /><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />`)
const Message = () => svg(html`<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />`)

/**
 * The ⋯ menu as the old glass drew it on a framed deck: Full screen, on the deck's frame, so it fills the screen and Esc
 * brings it back; Open in a new tab, the deck as a page of its own; and, where the person may write and the deck has
 * told its slide, Prompt about this slide: a small field under the dots, Ctrl+Enter sends, one 💭 line in the queue
 * naming the deck, the slide and its script's section (the glass writes it, `prompt`). The slide is the one shown when
 * the field opened, so flipping the deck behind it does not change what the prompt is about.
 */
export function DeckMenu({ path, frame, at, write, language }) {
  const t = translate(WORDS, language)
  const [open, setOpen] = useState(false)
  const [asked, setAsked] = useState(null)
  const [text, setText] = useState("")
  const [busy, setBusy] = useState(false)
  const [said, setSaid] = useState(null)
  const box = useRef(null)
  const field = useRef(null)
  useEffect(() => {
    if (!open) return
    const away = (e) => box.current && !box.current.contains(e.target) && setOpen(false)
    const esc = (e) => e.key === "Escape" && setOpen(false)
    document.addEventListener("pointerdown", away)
    document.addEventListener("keydown", esc)
    return () => {
      document.removeEventListener("pointerdown", away)
      document.removeEventListener("keydown", esc)
    }
  }, [open])
  useEffect(() => {
    if (asked !== null && field.current) field.current.focus()
  }, [asked])
  const full = typeof document !== "undefined" && document.fullscreenEnabled
  const slide = at !== undefined && write
  const choose = (f) => () => {
    setOpen(false)
    setSaid(null)
    f()
  }
  const close = () => {
    if (busy) return
    setAsked(null)
    setSaid(null)
  }
  const submit = async () => {
    if (busy || !text.trim()) return
    setBusy(true)
    setSaid(null)
    try {
      await heim.prompt(path, asked + 1, text)
      setText("")
      setAsked(null)
    } catch (e) {
      setSaid(t("failed", { code: (e && e.code) || "failed" }))
    }
    setBusy(false)
  }
  return html`<div class="deck-menu" ref=${box}>
    <button type="button" class="deck-dots" aria-label=${t("menu")} title=${t("menu")} aria-haspopup="menu" aria-expanded=${open} onClick=${() => setOpen(!open)}>
      <${Ellipsis} />
    </button>
    ${open &&
    html`<div class="menu" role="menu">
      ${full && html`<button type="button" role="menuitem" class="menu-item" onClick=${choose(() => frame() && frame().requestFullscreen().catch(() => {}))}><${Maximize} />${t("full")}</button>`}
      <button type="button" role="menuitem" class="menu-item" onClick=${choose(() => heim.tab(path).catch(() => setSaid(t("blocked"))))}><${External} />${t("tab")}</button>
      ${slide &&
      html`<button type="button" role="menuitem" class="menu-item" onClick=${choose(() => setAsked(at))}><${Message} />${t("prompt")}</button>`}
    </div>`}
    ${asked !== null &&
    html`<form
      class="menu form deck-prompt"
      onSubmit=${(e) => {
        e.preventDefault()
        submit()
      }}
    >
      <label class="field">
        ${t("promptTitle", { n: asked + 1 })}
        <textarea
          ref=${field}
          class="input"
          rows="3"
          value=${text}
          disabled=${busy}
          placeholder=${t("placeholder")}
          onInput=${(e) => setText(e.target.value)}
          onKeyDown=${(e) => e.key === "Enter" && (e.metaKey || e.ctrlKey) && submit()}
        ></textarea>
      </label>
      <p class="muted small">${t("promptHint")}</p>
      ${said && html`<p class="small error" role="alert">${said}</p>`}
      <div class="row-end">
        <button type="button" class="button ghost" disabled=${busy} onClick=${close}>${t("cancel")}</button>
        <button type="submit" class="button primary" disabled=${busy || !text.trim()}>${busy ? t("writing") : t("send")}</button>
      </div>
    </form>`}
    ${asked === null && said && html`<p class="small error deck-said" role="alert">${said}</p>`}
  </div>`
}

/**
 * A deck drawn whole in a frame of its own, 16:9 as the glass draws one; nothing while it is read. `onDeck` gets the
 * shown slide and each slide's `data-doc` as the deck tells them; `go` (`{ slide, k }`, a new `k` for each ask) turns it.
 * With `menu` (`{ write, language }`) the ⋯ stands at its top right.
 */
export function Deck({ path, changed, onDeck, go, menu }) {
  const [page, setPage] = useState(null)
  const [at, setAt] = useState(undefined)
  const ref = useRef(null)
  const told = useRef(onDeck)
  told.current = onDeck
  useEffect(() => {
    let alive = true
    deckHtml(path).then((p) => alive && setPage(p), () => alive && setPage(""))
    return () => {
      alive = false
    }
  }, [path, changed])
  useEffect(() => {
    const hear = (e) => {
      const d = e.data && e.data.heimDeck
      if (!ref.current || e.source !== ref.current.contentWindow || !d || !Number.isInteger(d.at) || !Array.isArray(d.docs)) return
      const deck = { at: d.at, docs: d.docs.map((x) => (typeof x === "string" ? x : null)) }
      setAt(deck.at)
      if (told.current) told.current(deck)
    }
    addEventListener("message", hear)
    return () => removeEventListener("message", hear)
  }, [])
  useEffect(() => {
    if (go && ref.current && ref.current.contentWindow) ref.current.contentWindow.postMessage({ heimDeckGo: go.slide }, "*")
  }, [go && go.k])
  if (!page) return null
  return html`<div class="deck-box">
    <iframe ref=${ref} class="deck" title=${path} sandbox="allow-scripts" allow="fullscreen" allowfullscreen srcdoc=${page}></iframe>
    ${menu && html`<${DeckMenu} path=${path} frame=${() => ref.current} at=${at} write=${menu.write} language=${menu.language} />`}
  </div>`
}

// The slides' text, for the presentation's Manus (story 8.2 AC10): read from the page as written and written back in place,
// so a change touches only the words changed and the rest of the page stays as it was, byte for byte.

const SLIDE = /<section\b[^>]*\bclass\s*=\s*["'][^"']*\bslide\b[^"']*["'][^>]*>/gi
const SKIP = /<(script|style|template)\b[^>]*>[\s\S]*?<\/\1\s*>|<!--[\s\S]*?-->/gi
const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " }

const decode = (s) =>
  s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (all, e) =>
    e[0] === "#" ? String.fromCodePoint(e[1].toLowerCase() === "x" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)) : (ENTITIES[e.toLowerCase()] ?? all)
  )
const encode = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/ /g, "&nbsp;")

/**
 * Each slide (`<section class="slide …">`) with its pieces of text in order: `at` and `end` mark the words in the page
 * (the space around them left out), `text` is what they read. Text in a script, a style or a comment is never a piece.
 */
export function slideTexts(page) {
  const starts = [...page.matchAll(SLIDE)].map((m) => m.index)
  const skipped = [...page.matchAll(SKIP)].map((m) => [m.index, m.index + m[0].length])
  const slides = starts.map((_, n) => ({ n: n + 1, parts: [] }))
  const text = />([^<>]+)</g
  for (const m of page.matchAll(text)) {
    const from = m.index + 1
    if (skipped.some(([a, b]) => from > a && from < b)) continue
    const raw = m[1]
    const core = raw.trim()
    if (!core) continue
    const at = from + raw.indexOf(core)
    let s = -1
    for (let i = 0; i < starts.length && starts[i] < at; i++) s = i
    if (s < 0) continue
    slides[s].parts.push({ at, end: at + core.length, text: decode(core) })
  }
  return slides
}

/** The page with some pieces rewritten: `edits` maps a piece's `at` to its new text; the rest is left as written. */
export function withTexts(page, slides, edits) {
  const parts = slides.flatMap((s) => s.parts).filter((p) => p.at in edits && edits[p.at] !== p.text).sort((a, b) => b.at - a.at)
  let out = page
  for (const p of parts) out = out.slice(0, p.at) + encode(edits[p.at]) + out.slice(p.end)
  return out
}

// The script as an ordinary document (story 8.2 AC10, corrected 2026-12-19): a heading per slide in the deck's order and
// a line per piece of text under it, written freely in the glass; its lines go back into the slides in order.

const FRONT = /^---\r?\n[\s\S]*?\r?\n---[ \t]*(?:\r?\n|$)/

/** The script's body written from the slides: `## <label n>` per slide, a blank line between its pieces. */
export function scriptFrom(slides, label = (n) => `Slide ${n}`) {
  return slides.map((s) => [`## ${label(s.n)}`, "", ...s.parts.flatMap((p, i) => (i ? ["", p.text] : [p.text]))].join("\n")).join("\n\n") + "\n"
}

/** Whether the script holds slides yet: a `## ` heading in its body. */
export const scriptHasSlides = (md) => /^##\s/m.test(md.replace(FRONT, ""))

/**
 * The script with the slides written under its front matter, which is kept but for `show:`: in a deck folder the app
 * draws the deck, so a pointer to it would draw it a second time above the script.
 */
export function withScript(md, body) {
  const front = (md.match(FRONT) || [""])[0].replace(/^show:.*\r?\n/m, "")
  return `${front}${front && !front.endsWith("\n") ? "\n" : ""}${front ? "\n" : ""}${body}`
}

/** Each `## ` section's lines in order, a line per piece; blank lines and the front matter left out. */
export function scriptLines(md) {
  const out = []
  for (const line of md.replace(FRONT, "").split(/\r?\n/)) {
    if (/^##\s/.test(line)) out.push([])
    else if (out.length && line.trim()) out[out.length - 1].push(line.trim())
  }
  return out
}

/**
 * The edits that bring the slides in line with the script: slide by slide in order, line by line onto its pieces; a slide
 * or a line the script lacks keeps its text, a line beyond the slide's pieces has nowhere to go and is left.
 */
export function scriptEdits(slides, lines) {
  const edits = {}
  slides.forEach((s, i) => s.parts.forEach((p, j) => {
    const line = lines[i] && lines[i][j]
    if (line !== undefined && line !== p.text) edits[p.at] = line
  }))
  return edits
}
