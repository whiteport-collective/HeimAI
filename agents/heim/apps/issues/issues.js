// The issues app (issue #113, decision 66: GitHub's issues are the development plan): the Heim repo's open issues, asked of
// the glass with `issues` (open-glass shared/app-protocol.ts), the parents with their sub-issues under them, then the issues
// with no parent; filter chips by label; a click opens the issue on GitHub in a new tab. Read only. Drawn with the kit's
// parts (decision 64): List, Tabs, Card.
import { fitHeight, heim, html, mount, translate, useEffect, useState } from "../_runtime/heim-app.js"
import { Card, List, Tabs } from "../_runtime/heim-parts.js"
import words from "./lang.js"

/** "All" among the chips. */
export const ALL = "*"

/** Every label the issues carry, in the alphabet's order. */
export const labelsOf = (issues) => [...new Set(issues.flatMap((i) => i.labels))].sort((a, b) => a.localeCompare(b))

/**
 * The issues as rows: each parent (a Feature, or an issue with sub-issues in the list) with its sub-issues under it, at any
 * depth, then the issues with no parent in the list. With a `label` other than ALL, a row stays when it has the label or
 * its parent's row stays for it; a parent stays when it or anything under it has the label.
 * Returns { parents: [[row, ...]], loose: [row] }, each row { issue, depth }: parents newest first, sub-issues in GitHub's
 * order, the loose newest first.
 */
export function grouped(issues, label = ALL) {
  const by = new Map(issues.map((i) => [i.number, i]))
  // The parent in the list: GitHub's `parent`, else the issue whose sub-issues name it.
  const parentOf = new Map()
  for (const i of issues) if (i.parent && by.has(i.parent)) parentOf.set(i.number, i.parent)
  for (const p of issues) for (const n of p.subIssues || []) if (by.has(n) && !parentOf.has(n) && n !== p.number) parentOf.set(n, p.number)
  const children = (p) => {
    const named = (p.subIssues || []).filter((n) => parentOf.get(n) === p.number)
    const others = issues.filter((i) => parentOf.get(i.number) === p.number && !named.includes(i.number)).map((i) => i.number)
    return [...named, ...others].map((n) => by.get(n))
  }
  const has = (i) => label === ALL || i.labels.includes(label)
  const anyUnder = (i, seen = new Set()) => !seen.has(i.number) && (seen.add(i.number), children(i).some((c) => has(c) || anyUnder(c, seen)))
  const rows = (i, depth, kept, seen) => {
    if (seen.has(i.number)) return []
    seen.add(i.number)
    const keep = kept || has(i)
    const below = children(i).flatMap((c) => rows(c, depth + 1, keep, seen))
    return keep || below.length ? [{ issue: i, depth }, ...below] : []
  }
  const top = issues.filter((i) => !parentOf.has(i.number)).sort((a, b) => b.number - a.number)
  const isParent = (i) => i.type === "Feature" || children(i).length > 0
  const parents = top.filter(isParent).filter((p) => has(p) || anyUnder(p)).map((p) => rows(p, 0, false, new Set()))
  const loose = top.filter((i) => !isParent(i) && has(i)).map((i) => ({ issue: i, depth: 0 }))
  return { parents, loose }
}

/** One row as the kit's List draws it: its number, title, labels, type and state. */
export const itemOf = ({ issue, depth }, t) => ({
  id: issue.number,
  lead: `#${issue.number}`,
  title: issue.title,
  meta: issue.labels.join(" · "),
  badges: issue.type ? [t(`type.${issue.type}`)] : [],
  status: t(`state.${issue.state}`),
  ...(depth > 0 && { sub: true }),
})

/** The page, from what the glass answered: `got` is null while it reads, { issues, repo } or { code } when it refused. */
export function IssuesPage({ got, t, label, onLabel, onOpen }) {
  const head = html`<div><h1>${t("title")}</h1>${got && got.repo && html`<p class="muted meta">${got.repo} · ${t("count", { n: got.issues.length })}</p>`}</div>`
  if (!got) return html`<main class="stack page">${head}<p class="muted" role="status">${t("loading")}</p></main>`
  if (got.code)
    return html`<main class="stack page">${head}<div class="cards">
      <${Card} icon="message" title=${t(got.code === "no-access" ? "noAccess.title" : "failed.title")} text=${t(got.code === "no-access" ? "noAccess" : "failed")} />
    </div></main>`
  const labels = labelsOf(got.issues)
  const shown = labels.includes(label) ? label : ALL
  const { parents, loose } = grouped(got.issues, shown)
  const byNumber = new Map(got.issues.map((i) => [i.number, i]))
  return html`<main class="stack page issues">
    ${head}
    ${labels.length > 0 && html`<${Tabs} tabs=${[{ id: ALL, label: t("all") }, ...labels.map((l) => ({ id: l, label: l }))]} value=${shown} onChange=${onLabel} />`}
    <${List}
      label=${t("title")}
      empty=${t(got.issues.length ? "noneWithLabel" : "none")}
      onChoose=${(n) => onOpen(byNumber.get(n))}
      groups=${[
        // One group, so its heading counts what is under it; the sub-issues' line at their left holds each parent's together.
        { id: "parents", label: t("parents"), items: parents.flat().map((r) => itemOf(r, t)) },
        { id: "loose", label: t("loose"), items: loose.map((r) => itemOf(r, t)) },
      ]}
    />
  </main>`
}

function Issues({ hello, changed }) {
  const t = translate(words, hello.language)
  const [got, setGot] = useState(null)
  const [label, setLabel] = useState(ALL)
  useEffect(() => {
    heim.issues("open").then(
      (a) => setGot({ repo: a.repo, issues: a.issues }),
      (e) => setGot({ code: e.code === "no-access" ? "no-access" : "failed" }),
    )
  }, [changed])
  useEffect(() => fitHeight(), [])
  // A new tab on GitHub; the frame's sandbox lets the tab leave it.
  const onOpen = (issue) => issue && window.open(issue.url, "_blank", "noopener")
  return html`<${IssuesPage} got=${got} t=${t} label=${label} onLabel=${setLabel} onOpen=${onOpen} />`
}

if (globalThis.heimPort) mount(Issues)
