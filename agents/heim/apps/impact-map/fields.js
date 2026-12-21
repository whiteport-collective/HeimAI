// A value of the map written back in place (open-glass story 3.22 AC12, in the app by 8.4 AC3): one field of
// `impact-map.yaml` as the person typed it, the comments, quotes, flow maps and line ends of the rest byte for byte, so the
// commit shows only what changed and Saga's file keeps its form. The result is read again and must hold exactly the
// change, or nothing is written. The glass's own web/src/lib/yaml-field.ts, which test/impact-map-app.test.ts holds this to.
import { parseDocument } from "../_runtime/yaml.js"

const BARE = /^[a-z][a-z0-9_]*$/

/** A value as yaml: a number plain, a string double-quoted (JSON's escapes are yaml's), a list in flow form. */
export function yamlText(v) {
  if (typeof v === "number") return String(v)
  if (Array.isArray(v)) return `[${v.map((x) => (BARE.test(x) ? x : JSON.stringify(x))).join(", ")}]`
  return JSON.stringify(v)
}

const docOf = (text) => {
  const doc = parseDocument(text)
  return doc.errors.length ? null : doc
}
// The bundled parser keeps its node classes to itself: a collection has `items`, a map's are pairs with a key.
const isCollection = (n) => !!n && Array.isArray(n.items)
const isMap = (n) => isCollection(n) && !Array.isArray(n.toJSON())
const isNode = (n) => !!n && typeof n === "object" && (isCollection(n) || "value" in n)

/** The value at a path, as plain data; undefined when the file or the path does not hold one. */
export function yamlField(text, path) {
  const doc = docOf(text)
  if (!doc) return undefined
  const v = doc.getIn(path)
  return v && typeof v === "object" && "toJSON" in v ? v.toJSON() : v
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

function setIn(data, path, value) {
  let at = data
  for (const k of path.slice(0, -1)) {
    if (!at || typeof at !== "object") return false
    at = at[k]
  }
  if (!at || typeof at !== "object") return false
  at[path[path.length - 1]] = value
  return true
}

/** One edit as the new text, or null when the path cannot be written in place. */
function splice(text, edit) {
  const doc = docOf(text)
  if (!doc) return null
  const node = doc.getIn(edit.path, true)
  const out = yamlText(edit.value)
  if (isNode(node) && node.range) {
    const [start, end] = node.range
    return text.slice(0, start) + out + text.slice(end)
  }
  // A key the file does not have yet: added to its map, in the map's own form.
  const key = edit.path[edit.path.length - 1]
  const parent = doc.getIn(edit.path.slice(0, -1), true)
  if (typeof key !== "string" || !BARE.test(key) || !isMap(parent) || !parent.range) return null
  const [start, end] = parent.range
  if (parent.flow) {
    const close = text.lastIndexOf("}", end)
    if (close < start) return null
    let at = close
    while (at > start && /[ \t]/.test(text[at - 1])) at--
    return text.slice(0, at) + `${parent.items.length ? ", " : ""}${key}: ${out}` + text.slice(at)
  }
  const first = parent.items[0]?.key
  if (!first?.range) return null
  const indent = first.range[0] - (text.lastIndexOf("\n", first.range[0] - 1) + 1)
  let last = end
  while (last > start && /\s/.test(text[last - 1])) last--
  let at = text.indexOf("\n", last)
  if (at < 0) at = text.length
  const eol = text.includes("\r\n") ? "\r\n" : "\n"
  if (eol === "\r\n" && text[at - 1] === "\r") at--
  return text.slice(0, at) + `${eol}${" ".repeat(indent)}${key}: ${out}` + text.slice(at)
}

/** The file with each edit `{ path, value }` written into it, in order; null when one cannot be written exactly. */
export function setYamlFields(text, edits) {
  const before = docOf(text)
  if (!before) return null
  const want = before.toJS()
  let next = text
  for (const e of edits) {
    if (!setIn(want, e.path, e.value)) return null
    const out = splice(next, e)
    if (out === null) return null
    next = out
  }
  const after = docOf(next)
  return after && same(after.toJS(), want) ? next : null
}

// ---------- Where a value lives in the yaml ----------

const PERSONA_KEY = { name: "name", priorityNote: "priority_note", oneLine: "one_line", who: "who", psychology: "psychology", internalState: "internal_state", sources: "sources" }

/** A value of a card the person may change in place: its path in the yaml. */
export const fieldPath = {
  vision: () => ["vision"],
  line: () => ["product", "line"],
  goal: (i, key) => ["goals", i, key],
  objective: (map, i, k, key) => (map.goals[i].objectives[k].plain && key === "objective" ? ["goals", i, "objectives", k] : ["goals", i, "objectives", k, key]),
  persona: (i, key) => ["personas", i, PERSONA_KEY[key]],
  usage: (i, key) => ["personas", i, "usage", key],
  goalLink: (i, id) => ["personas", i, "goal_links", id],
  force: (i, f, key) => ["personas", i, "forces", f, key],
}

/** The edit that follows a tile the person changed: the tile leaves Saga's proposal, as the file holds it now. */
export const leaveProposal = (i, f, tile) => (now) => {
  const path = fieldPath.force(i, f, "proposed")
  const list = yamlField(now, path)
  return Array.isArray(list) && list.includes(tile) ? [{ path, value: list.filter((k) => k !== tile).map(String) }] : []
}

/**
 * Saga's template as the map a Heim without one begins from (story 8.4 AC3b): its `{{project}}` and `{{person}}` the Heim's
 * name, `{{date}}` the day, so the first workshop's answer is written into the template as the first workshop copies it.
 */
export const fromTemplate = (template, heim, date) => template.replaceAll("{{project}}", heim).replaceAll("{{person}}", heim).replaceAll("{{date}}", date)
