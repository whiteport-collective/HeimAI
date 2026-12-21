// The apps' shared runtime (story 8.4a, decision 62): the app's side of the message interface, version 1
// (open-glass shared/app-protocol.ts), and preact with htm, so an app is plain ES modules with no build step:
//
//   import { heim, html, mount, useState } from "../_runtime/heim-app.js"     (an app of Heim's own)
//   mount(({ hello }) => html`<p>${hello.folder}</p>`)
//
//   const { folder } = await heim.hello()
//   const files = await heim.tree()                           [{ path, sha }], from the app's folder
//   const text = await heim.read("brief.md")
//   heim.tab("overview.html"); heim.prompt("overview.html", 3, "Shorter")   a deck's ⋯ (heim-deck.js)
//   const { repo, issues } = await heim.issues("open")        the Heim repo's GitHub issues (the issues app)
//
// The port is the only way out of the app's frame: everything it reads or writes goes through the glass, which answers
// only for the folder the app runs.
import { h, html, render, useEffect, useState } from "./preact-htm.js"

export { h, html, render, Component, createContext, useCallback, useContext, useEffect, useLayoutEffect, useMemo, useReducer, useRef, useState } from "./preact-htm.js"

const port = globalThis.heimPort
const waiting = new Map()
const listeners = new Map()
let next = 0

if (port) {
  port.onmessage = (e) => {
    const d = e.data || {}
    if (d.re && waiting.has(d.re)) {
      const { ok, fail } = waiting.get(d.re)
      waiting.delete(d.re)
      if (d.ok) ok(d)
      else fail(Object.assign(new Error(d.code || "failed"), { code: d.code }))
    } else if (d.type && listeners.has(d.type)) for (const f of listeners.get(d.type)) f(d)
  }
}

/** One request to the glass; resolves with its answer, rejects with an Error whose `code` says why. */
export function ask(type, args = {}) {
  if (!port) return Promise.reject(Object.assign(new Error("no glass"), { code: "no-glass" }))
  const id = `r${++next}`
  return new Promise((ok, fail) => {
    waiting.set(id, { ok, fail })
    port.postMessage({ v: 1, id, type, ...args })
  })
}

export const heim = {
  hello: () => ask("hello"),
  tree: () => ask("tree").then((a) => a.entries),
  read: (path) => ask("read", { path }).then((a) => a.text),
  file: (path) => ask("file", { path }).then((a) => a.bytes),
  /** One commit of `text` at `path` in the app's folder; `sha` the version read (a newer one is refused: `conflict`). */
  save: (path, text, { sha, message } = {}) => ask("save", { path, text, ...(sha && { sha }), ...(message && { message }) }),
  open: (path) => ask("open", { path }),
  size: (height) => ask("size", { height }),
  /** The glass draws this document of the folder under the app's frame, written in place; `null` for none (8.4 AC2b). */
  doc: (path) => ask("doc", path ? { path } : {}),
  /** The glass opens a file of the folder (a deck) as a page of its own in a new tab, on a click in the app. */
  tab: (path) => ask("tab", { path }),
  /** One 💭 line in the queue about slide `slide` (from 1) of the deck at `path`, in the person's words; `read-only` when they cannot write. */
  prompt: (path, slide, text) => ask("prompt", { path, slide, text }),
  /**
   * The Heim repo's GitHub issues, read only (issue #113): { repo, issues: [{ number, title, state, type?, labels, url,
   * parent?, subIssues }] }; `state` "open", "closed" or "all". Rejects with `no-access` when GitHub refuses the glass.
   */
  issues: (state = "open") => ask("issues", { state }),
  /** The Heim's known people, its users and its people's documents, wherever they lie: [{ id, name, kind, heim? }] (#129). */
  people: () => ask("people").then((a) => a.people),
  /**
   * Several files of the folder in one commit (#128, #134): each { path, text } written, { path, from, text? } moved,
   * { path, remove: true } taken out, each with `base`, the text read (null: not there yet; a newer one: `conflict`);
   * `line`, one "- [ ] …" point for the Heim's queue in the same commit. Resolves with { commit }.
   */
  commit: (changes, { line, message } = {}) => ask("commit", { changes, ...(line && { line }), ...(message && { message }) }),
  /** A 👋 turn line from the content at `path` to the queue of the person's own Heim `to`, "owner/repo" (#130). */
  deliver: (path, to, line) => ask("deliver", { path, to, line }),
  /** That Heim's queue as it is now, its text, so a turn delivered there says Sent (#130). */
  queued: (to) => ask("queued", { to }).then((a) => a.text),
  /** The glass's theme, language or a changed file: `on("changed", f)`. */
  on: (type, f) => listeners.set(type, [...(listeners.get(type) || []), f]),
}

/** Asks the glass for a frame as tall as the page, now and whenever it grows, for an app shown inside a page. */
export function fitHeight() {
  // The body's own height: the root's scrollHeight is never less than the frame, so a frame could only grow.
  const tell = () => heim.size(Math.ceil(document.body.getBoundingClientRect().height)).catch(() => {})
  // The glass scrolls the page; a frame that fits needs no scrollbar of its own for a pixel's rounding.
  document.documentElement.style.overflow = "hidden"
  new ResizeObserver(tell).observe(document.body)
  tell()
}

/**
 * An app's words in the glass's language (open-glass NFR12): `table` is `{ en: {...}, sv: {...} }` from the app's own
 * `lang.js`; `t(key, { n })` takes `key.one` when n is 1 and fills `{n}`; English, then the key itself, when a word is missing.
 */
export function translate(table, language) {
  const words = table[language] || table.en || {}
  return (key, vars = {}) => {
    const raw = (vars.n === 1 && (words[`${key}.one`] ?? table.en?.[`${key}.one`])) || words[key] || table.en?.[key] || key
    return raw.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m))
  }
}

/** The glass's theme and language on the page: `dark` on the root as the glass has it, `lang` for spelling and speech. */
function dress(theme, language) {
  if (theme) document.documentElement.classList.toggle("dark", theme === "dark")
  if (language) document.documentElement.lang = language
}

/**
 * Draws an app's root component into the page once the glass has said hello, and again when the theme, the language or a
 * file changes. The component gets `{ hello, changed }`: `hello` the glass's answer (folder, owner, apps, commit, theme,
 * language), `changed` a count that grows with every change the glass reports, for an effect to read again on.
 */
export function mount(App, into = document.body) {
  function Root() {
    const [hello, setHello] = useState(null)
    const [failed, setFailed] = useState(null)
    const [changed, setChanged] = useState(0)
    useEffect(() => {
      heim.hello().then(
        (a) => {
          dress(a.theme, a.language)
          setHello(a)
        },
        (e) => setFailed(e.code || String(e)),
      )
      heim.on("theme", (d) => dress(d.theme))
      heim.on("language", (d) => {
        dress(undefined, d.language)
        setHello((a) => a && { ...a, language: d.language })
      })
      heim.on("changed", () => setChanged((n) => n + 1))
    }, [])
    if (failed) return html`<p class="muted">The glass did not answer (${failed}).</p>`
    if (!hello) return null
    return h(App, { hello, changed })
  }
  render(h(Root), into)
}
