// The Paperclip app (open-glass story 8.4, Mårten, 2026-12-18): the issues and their conversations, from the documents
// `paperclip.py talk` writes into the folder; read only. The list from index.json, drawn with the kit's List (decision 64), the chosen issue's document drawn
// beside it; its story links and issue numbers open in the glass or in the app.
import { fitHeight, heim, html, mount, translate, useEffect, useRef, useState } from "../_runtime/heim-app.js"
import { renderDoc } from "../_runtime/heim-doc.js"
import { Badge, List } from "../_runtime/heim-parts.js"
import words from "./lang.js"

/** The four groups, what the person must act on first. */
export const GROUPS = [
  ["waits", ["board", "blocked"]],
  ["running", ["in_progress", "in_review"]],
  ["planned", ["todo", "backlog"]],
  ["done", ["done", "cancelled"]],
]

/** The issues in their groups, each group newest first; a status no group knows goes with what runs. */
export function grouped(list) {
  const known = new Set(GROUPS.flatMap(([, s]) => s))
  return GROUPS.map(([id, statuses]) => [
    id,
    list.filter((i) => statuses.includes(i.status) || (id === "running" && !known.has(i.status))).sort((a, b) => (b.updated || "").localeCompare(a.updated || "")),
  ]).filter(([, items]) => items.length)
}

const when = (stamp, lang) => {
  const d = new Date(stamp)
  if (isNaN(d)) return ""
  const today = new Date().toDateString() === d.toDateString()
  return today ? d.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" }) : d.toLocaleDateString(lang, { day: "numeric", month: "short" })
}

/** A conversation's HTML with every other issue number the list has made a link to it, outside links and code. */
export function linkIssues(htmlText, known, self) {
  return htmlText.replace(/(<a\b[\s\S]*?<\/a>|<code\b[\s\S]*?<\/code>|<pre\b[\s\S]*?<\/pre>)|\b([A-Z][A-Z0-9]{1,9}-\d{1,6})\b/g, (m, skip, id) =>
    skip ? skip : known.has(id) && id !== self ? `<a href="#${id}" data-issue="${id}">${id}</a>` : m,
  )
}

function Paperclip({ hello, changed }) {
  const t = translate(words, hello.language)
  const [list, setList] = useState(null)
  const [chosen, setChosen] = useState(null)
  const [doc, setDoc] = useState("")
  const body = useRef(null)

  useEffect(() => {
    heim.read("index.json").then(
      (text) => {
        const all = JSON.parse(text)
        setList(all)
        setChosen((c) => c || (grouped(all)[0]?.[1][0]?.issue ?? null))
      },
      () => setList([]),
    )
  }, [changed])
  useEffect(() => {
    if (!chosen) return
    heim.read(`${chosen}.md`).then((text) => setDoc(text), () => setDoc(""))
  }, [chosen, changed])
  useEffect(() => fitHeight(), [])

  // A link in the conversation: an issue number chooses that issue here, a story or a document opens it in the glass.
  const onClick = (e) => {
    const a = e.target.closest && e.target.closest("a")
    if (!a) return
    e.preventDefault()
    if (a.dataset.issue) return setChosen(a.dataset.issue)
    const to = a.getAttribute("href") || ""
    if (/^https?:/i.test(to)) return window.open(to, "_blank", "noopener")
    heim.open(to)
  }

  if (!list) return null
  if (!list.length) return html`<p class="muted">${t("none")}</p>`
  const known = new Set(list.map((i) => i.issue))
  return html`<main class="paperclip">
    <${List}
      label=${t("count", { n: list.length })}
      value=${chosen}
      onChoose=${setChosen}
      groups=${grouped(list).map(([id, items]) => ({
        id,
        label: t(id),
        items: items.map((i) => ({ id: i.issue, lead: i.issue, title: i.title, meta: `${i.agent} · ${when(i.updated, hello.language)}` })),
      }))}
    />
    <article class="talk" onClick=${onClick}>
      ${chosen && doc
        ? html`<div class="talk-head">${(() => {
              const i = list.find((x) => x.issue === chosen)
              return i && html`<${Badge}>${t(`status.${i.status}`)}<//>`
            })()}</div>
            <div class="prose" ref=${body} dangerouslySetInnerHTML=${{ __html: linkIssues(renderDoc(doc, hello.language), known, chosen) }} />`
        : html`<p class="muted">${t("pick")}</p>`}
    </article>
  </main>`
}

if (globalThis.heimPort) mount(Paperclip)
