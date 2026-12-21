// A document as the apps read it (story 8.4a): its language section, front matter, title, short text and readable name,
// the same rules as the glass's own (open-glass web/src/lib/markdown.ts), so a card in an app says what a card said before.

import { Marked } from "./marked.js"

const LANG_LINE = /^<!--\s*lang:\s*([a-z]{2,3}(?:-[a-z0-9]+)?)\s*-->\s*$/i
const FENCE = /^\s*(```|~~~)/

/** The shared text and the section in `lang` (else English, else the first) of a document in several languages (story 5.5 AC2b). */
export function inLanguage(body, lang = "en") {
  if (!/<!--\s*lang:/i.test(body)) return body
  const shared = []
  const sections = new Map()
  let into = shared
  let fenced = false
  for (const line of body.split(/\r?\n/)) {
    if (FENCE.test(line)) fenced = !fenced
    const m = fenced ? null : line.match(LANG_LINE)
    if (!m) {
      into.push(line)
      continue
    }
    const code = m[1].toLowerCase()
    into = sections.get(code) || []
    sections.set(code, into)
  }
  if (!sections.size) return body
  const chosen = sections.get(lang.toLowerCase()) || sections.get("en") || [...sections.values()][0]
  return [...shared, ...chosen].join("\n")
}

/** Flat `key: value` lines of the YAML front matter as an object, and the text under it. */
export function frontmatter(body) {
  const m = body.match(/^---\r?\n([\s\S]*?)\r?\n---[ \t]*(?:\r?\n|$)/)
  if (!m) return { data: {}, text: body }
  const data = {}
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([^\s:#][^\s:]*):\s*(.*?)\s*$/)
    if (kv) data[kv[1]] = kv[2].replace(/^["']|["']$/g, "")
  }
  return { data, text: body.slice(m[0].length) }
}

/** A line without Pandoc's marks (story 4.9): `[term sheet]{lang=en}` keeps its words, a heading's `{#id}` goes. */
export function withoutMarks(line) {
  const attrs = String.raw`\{\s*(?:[#.][^{}]*|[^{}=]*=[^{}]*)\}`
  return line.replace(new RegExp(String.raw`\[([^[\]]*)\]` + attrs, "g"), "$1").replace(new RegExp(String.raw`\s*` + attrs + String.raw`\s*$`), "")
}

const HANDOVER = /^(\d{4}-\d{2}-\d{2})_\d{2}-\d{2}-[a-z0-9]+-[a-z0-9]+-(.+)\.md$/i
const capitalize = (s) => s.charAt(0).toUpperCase() + s.slice(1)

/** A file or folder name made readable: no number prefix, no extension, dashes to spaces; a handover as its date and summary. */
export function prettyName(path) {
  const name = path.replace(/\/$/, "").split("/").pop() || path
  const handover = name.match(HANDOVER)
  if (handover) return `${handover[1]} · ${capitalize(handover[2].replace(/-/g, " "))}`
  return capitalize(name.replace(/\.(md|yaml|yml|html?)$/i, "").replace(/^\d+-/, "").replace(/-/g, " "))
}

/** The first `# ` heading without its marks, else the file name made readable. */
export function docTitle(path, body, lang) {
  const h1 = frontmatter(inLanguage(body, lang)).text.match(/^#\s+(.+)$/m)
  return (h1 && withoutMarks(h1[1]).trim()) || prettyName(path)
}

/** The first ordinary paragraph's line, shortened to 180 characters, for cards. */
export function docSummary(body, lang) {
  for (const raw of frontmatter(inLanguage(body, lang)).text.split(/\r?\n/)) {
    const line = raw.trim()
    if (!line || /^(#|>|\||-|\*|\d+\.|<|```|---|:::)/.test(line)) continue
    const text = withoutMarks(line).replace(/\*\*|__|`|\[([^\]]+)\]\([^)]+\)/g, (_, link) => link || "")
    return text.length > 180 ? `${text.slice(0, 177).trimEnd()}…` : text
  }
  return ""
}

/** Names in numeric order, as a person counts: `2-x` before `10-x`. */
export const byName = (a, b) => a.localeCompare(b, undefined, { numeric: true, sensitivity: "base" })

/** Paths in the Heim's order: those `glass:` gives an `order` first, lower first, then the rest by name (story 8.8 AC6).
 *  `entries` are the tree's [{ path, order? }]. */
export function inOrder(paths, entries) {
  const at = new Map(entries.filter((e) => typeof e.order === "number").map((e) => [e.path, e.order]))
  return [...paths].sort((a, b) => {
    const x = at.get(a)
    const y = at.get(b)
    if (x !== undefined && y !== undefined && x !== y) return x - y
    if (x !== undefined && y === undefined) return -1
    if (y !== undefined && x === undefined) return 1
    return byName(a, b)
  })
}

// Any HTML in a document is shown as text, never drawn: an app draws what the Heim wrote, not what a document may carry.
const escapeHtml = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
const marked = new Marked({ gfm: true, renderer: { html: ({ text }) => escapeHtml(text) } })

/** A document's text (front matter and language sections taken care of) as HTML for an app's page. */
export function renderDoc(body, lang) {
  return marked.parse(frontmatter(inLanguage(body, lang)).text, { async: false })
}

/** One line of markdown (a value in a yaml, a task) as HTML, its HTML shown as text (the glass's renderInline). */
export function renderInline(text) {
  return marked.parseInline(text, { async: false })
}
