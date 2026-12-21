// The impact map as the app reads it (open-glass story 8.4 AC3): `impact-map.yaml`, Saga's format, read into the map it
// draws, laid out in the earlier Trigger Map's columns, and each part's state. The same rules as the glass's own view
// (open-glass web/src/data/views.ts, stories 3.12 and 3.22), so the app draws what the view drew; test/impact-map-app.test.ts
// holds the two to the same answers until the view leaves the glass (AC4). No words here: what needs them takes `t`.
import { parse } from "../_runtime/yaml.js"

const isRecord = (v) => !!v && typeof v === "object" && !Array.isArray(v)
const str = (v) => (typeof v === "string" && v.trim() ? v.trim() : typeof v === "number" ? String(v) : undefined)
const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : typeof v === "string" && /^\s*\d+(\.\d+)?\s*$/.test(v) ? Number(v) : undefined)
const list = (v) => (Array.isArray(v) ? v : [])

/** A force's score tiles: frequency, intensity and fit. */
export const TILES = ["f", "i", "fit"]

/** A value not filled yet: `[needed]` or `[needed: what is missing]`, also in backticks (3.22 AC3). */
export const isNeeded = (v) => !!v && /^`?\[needed\b[^\]]*\]`?$/i.test(v.trim())
/** What a `[needed: …]` value says is missing; empty when it says nothing. */
export const neededWhat = (v) =>
  v
    .trim()
    .replace(/^`?\[needed:?\s*/i, "")
    .replace(/\]`?$/, "")
    .trim()
    // The template names the workshop first ("workshop 1, the main outcome"); the place's label already says it.
    .replace(/^workshop \d+,\s*/i, "")

export const firstName = (name) => name.split(/\s+/)[0] ?? name

export const samePart = (a, b) => !!a && !!b && JSON.stringify(a) === JSON.stringify(b)
/** A part as a key. */
export const partKey = (part) => JSON.stringify(part)

/** The workshop that fills a place: the goals in the first, each persona in one of its own after it. */
export const workshopOf = (part) => (part.kind === "goal" ? 1 : part.kind === "persona" || part.kind === "force" ? part.i + 2 : undefined)

/** The sizes the map is laid out in, at scale 1, as `svg_map`'s columns; the app scales the whole. */
export const MAP = {
  head: 64,
  goal: { x: 0, w: 380, h: 130, gap: 24 },
  product: { x: 500, w: 520, h: 130 },
  persona: { x: 1140, w: 340, h: 150 },
  // A force is a row in its direction's bubble: `pad` inside the bubble's frame, `gap` between the two bubbles.
  force: { x: 1600, w: 340, h: 52, pad: 6, gap: 12 },
  groupGap: 40,
}

/** Three toward and three away per persona on the map when the yaml does not say. */
export const FORCES_PER_DIRECTION = 3

/** A score of 13 or more out of 15 is high. */
export const HIGH_SCORE = 13

/** `impact-map.yaml` as the map; undefined when it is not one. A map holding only `[needed …]` places is still a map. */
export function parseImpactMap(text) {
  if (text === undefined) return undefined
  let data
  try {
    data = parse(text)
  } catch {
    return undefined
  }
  if (!isRecord(data) || !("goals" in data || "personas" in data || "product" in data)) return undefined
  const product = isRecord(data.product) ? data.product : {}
  const goals = list(data.goals)
    .filter(isRecord)
    .map((g, i) => ({
      id: str(g.id) ?? `G${i + 1}`,
      name: str(g.name) ?? str(g.id) ?? `G${i + 1}`,
      why: str(g.why),
      objectives: list(g.objectives).flatMap((o) => {
        const objective = isRecord(o) ? str(o.objective) : str(o)
        if (!objective) return []
        return [isRecord(o) ? { objective, target: str(o.target), short: str(o.short) } : { objective, plain: true }]
      }),
    }))
  // A persona or force with no id gets the one the template gives it by its place: P1, P2, and F1, F2 over the whole map.
  let forceNo = 0
  const personas = list(data.personas)
    .filter(isRecord)
    .map((p, pi) => {
      const usage = isRecord(p.usage) ? p.usage : {}
      return {
        id: str(p.id) ?? `P${pi + 1}`,
        name: str(p.name) ?? "",
        priority: str(p.priority),
        priorityNote: str(p.priority_note),
        oneLine: str(p.one_line),
        statusNote: str(p.status_note),
        who: str(p.who),
        psychology: str(p.psychology),
        internalState: str(p.internal_state),
        usage: { discovery: str(usage.discovery), arrival: str(usage.arrival), behaviour: str(usage.behaviour), decision: str(usage.decision) },
        goals: list(p.goals).map(str).filter(Boolean),
        goalLinks: Object.entries(isRecord(p.goal_links) ? p.goal_links : {}).flatMap(([id, v]) => {
          const text = str(v)
          return text ? [[id, text]] : []
        }),
        forces: list(p.forces)
          .filter(isRecord)
          .map((f) => {
            const [fq, ii, fit] = [num(f.f), num(f.i), num(f.fit)]
            const asked = TILES.filter((k) => isNeeded(str(f[k])))
            const scored = (fq !== undefined || ii !== undefined || fit !== undefined) && !asked.length
            const values = { f: fq, i: ii, fit }
            forceNo++
            return {
              id: str(f.id) ?? `F${forceNo}`,
              dir: ["-", "−", "negative"].includes(str(f.dir) ?? "") ? "-" : "+",
              name: str(f.name) ?? "",
              what: str(f.what),
              why: str(f.why),
              when: str(f.when),
              f: fq,
              i: ii,
              fit,
              total: scored ? (fq ?? 0) + (ii ?? 0) + (fit ?? 0) : undefined,
              proposed: list(f.proposed)
                .map(str)
                .filter((k) => TILES.includes(k) && values[k] !== undefined),
              asked,
            }
          }),
        sources: str(p.sources),
      }
    })
  const perDir = num(isRecord(data.map) ? data.map.forces_per_direction : undefined)
  return {
    product: str(product.name) ?? str(data.project) ?? "",
    line: str(product.line),
    vision: str(data.vision),
    status: str(data.status_note) ?? str(data.status),
    draft: str(data.status)?.toLowerCase() === "draft",
    goals,
    personas,
    forcesPerDirection: perDir === undefined ? FORCES_PER_DIRECTION : Math.max(0, Math.floor(perDir)),
    keyRead: str(data.key_read),
    points: list(data.points).map(str).filter(Boolean),
    scoresNote: str(data.scores_note),
  }
}

/** A persona's forces the map shows: the strongest `n` toward, then the strongest `n` away from, by score. */
export function topForces(p, n) {
  const out = []
  for (const dir of ["+", "-"]) {
    const fs = p.forces.map((f, k) => ({ f, k })).filter(({ f }) => f.dir === dir)
    fs.sort((a, b) => (b.f.total ?? 0) - (a.f.total ?? 0))
    out.push(...fs.slice(0, n).map(({ k }) => k))
  }
  return out
}

/** The forces a persona has on the map: its strongest per direction, or all of them while its workshop runs (`expand`). */
export const shownForces = (map, i, expand) => topForces(map.personas[i], i === expand ? Infinity : map.forcesPerDirection)

/**
 * The map from left to right: the business goals, the solution, the target groups in the yaml's order each beside its
 * strongest forces, and the forces; the goals and the solution centred on the height. Lines run goal → solution → persona
 * → force. A persona's forces are rows in two bubbles, toward then away, and the persona stands as tall as their stack.
 */
export function layoutImpactMap(map, expand) {
  const { head, goal, product, persona, force, groupGap } = MAP
  const groups = []
  const bubbles = []
  let y = head
  map.personas.forEach((p, i) => {
    const start = y
    const shown = shownForces(map, i, expand)
    const fbs = []
    for (const dir of ["+", "-"]) {
      const rows = shown.filter((f) => p.forces[f].dir === dir)
      if (!rows.length) continue
      if (fbs.length) y += force.gap
      const h = rows.length * force.h + 2 * force.pad
      bubbles.push({ i, dir, x: force.x, y, w: force.w, h })
      rows.forEach((f, k) => fbs.push({ part: { kind: "force", i, f }, x: force.x, y: y + force.pad + k * force.h, w: force.w, h: force.h }))
      y += h
    }
    const end = fbs.length ? y : start
    const pb = { part: { kind: "persona", i }, x: persona.x, y: start, w: persona.w, h: Math.max(persona.h, end - start) }
    groups.push({ pb, fbs, dirs: fbs.map((b) => p.forces[b.part.f].dir) })
    y = Math.max(end, pb.y + pb.h) + groupGap
  })
  const personasEnd = map.personas.length ? y - groupGap : head
  const goalsH = map.goals.length ? map.goals.length * goal.h + (map.goals.length - 1) * goal.gap : 0
  const height = Math.max(personasEnd, head + goalsH, head + product.h)
  const mid = (head + height) / 2

  const gBoxes = map.goals.map((_, i) => ({ part: { kind: "goal", i }, x: goal.x, y: mid - goalsH / 2 + i * (goal.h + goal.gap), w: goal.w, h: goal.h }))
  const pBox = { part: { kind: "product" }, x: product.x, y: mid - product.h / 2, w: product.w, h: product.h }
  const boxes = [...gBoxes, pBox]
  const edges = gBoxes.map((from) => ({ from, to: pBox }))
  for (const { pb, fbs, dirs } of groups) {
    boxes.push(pb, ...fbs)
    edges.push({ from: pBox, to: pb }, ...fbs.map((to, k) => ({ from: pb, to, dir: dirs[k] })))
  }
  return {
    width: force.x + force.w,
    height,
    columns: [
      { kind: "goals", x: goal.x, w: goal.w },
      { kind: "product", x: product.x, w: product.w },
      { kind: "personas", x: persona.x, w: persona.w },
      { kind: "forces", x: force.x, w: force.w },
    ],
    boxes,
    bubbles,
    edges,
  }
}

/** The map's area, height over width: 16:9, growing taller with the target groups once the map needs more. */
export const mapAreaRatio = (layout) => Math.max(9 / 16, (layout.height + MAP.head) / layout.width)

/** Every force of the map by score, highest first; unscored ones last. */
export function forcesByScore(map) {
  const all = map.personas.flatMap((p, i) => p.forces.map((force, f) => ({ i, f, force })))
  return all.sort((a, b) => (b.force.total ?? -1) - (a.force.total ?? -1))
}

// ---------- The cards' states (3.22 AC11): place, open or written from the yaml ----------

/** A part still a place: its name not written yet. The solution's place is only its line, since its name is the project's. */
export function isPlace(map, part) {
  const unwritten = (v) => !v || isNeeded(v)
  if (part.kind === "goal") return unwritten(map.goals[part.i].name)
  if (part.kind === "persona") return unwritten(map.personas[part.i].name)
  if (part.kind === "force") return unwritten(map.personas[part.i].forces[part.f].name)
  return isNeeded(map.line)
}

const nameOf = (map, part) =>
  part.kind === "goal" ? map.goals[part.i].name : part.kind === "persona" ? map.personas[part.i].name : part.kind === "force" ? map.personas[part.i].forces[part.f].name : map.line

/** A part's own fields besides its name, as its card shows them. */
function fieldsOf(map, part) {
  if (part.kind === "goal") {
    const g = map.goals[part.i]
    return [g.why, ...g.objectives.flatMap((o) => [o.objective, o.target])]
  }
  if (part.kind === "persona") {
    const p = map.personas[part.i]
    return [p.priorityNote, p.oneLine, p.who, p.psychology, p.internalState, p.usage.discovery, p.usage.arrival, p.usage.behaviour, p.usage.decision, ...p.goalLinks.map(([, v]) => v), p.sources]
  }
  if (part.kind === "force") {
    const f = map.personas[part.i].forces[part.f]
    return [f.what, f.why, f.when, ...f.asked.map(() => "[needed]")]
  }
  return [map.vision]
}

/** `◌ n open`: the part's own fields still `[needed]`, besides its name. */
export const openCount = (map, part) => fieldsOf(map, part).filter(isNeeded).length

/** "place", "open" or "written". */
export const partState = (map, part) => (isPlace(map, part) ? "place" : openCount(map, part) > 0 ? "open" : "written")

const capital = (s) => s.charAt(0).toUpperCase() + s.slice(1)

/** What a place's card lists as needed: the template's own words, its name first. */
export function neededList(map, part) {
  const words = [nameOf(map, part), ...fieldsOf(map, part)].filter(isNeeded).map(neededWhat).filter(Boolean).map(capital)
  return [...new Set(words)]
}

/** The parts bound to the chosen one, which are lit: a goal's personas, a persona's goals and its forces on the map, a force's persona. */
export function boundTo(map, part, expand) {
  if (!part) return []
  if (part.kind === "goal") {
    const id = map.goals[part.i].id
    return map.personas.flatMap((p, i) => (p.goals.includes(id) ? [{ kind: "persona", i }] : []))
  }
  if (part.kind === "persona") {
    const p = map.personas[part.i]
    const goals = p.goals.map((id) => map.goals.findIndex((g) => g.id === id)).filter((g) => g >= 0)
    return [...goals.map((i) => ({ kind: "goal", i })), ...shownForces(map, part.i, expand).map((f) => ({ kind: "force", i: part.i, f }))]
  }
  if (part.kind === "force") return [{ kind: "persona", i: part.i }]
  return []
}

/** The bold lead of a persona's `status_note` (`**Hypotheses.**`), as its tag while the map is a draft. */
export function hypothesesTag(map, p) {
  if (!map.draft) return undefined
  const lead = p.statusNote?.match(/^\*\*(.+?)\*\*/)?.[1]
  return lead?.replace(/[.:;,]\s*$/, "").trim() || undefined
}

/** Toward or away from, in words. */
export const dirWord = (dir, t) => (dir === "+" ? t("toward") : t("away"))

/** A place's label: G1 · workshop 1, Persona 2 · workshop 3, Toward, Away from. */
export function placeLabel(map, part, t) {
  if (part.kind === "force") return dirWord(map.personas[part.i].forces[part.f].dir, t)
  const place = part.kind === "goal" ? map.goals[part.i].id : part.kind === "persona" ? t("placePersona", { n: part.i + 1 }) : t("colProduct")
  return t("placeIn", { place, n: workshopOf(part) ?? 1 })
}

// ---------- The walk (3.22 AC4 and AC13) ----------

/** The path through the map, in reading order: the goals, the solution, then each persona followed by its forces on the map. */
export const mapPath = (map, expand) => [
  ...map.goals.map((_, i) => ({ kind: "goal", i })),
  { kind: "product" },
  ...map.personas.flatMap((_, i) => [{ kind: "persona", i }, ...shownForces(map, i, expand).map((f) => ({ kind: "force", i, f }))]),
]

/** Where a part stands on the path; a force not on the map stands at its persona; -1 for the whole map. */
export function placeOf(path, part) {
  if (!part) return -1
  const at = path.findIndex((p) => samePart(p, part))
  return at >= 0 || part.kind !== "force" ? at : path.findIndex((p) => samePart(p, { kind: "persona", i: part.i }))
}

/** One step along the path: from the whole map to the first part (or the last, going back), and past either end back to the whole map. */
export function stepPath(path, part, step) {
  if (!path.length) return null
  const at = placeOf(path, part)
  if (at < 0) return step > 0 ? path[0] : path[path.length - 1]
  return path[at + step] ?? null
}

const dirSign = (dir) => (dir === "+" ? "+" : "−")

/** A stop's name in the walk: G2 Smarter agents, HeimAI, Vera Verksamhetsledare, + Momentum; a place by its place. */
export function stopName(map, part, t) {
  const place = isPlace(map, part)
  if (part.kind === "goal") return place ? map.goals[part.i].id : `${map.goals[part.i].id} ${map.goals[part.i].name}`
  if (part.kind === "product") return map.product
  const persona = isPlace(map, { kind: "persona", i: part.i }) ? t("placePersona", { n: part.i + 1 }) : map.personas[part.i].name
  if (part.kind === "persona") return persona
  const f = map.personas[part.i].forces[part.f]
  return place ? `${dirSign(f.dir)} ${t("forcePlaceStop", { persona, dir: dirWord(f.dir, t).toLowerCase() })}` : `${dirSign(f.dir)} ${f.name}`
}

/** Where a stop's card stands in the map's area, in the middle; wider for a persona's or a force's, for the forces at its edge. */
export function stopSlide(w, h, edge) {
  const narrow = w < 640
  const m = narrow ? 8 : 24
  const sw = narrow ? w - 2 * m : Math.min(edge ? 1040 : 720, Math.round(w * (edge ? 0.78 : 0.6)))
  return { x: Math.round((w - sw) / 2), y: m, w: sw, h: Math.max(0, h - 2 * m) }
}

/** A stop with the persona's forces at its card's edge: the persona and each of its forces. */
export const hasForceEdge = (part) => part.kind === "persona" || part.kind === "force"

// ---------- The tabs under the map (3.22 AC13) ----------

/** The first persona still a place, whose tab stands for all the personas to come; undefined once every one is written. */
export const personaToAdd = (map) => {
  const i = map.personas.findIndex((_, k) => isPlace(map, { kind: "persona", i: k }))
  return i < 0 ? undefined : i
}

/** Every tab, in order: Goals, Solution, the written personas' and the first to come, then + Add a persona while any is to come. */
export function mapTabs(map) {
  const next = personaToAdd(map)
  const personas = map.personas.flatMap((_, i) => (i === next || !isPlace(map, { kind: "persona", i }) ? [`persona-${i}`] : []))
  return ["goals", "solution", ...personas, ...(next === undefined ? [] : ["add"])]
}

/** The tab a part belongs to: a goal on Goals, a persona and its forces on the persona's tab; one still to come on the one Persona tab. */
export function stopTab(map, part) {
  if (part.kind === "goal") return "goals"
  if (part.kind === "product") return "solution"
  const place = isPlace(map, { kind: "persona", i: part.i }) ? personaToAdd(map) : undefined
  return `persona-${place ?? part.i}`
}

/** The stop a tab opens: the first goal, the solution, the persona; + Add a persona none. */
export function tabStop(map, tab) {
  if (tab === "goals") return map.goals.length ? { kind: "goal", i: 0 } : null
  if (tab === "solution") return { kind: "product" }
  if (tab === "add") return null
  const i = Number(tab.slice("persona-".length))
  return map.personas[i] ? { kind: "persona", i } : null
}

// ---------- The map built in the workshops (3.22 AC12) ----------

/** Every part in reading order, each persona with all its forces, whether the map shows them or not. */
export function allParts(map) {
  return [
    ...map.goals.map((_, i) => ({ kind: "goal", i })),
    { kind: "product" },
    ...map.personas.flatMap((p, i) => [{ kind: "persona", i }, ...p.forces.map((_, f) => ({ kind: "force", i, f }))]),
  ]
}

/** Every value of a part still `[needed]`, its name (the solution: its line) included. */
export const neededCount = (map, part) => {
  const name = nameOf(map, part)
  const unnamed = part.kind === "product" ? isNeeded(name) : !name || isNeeded(name)
  return openCount(map, part) + (unnamed ? 1 : 0)
}

const isOpen = (map, part) => neededCount(map, part) > 0

/** "fresh" while every part is a place, "done" when no part holds anything `[needed]`, else "under-way". */
export function mapStage(map) {
  const parts = allParts(map)
  if (!parts.some((p) => isOpen(map, p))) return "done"
  return parts.every((p) => isPlace(map, p)) ? "fresh" : "under-way"
}

const workshopNo = (part) => workshopOf(part) ?? 1

/**
 * The workshop that runs now: the one of the first open place; null when the map is done. `frame` is the parts its zoom
 * frames: the goals and the solution in the first; in a persona's, the goals and the target groups while the persona is
 * still a place (the people are being named), then the persona with all its forces.
 */
export function currentWorkshop(map) {
  const first = allParts(map).find((p) => isOpen(map, p))
  if (!first) return null
  const n = workshopNo(first)
  const parts = allParts(map).filter((p) => workshopNo(p) === n)
  const open = parts.reduce((s, p) => s + neededCount(map, p), 0)
  const of = 1 + map.personas.length
  if (n === 1) return { n, of, open, frame: parts }
  const i = n - 2
  const frame = isPlace(map, { kind: "persona", i })
    ? [...map.goals.map((_, g) => ({ kind: "goal", i: g })), ...map.personas.map((_, k) => ({ kind: "persona", i: k }))]
    : parts
  return { n, of, persona: i, open, frame }
}

/** What the workshop works on, which its zoom puts in the middle: the goals' workshop its frame, a persona's the target groups or the persona's forces. */
export function workingParts(map, w) {
  if (w.persona === undefined) return w.frame
  if (isPlace(map, { kind: "persona", i: w.persona })) return map.personas.map((_, i) => ({ kind: "persona", i }))
  return w.frame.filter((p) => p.kind !== "goal" && p.kind !== "product")
}

const bounds = (rs) => ({
  x0: Math.min(...rs.map((r) => r.x)),
  y0: Math.min(...rs.map((r) => r.y)),
  x1: Math.max(...rs.map((r) => r.x + r.w)),
  y1: Math.max(...rs.map((r) => r.y + r.h)),
})

/**
 * The part of the map the workshop's camera fits (3.22 AC13): centred on the working material in width and height, wide
 * enough on both sides to hold the frame, so what it builds on stands at the left and what comes after at the right.
 */
export function centredFrame(frame, work) {
  if (!work.length) return bounds(frame)
  const w = bounds(work)
  const all = bounds([...frame, ...work])
  const cx = (w.x0 + w.x1) / 2
  const half = Math.max(cx - all.x0, all.x1 - cx)
  return { x0: cx - half, y0: w.y0, x1: cx + half, y1: w.y1 }
}

/** A column with nothing open gets ✓ before its heading. */
export function columnDone(map, column) {
  const kind = column === "goals" ? "goal" : column === "product" ? "product" : column === "personas" ? "persona" : "force"
  const parts = allParts(map).filter((p) => p.kind === kind)
  return parts.length > 0 && !parts.some((p) => isOpen(map, p))
}

/** The highest-scored written force of any direction and any persona; on a tie, the persona first in the yaml, then its force first. */
export function buildFirst(map) {
  let best
  map.personas.forEach((p, i) =>
    p.forces.forEach((force, f) => {
      if (force.total === undefined || !force.name || isNeeded(force.name)) return
      if (!best || force.total > best.force.total) best = { i, f, force }
    }),
  )
  return best
}
