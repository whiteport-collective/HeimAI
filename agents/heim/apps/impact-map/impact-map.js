// The impact map app (open-glass story 8.4 AC3): the glass's impact map view (stories 3.12 and 3.22) moved into an app,
// drawn from its folder's `impact-map.yaml` on the runtime and the kit (decision 64). The map first in its 16:9 area: the
// columns' headings with their symbols, the goals, the solution, the personas and their forces in a green and a red bubble,
// each card in its state (a place, open, written). A click on a part, or the arrows, opens its card in the area with the
// parts bound to it lit and the rest dimmed, and its tab under the map. Under the area the heading, the promise and the
// map's tabs: Goals, Solution (with what the map says as a whole), one per persona, + Add a persona while any is to come.
// `summary: true` in the folder's heimapp.yaml adds the summary under the tabs (3.22 AC6), as a view.yaml's `summary:` did.
// While a workshop runs, the map zooms to its working material under the workshop's pill (3.22 AC12); a value clicked in a
// card is written back to the yaml through the glass's `save` (3.22 AC12). A folder with no map yet draws Saga's template,
// what the map will hold and how its first workshop starts, and the first answer written makes the map (8.4 AC3b).
import { ask, createContext, fitHeight, heim, html, mount, translate, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from "../_runtime/heim-app.js"
import { renderInline } from "../_runtime/heim-doc.js"
import { Button, Tabs } from "../_runtime/heim-parts.js"
import { parse } from "../_runtime/yaml.js"
import { fieldPath, fromTemplate, leaveProposal, setYamlFields, yamlField } from "./fields.js"
import TEMPLATE from "./template.js"
import {
  boundTo,
  buildFirst,
  centredFrame,
  columnDone,
  currentWorkshop,
  dirWord,
  firstName,
  forcesByScore,
  hasForceEdge,
  HIGH_SCORE,
  hypothesesTag,
  isNeeded,
  isPlace,
  layoutImpactMap,
  mapAreaRatio,
  mapPath,
  mapStage,
  mapTabs,
  neededList,
  neededWhat,
  openCount,
  parseImpactMap,
  partKey,
  partState,
  personaToAdd,
  placeLabel,
  placeOf,
  samePart,
  shownForces,
  stepPath,
  stopName,
  stopSlide,
  stopTab,
  tabStop,
  workingParts,
  workshopOf,
} from "./map.js"
import words from "./lang.js"

const MAP_FILE = "impact-map.yaml"
const SETTINGS = "heimapp.yaml"
/** This app's version, as its app.md has it: the address a folder it begins names in its heimapp.yaml. */
const VERSION = "0.2.0"
/** How long the save note stays. */
const SAVED_MS = 2000
/** The navigation's band at the area's foot. */
const NAV_H = 56
/** From this width the foot names the stops. */
const NAMED_W = 480

// Lucide's symbols, as the view drew them.
const svg = (body, cls = "") => html`<svg class=${`im-icon ${cls}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" dangerouslySetInnerHTML=${{ __html: body }} />`
const ICON = {
  star: '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/>',
  briefcase: '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>',
  user: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  circlePlus: '<circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/>',
  circleMinus: '<circle cx="12" cy="12" r="10"/><path d="M8 12h8"/>',
  plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
  minus: '<path d="M5 12h14"/>',
  left: '<path d="m15 18-6-6 6-6"/>',
  right: '<path d="m9 18 6-6-6-6"/>',
  x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  arrow: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
  copy: '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
}

const today = () => {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`
}
const asText = (v) => (v === undefined || v === null ? "" : typeof v === "string" ? v : JSON.stringify(v))

/** The map's file as it is on the Heim's branch now, `null` when there is none; a glass that cannot say gives the one drawn. */
const latest = () =>
  ask("read", { path: MAP_FILE, latest: true }).then(
    (a) => ({ text: a.text, sha: a.sha }),
    (e) => {
      if (e.code === "missing") return null
      throw e
    },
  )

/**
 * The saving of one value (3.22 AC12): over the file as it is now, unless Saga wrote the same field since the person began
 * (`theirs`, shown beside theirs), and as one commit. The first value of a map not begun writes the template with it, and
 * a heimapp.yaml first where the folder has none, so the new folder stays this app's (story 8.2 AC9). `file` is a ref to
 * `{ text, settings }`, the map as drawn; `io` the glass's read of the file now and its save.
 */
export function mapSaver(file, setFile, io = { latest, save: heim.save }) {
  return async (base, edit, force = false, then) => {
    for (let round = 0; round < 2; round++) {
      let now
      try {
        now = await io.latest()
      } catch {
        return { ok: false, failed: true }
      }
      const text = now ? now.text : file.current.text
      const theirs = yamlField(text, edit.path)
      if (!force && asText(theirs) !== asText(yamlField(base, edit.path))) return { ok: false, theirs: asText(theirs) }
      const edits = [edit, ...(then?.(text) ?? [])]
      const next = setYamlFields(text, edits)
      if (next === null) return { ok: false, failed: true }
      if (next === text) return { ok: true }
      const where = edits.map((e) => e.path.join(".")).join(", ")
      try {
        if (!now && !file.current.settings) {
          await io.save(SETTINGS, `app: impact-map\nsource: github:whiteport-collective/HeimAI/agents/heim/apps/impact-map@impact-map-v${VERSION}\n`, { message: "the impact map begun: its folder is the impact map app's" })
          file.current = { ...file.current, settings: true }
        }
        const done = await io.save(MAP_FILE, next, { ...(now && { sha: now.sha }), message: now ? `${MAP_FILE} · ${where} changed in the card` : `${MAP_FILE} begun from the template · ${where}` })
        // The version written over is kept, so the glass's copy of it, read before the glass has the commit, is not drawn again.
        setFile({ ...file.current, text: next, sha: done.sha, fresh: false, replaced: [...(file.current.replaced ?? []), ...(now ? [now.sha] : [])] })
        return { ok: true }
      } catch (e) {
        // A commit landed between the read and the save: read again once.
        if (e.code !== "conflict") return { ok: false, failed: true }
      }
    }
    return { ok: false, failed: true }
  }
}

/** The folder's map and the app's settings, read again whenever the glass reports a change; Saga's template where there is no map yet. */
function ImpactMapApp({ hello, changed }) {
  const t = translate(words, hello.language)
  const [file, setFileState] = useState(null)
  const current = useRef(null)
  const setFile = (f) => {
    current.current = f
    setFileState(f)
  }
  useEffect(() => {
    let alive = true
    heim.tree().then(async (entries) => {
      const has = (p) => entries.some((e) => e.path === p)
      const [got, settings] = await Promise.all([has(MAP_FILE) ? ask("read", { path: MAP_FILE }).catch(() => undefined) : undefined, has(SETTINGS) ? heim.read(SETTINGS).catch(() => "") : ""])
      let own = {}
      try {
        own = parse(settings) || {}
      } catch {}
      if (!alive) return
      // What this app saved stays drawn until the glass has read the commit itself.
      const was = current.current
      if (was && !was.fresh && (!got || was.replaced?.includes(got.sha))) return
      const settled = { settings: has(SETTINGS) || !!was?.settings, summary: own.summary === true }
      setFile(got ? { ...settled, text: got.text, sha: got.sha, fresh: false } : { ...settled, text: fromTemplate(TEMPLATE, hello.heim || "", today()), fresh: true })
    })
    return () => {
      alive = false
    }
  }, [changed])
  useEffect(() => fitHeight(), [])
  const map = useMemo(() => (file ? parseImpactMap(file.text) : undefined), [file?.text])
  const edit = useMemo(() => (hello.write && file ? { save: mapSaver(current, setFile), text: file.text } : null), [hello.write, file?.text])
  if (!file) return null
  if (!map) return html`<p class="muted">${t("empty")}</p>`
  return html`<${MapPage} map=${map} t=${t} summary=${file.summary} edit=${edit} />`
}

/** What the person may change in place: null when they cannot write. `{ save, text }`, `text` the file as drawn. */
const EditContext = createContext(null)
/** The save note's trigger, for two seconds after a value is written. */
const SavedContext = createContext(() => {})

export function MapPage({ map, t, summary, edit = null }) {
  const [saved, setSaved] = useState(0)
  useEffect(() => {
    if (!saved) return
    const timer = setTimeout(() => setSaved(0), SAVED_MS)
    return () => clearTimeout(timer)
  }, [saved])
  return html`<${EditContext.Provider} value=${edit}><${SavedContext.Provider} value=${() => setSaved(Date.now())}>
    <${MapBody} map=${map} t=${t} summary=${summary} saved=${saved > 0} />
  <//><//>`
}

function MapBody({ map, t, summary, saved }) {
  const stage = mapStage(map)
  const workshop = useMemo(() => currentWorkshop(map), [map])
  // During a persona's workshop the map shows all its forces; when it is done they fold (3.22 AC12).
  const expand = workshop?.persona
  const layout = useMemo(() => layoutImpactMap(map, expand), [map, expand])
  const path = useMemo(() => mapPath(map, expand), [map, expand])
  const [focus, setFocus] = useState(null)
  // A done map opens on its done slide (3.22 AC13, screen 8); left for this visit once a part is opened or Escape is pressed.
  const [offSlide, setOffSlide] = useState(false)
  const slide = stage === "done" && !focus && !offSlide
  // A map under way opens zoomed to its workshop (3.22 AC12); Whole map or Escape leaves the zoom for this visit, nothing kept.
  const [whole, setWhole] = useState(false)
  const zoomed = stage === "under-way" && !whole && !focus && !!workshop
  const toWhole = () => {
    setWhole(true)
    setOffSlide(true)
    setFocus(null)
  }
  const [chosen, setChosen] = useState("goals")
  useEffect(() => void (focus && setChosen(stopTab(map, focus))), [map, focus])
  useEffect(() => void (slide && setChosen("goals")), [slide])
  const tab = focus ? stopTab(map, focus) : chosen
  const go = (part) => {
    if (part) setOffSlide(true)
    setFocus(part)
  }
  const onTab = (to) => {
    setChosen(to)
    if (focus && stopTab(map, focus) === to) return
    const stop = tabStop(map, to)
    if (stop) go(stop)
  }
  const now = useRef({ focus, slide, zoomed, toWhole })
  now.current = { focus, slide, zoomed, toWhole }
  /** One step along the walk; → from the last part of a done map opens the done slide again. */
  const step = (dir) => {
    const from = now.current.focus
    const next = stepPath(path, from, dir)
    if (next === null && dir > 0 && from && stage === "done") setOffSlide(false)
    if (next !== null) setOffSlide(true)
    setFocus(next)
  }

  // The arrows walk the path and Escape goes back to the whole map, while no text field has the keys.
  useEffect(() => {
    const onKey = (e) => {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return
      const el = document.activeElement
      if (el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName) || el.closest("[role=tablist]"))) return
      if (e.key === "Escape") return void ((now.current.focus || now.current.slide || now.current.zoomed) && now.current.toWhole())
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return
      e.preventDefault()
      step(e.key === "ArrowRight" ? 1 : -1)
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [path, stage])

  const first = slide ? buildFirst(map) : undefined
  return html`<main class="page im-page">
    <${MapArea} map=${map} t=${t} layout=${layout} path=${path} expand=${expand} stage=${stage} focus=${focus} slide=${slide} onFocus=${go} onStep=${step}
      workshop=${workshop} zoomed=${zoomed} onWhole=${toWhole} onWorkshop=${() => setWhole(false)} saved=${saved} />
    <header class="im-header">
      <div class="im-header-row">
        <h1 data-object="impact-map-heading">${slide ? t("doneHeadline", { heim: map.product }) : t("heading", { heim: map.product })}</h1>
        ${stage !== "done" && workshop && html`<${PromptCopy} t=${t} does=${t("startWorkshopDoes", { n: workshop.n })} prompt=${promptFor(map, workshop, t)} />`}
      </div>
      ${first
        ? html`<div class="im-para">
            <p class="im-label">${t("buildFirst")}</p>
            <button type="button" data-object="impact-map-build-first" class="im-build-first" onClick=${() => go({ kind: "force", i: first.i, f: first.f })}>
              <span class="im-strong-600">${map.personas[first.i].name}</span><span class="muted">·</span><${ForceSign} dir=${first.force.dir} size="20px" t=${t} />
              <span>${first.force.name}</span><${Score} total=${first.force.total} t=${t} size="0.875rem" />
            </button>
            ${map.personas[first.i].goals.length > 0 && html`<p class="muted im-small im-flat">→ ${map.personas[first.i].goals.join(", ")}</p>`}
          </div>`
        : html`<p data-object="impact-map-intro-body" class=${stage === "fresh" ? "im-promise" : "im-promise clamp-1"}>${t("promise")}</p>`}
      ${stage === "fresh" && workshop && html`<p class="muted im-small">${t("workshopsLine", { n: workshop.of })}</p>`}
    </header>
    ${map.status && html`<p class="muted im-small im-status" dangerouslySetInnerHTML=${{ __html: renderInline(map.status) }} />`}
    <${MapTabs} map=${map} t=${t} tab=${tab} onTab=${onTab} onGo=${go} expand=${expand} />
    ${summary && html`<${Summary} map=${map} t=${t} onGo=${go} />`}
  </main>`
}

/** The prompt that starts the workshop with Saga, by its part. */
const promptFor = (map, w, t) =>
  t("prompt", {
    n: w.n,
    part: w.persona === undefined ? t("promptGoals") : isPlace(map, { kind: "persona", i: w.persona }) ? t("placePersona", { n: w.persona + 1 }) : map.personas[w.persona].name,
  })

/** What a prompt does, the prompt as text and a copy symbol beside it (3.23 AC12): never a button of its own. */
function PromptCopy({ t, does, prompt }) {
  const [done, setDone] = useState(false)
  const text = useRef(null)
  const copy = () =>
    navigator.clipboard.writeText(prompt).then(
      () => {
        setDone(true)
        setTimeout(() => setDone(false), 4000)
      },
      // The app's frame may not reach the clipboard: the prompt is selected for the person to copy.
      () => getSelection()?.selectAllChildren(text.current),
    )
  return html`<div class="im-prompt" data-object="impact-map-start-workshop">
    <span class="muted im-small">${does}</span>
    <div class="im-prompt-box">
      <q ref=${text}>${prompt}</q>
      <button type="button" class="im-ghost im-icon-button" aria-label=${t("copy")} title=${t("copy")} onClick=${copy}>${svg(done ? ICON.check : ICON.copy)}</button>
    </div>
    ${done && html`<span class="muted im-small" aria-live="polite">${t("copied")}</span>`}
  </div>`
}

/** Toward and away from: green and red, on a bubble's frame, a sign and a line. */
const DIR = { "+": "toward", "-": "away" }

/** A column heading's symbol: stars over the goals, a briefcase over the solution, a person over the target groups, plus and minus over the forces. */
function ColumnSymbol({ kind }) {
  if (kind === "goals") return html`<span class="im-stars">${[0, 1, 2].map(() => svg(ICON.star, "im-fill"))}</span>`
  if (kind === "product") return svg(ICON.briefcase)
  if (kind === "personas") return svg(ICON.user)
  return html`<span class="im-signs">${svg(ICON.circlePlus, "toward")}${svg(ICON.circleMinus, "away")}</span>`
}

const COLUMN = { goals: "colGoals", product: "colProduct", personas: "colPersonas", forces: "forces" }

/** A force's sign in its direction's colour; a place's dashed, so the skeleton tells toward from away. */
const ForceSign = ({ dir, place = false, size, t }) =>
  html`<span class=${`im-sign ${DIR[dir]} ${place ? "place" : ""}`} style=${{ width: size, height: size }} aria-label=${dirWord(dir, t)}>${svg(dir === "+" ? ICON.plus : ICON.minus)}</span>`

/** A force's score: inverted at 13 or more; dashed while it is still Saga's proposal; nothing before it is scored. */
function Score({ total, proposed = false, t, size }) {
  if (total === undefined) return null
  const explain = t("scoreTitle", { total })
  const cls = proposed ? "im-score proposed" : total >= HIGH_SCORE ? "im-score high" : "im-score"
  return html`<span class=${cls} style=${size && { fontSize: size }} title=${explain} aria-label=${explain}>${total}</span>`
}

/**
 * A value of a card the person may change (3.22 AC12): drawn as it is (`children`), a field when clicked; Enter writes only
 * that field back to the yaml as one commit, Escape leaves it. The states: Editing, Saved (the save note), Both changed it
 * (Saga wrote the same field meanwhile) and Not saved. `number` takes 1 to 5 (a score's tile). Only drawn when the person
 * cannot write.
 */
function Editable({ path, value, number = false, multiline = false, then, cls = "", t, children }) {
  const edit = useContext(EditContext)
  const saved = useContext(SavedContext)
  const [state, setState] = useState({ kind: "idle" })
  const field = useRef(null)
  useEffect(() => {
    if (state.kind === "editing") field.current?.focus()
  }, [state.kind])
  if (!edit || !path) return children
  // A value still [needed] is begun empty, so the person writes the answer rather than editing the question.
  const start = () => setState({ kind: "editing", base: edit.text, draft: value === undefined || isNeeded(String(value)) ? "" : String(value) })
  const write = async (force = false) => {
    if (state.kind === "idle") return
    const text = state.draft.trim()
    if (!text || (number && !/^[1-5]$/.test(text))) return
    if (!force && text === String(value ?? "")) return setState({ kind: "idle" })
    setState({ ...state, kind: "saving" })
    const res = await edit.save(state.base, { path, value: number ? Number(text) : text }, force, then)
    if (res.ok) {
      setState({ kind: "idle" })
      saved()
    } else if ("theirs" in res) setState({ ...state, kind: "both", theirs: res.theirs })
    else setState({ ...state, kind: "failed" })
  }
  if (state.kind === "idle")
    return html`<span role="button" tabindex="0" title=${t("clickToChange")} class=${`im-editable ${cls}`} onClick=${(e) => (e.stopPropagation(), start())}
      onKeyDown=${(e) => e.key === "Enter" && (e.preventDefault(), start())}>${children}</span>`
  const onKey = (e) => {
    // The map's own keys (the walk, Escape for the whole map) stay out of the field.
    e.stopPropagation()
    if (e.key === "Escape") return setState({ kind: "idle" })
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      write()
    }
  }
  const busy = state.kind === "saving"
  const onInput = (e) => setState({ ...state, draft: e.currentTarget.value })
  return html`<span class="im-editing" onClick=${(e) => e.stopPropagation()}>
    ${number
      ? html`<input ref=${field} type="number" min="1" max="5" inputmode="numeric" class="im-field im-field-number" value=${state.draft} disabled=${busy} onInput=${onInput} onKeyDown=${onKey} />`
      : html`<textarea ref=${field} rows=${multiline ? 3 : 1} class="im-field" value=${state.draft} disabled=${busy} onInput=${onInput} onKeyDown=${onKey} />`}
    ${busy && html`<span class="muted im-xs">${t("saving")}</span>`}
    ${state.kind === "both" &&
    html`<span class="im-both">
      <span>${t("bothChanged", { theirs: state.theirs })}</span>
      <span class="im-row"><${Button} primary onClick=${() => write(true)}>${t("keepYours")}<//><${Button} onClick=${() => setState({ kind: "idle" })}>${t("takeTheirs")}<//></span>
    </span>`}
    ${state.kind === "failed" && html`<span class="im-failed">${t("notSaved")} <${Button} onClick=${() => write()}>${t("tryAgain")}<//></span>`}
  </span>`
}

/** A value of the map: its markdown, or the words of what is still missing; with a `path`, written back when changed. */
const MapValue = ({ text, t, path, multiline }) => {
  const drawn = isNeeded(text) ? html`<span class="im-needed">${neededWhat(text) || t("open")}</span>` : html`<span dangerouslySetInnerHTML=${{ __html: renderInline(text) }} />`
  return html`<${Editable} path=${path} value=${text} multiline=${multiline} t=${t}>${drawn}<//>`
}

/** A card's title, changed in place where it has a path. */
const Title = ({ text, value = text, path, t, cls = "im-title" }) => html`<h3 class=${cls}><${Editable} path=${path} value=${value} t=${t}>${text}<//></h3>`

/** A text on the map, unless it is still `[needed …]`. */
const shown = (v) => (v && !isNeeded(v) ? v : undefined)
/** The template's words of what a place needs, as the map shows them. */
const placeWords = (v) => {
  const what = v && isNeeded(v) ? neededWhat(v) : ""
  return what ? what.charAt(0).toUpperCase() + what.slice(1) : ""
}

/** The map's 16:9 area: the whole map fitted under its column headings, or a part's card in the middle with the rest around it. */
/** The pill's name of the workshop's part: The goals, the persona, or its place. */
const workshopName = (map, w, t) =>
  w.persona === undefined ? t("theGoals") : isPlace(map, { kind: "persona", i: w.persona }) ? t("placePersona", { n: w.persona + 1 }) : map.personas[w.persona].name

function MapArea({ map, t, layout, path, expand, stage, focus, slide: doneSlide, onFocus, onStep, workshop, zoomed, onWhole, onWorkshop, saved }) {
  const area = useRef(null)
  const [w, setW] = useState(0)
  useLayoutEffect(() => {
    const el = area.current
    const measure = () => setW(el.clientWidth)
    measure()
    const obs = new ResizeObserver(measure)
    obs.observe(el)
    return () => obs.disconnect()
  }, [])
  const h = Math.round(Math.max(focus || zoomed ? 520 : 320, w * mapAreaRatio(layout)))
  const slide = focus && w ? stopSlide(w, h - NAV_H, hasForceEdge(focus)) : undefined
  // A force the map does not show is shown at its persona.
  const boxOf = (part) => layout.boxes.find((b) => samePart(part, b.part)) ?? (part.kind === "force" ? layout.boxes.find((b) => samePart(b.part, { kind: "persona", i: part.i })) : undefined)
  const focused = focus && boxOf(focus)
  const camera = useMemo(() => {
    if (!w || !h) return { s: 0, x: 0, y: 0 }
    const m = 24
    const s = Math.min((w - 2 * m) / layout.width, (h - NAV_H - 2 * m) / layout.height)
    const whole = { s, x: (w - layout.width * s) / 2, y: (h - NAV_H - layout.height * s) / 2 }
    // The rest of the map at its size around the card, the part's box under the card's centre.
    if (focused && slide) return { s, x: slide.x + slide.w / 2 - (focused.x + focused.w / 2) * s, y: slide.y + slide.h / 2 - (focused.y + focused.h / 2) * s }
    if (zoomed) {
      // The working material in the middle, in width and height, what it builds on at the left and what comes after at the
      // right (3.22 AC13), under the pill; the rest stays dimmed at the edge (screen 3).
      const boxes = (parts) => parts.map(boxOf).filter(Boolean)
      const c = centredFrame(boxes(workshop.frame), boxes(workingParts(map, workshop)))
      const top = 48
      const z = Math.min((w - 2 * m) / (c.x1 - c.x0), (h - top - NAV_H - 2 * m) / (c.y1 - c.y0), 1.1)
      const spare = h - top - NAV_H - (c.y1 - c.y0) * z
      return { s: z, x: (w - (c.x1 - c.x0) * z) / 2 - c.x0 * z, y: top + spare / 2 - c.y0 * z }
    }
    return whole
  }, [w, h, layout, focused, zoomed, workshop, slide?.x, slide?.y, slide?.w, slide?.h])
  const bound = useMemo(() => boundTo(map, focus, expand), [map, focus, expand])
  const lit = (part) => bound.some((b) => samePart(b, part))
  // In the workshop's zoom, the parts outside it are dimmed.
  const inFrame = (part) => !zoomed || workshop.frame.some((p) => samePart(p, part))
  const stopOf = (part) => (samePart(focus, part) ? "current" : focus ? (lit(part) ? "lit" : "dimmed") : inFrame(part) ? undefined : "dimmed")
  const go = (part) => onFocus(part)
  const back = (e) => e.target === e.currentTarget && focus && onFocus(null)

  const bubble = (b) => {
    const rows = layout.boxes.filter((x) => x.part.kind === "force" && x.part.i === b.i && map.personas[b.i].forces[x.part.f].dir === b.dir)
    const anyPlace = rows.some((x) => isPlace(map, x.part))
    const dim = focus ? !samePart(focus, { kind: "persona", i: b.i }) && !rows.some((x) => samePart(focus, x.part) || lit(x.part)) : !rows.some((x) => inFrame(x.part))
    return html`<div key=${`${b.i}${b.dir}`} data-object=${b.dir === "+" ? "impact-map-forces-toward" : "impact-map-forces-away"} class=${`im-bubble ${DIR[b.dir]} ${anyPlace ? "place" : ""} ${dim ? "dimmed" : ""}`} style=${{ left: b.x, top: b.y, width: b.w, height: b.h }} />`
  }
  const edge = (e, k) => {
    const x1 = e.from.x + e.from.w
    // A force's line runs level from its persona, who stands as tall as the rows, to its bubble's edge.
    const y1 = e.dir ? Math.min(Math.max(e.to.y + e.to.h / 2, e.from.y + 16), e.from.y + e.from.h - 16) : e.from.y + e.from.h / 2
    const x2 = e.to.x
    const y2 = e.to.y + e.to.h / 2
    const dx = (x2 - x1) / 2
    const on =
      !!focus &&
      (samePart(focus, e.from.part) ||
        samePart(focus, e.to.part) ||
        (focus.kind === "goal" && e.from.part.kind === "product" && lit(e.to.part)) ||
        (focus.kind === "persona" && e.to.part.kind === "product" && lit(e.from.part)))
    const out = zoomed && !(inFrame(e.from.part) && inFrame(e.to.part))
    return html`<path key=${k} d=${`M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`} fill="none" class=${`im-edge ${e.dir ? DIR[e.dir] : ""}`}
      stroke-opacity=${on ? 0.7 : focus ? 0 : out ? 0.12 : e.dir ? 0.45 : 0.2} stroke-width=${on ? 3.5 : 2} stroke-dasharray=${e.to.part.kind !== "product" && isPlace(map, e.to.part) ? "8 8" : undefined} />`
  }

  return html`<div ref=${area} data-object="impact-map-slide" class="im-area" style=${{ height: h }} onClick=${back}>
    <div class="im-canvas" onClick=${back} style=${{ width: layout.width, height: layout.height, transform: `translate(${camera.x}px, ${camera.y}px) scale(${camera.s})` }}>
      ${layout.columns.map(
        (c) => html`<p key=${c.kind} aria-hidden="true" data-object=${`impact-map-column-${c.kind}`} class="im-column" style=${{ left: c.x, width: c.w }}>
          ${stage !== "fresh" && columnDone(map, c.kind) && html`<span class="im-done">✓</span>`}<${ColumnSymbol} kind=${c.kind} /><span>${t(COLUMN[c.kind])}</span>
        </p>`,
      )}
      <svg aria-hidden="true" class="im-edges" width=${layout.width} height=${layout.height}>${layout.edges.map(edge)}</svg>
      ${layout.bubbles.map(bubble)}
      ${layout.boxes.map((b) => html`<${MapNode} key=${partKey(b.part)} map=${map} t=${t} box=${b} stop=${stopOf(b.part)} onClick=${() => go(b.part)} />`)}
    </div>
    ${focus &&
    slide &&
    html`<article key=${partKey(focus)} data-object="impact-map-stop-slide" class=${`im-slide ${focus.kind !== "product" && isPlace(map, focus) ? "place" : ""}`} style=${{ left: slide.x, top: slide.y, width: slide.w, height: slide.h }}>
      <${SlideContent} map=${map} t=${t} part=${focus} expand=${expand} onGo=${go} onClose=${() => onFocus(null)} narrow=${slide.w < 640} />
    </article>`}
    ${!focus &&
    stage === "under-way" &&
    workshop &&
    html`<div data-object="impact-map-workshop-pill" class="im-pill" onClick=${(e) => e.stopPropagation()}>
      ${zoomed
        ? html`<span class="im-strong-600">${t("pill", { n: workshop.n, of: workshop.of, part: workshopName(map, workshop, t) })}</span>`
        : html`<button type="button" class="im-pill-back" onClick=${onWorkshop}>${t("toWorkshop", { n: workshop.n })}</button>`}
      <span class="muted im-tabular">${t("openCount", { n: workshop.open })}</span>
      ${zoomed && html`<button type="button" class="im-ghost im-pill-whole" onClick=${onWhole}>${t("wholeMap")}</button>`}
    </div>`}
    <${MapNav} map=${map} t=${t} path=${path} part=${focus} named=${w >= NAMED_W} end=${stage === "done"} again=${doneSlide} hidden=${zoomed} onStep=${onStep} />
    ${saved && html`<div data-object="impact-map-save-note" aria-live="polite" class="im-save-note">✓ ${t("saved")}</div>`}
  </div>`
}

function MapNode({ map, t, box, stop, onClick }) {
  const p = box.part
  const state = partState(map, p)
  const open = state === "open" ? openCount(map, p) : 0
  const style = { left: box.x, top: box.y, width: box.w, height: box.h }
  const click = (e) => (e.stopPropagation(), onClick())
  const pressed = stop === "current"
  const cls = (kind) => `im-node ${kind} ${state} ${stop || ""}`
  const Open = ({ n, short = false }) => (n > 0 ? html`<span class="im-open">${short ? `◌ ${n}` : t("openCount", { n })}</span>` : null)
  if (p.kind === "product")
    return html`<button type="button" onClick=${click} aria-pressed=${pressed} class=${cls("product")} style=${style}>
      <span class="im-product-name">${map.product}</span>
      ${state === "place"
        ? html`<span class="im-product-place">${t("placeIn", { place: placeWords(map.line) || t("colProduct"), n: 1 })}</span>`
        : shown(map.line) && html`<span class="im-product-line">${map.line}</span>`}
      ${open > 0 && html`<span class="im-product-open">${t("openCount", { n: open })}</span>`}
    </button>`
  if (p.kind === "goal") {
    const g = map.goals[p.i]
    return html`<button type="button" onClick=${click} aria-pressed=${pressed} class=${cls("goal")} style=${style}>
      ${state === "place"
        ? html`<span class="im-node-label">${placeLabel(map, p, t)}</span><span class="im-goal-name muted">${placeWords(g.name)}</span>`
        : html`<span class="im-node-label im-between"><span>${g.id}</span><${Open} n=${open} /></span><span class="im-goal-name">${g.name}</span>`}
    </button>`
  }
  if (p.kind === "persona") {
    const per = map.personas[p.i]
    const tag = hypothesesTag(map, per)
    return html`<button type="button" onClick=${click} aria-pressed=${pressed} class=${cls("persona")} style=${style}>
      ${state === "place"
        ? html`<span class="im-node-label upper">${placeLabel(map, p, t)}</span><span class="im-persona-name muted">${placeWords(per.name)}</span>`
        : html`<span class="im-persona-top">
              ${per.priority && html`<span class="im-node-label upper">${per.priority}</span>`}
              ${tag && html`<span class="im-tag">${tag}</span>`}
              <span class="im-push"><${Open} n=${open} /></span>
            </span>
            <span class="im-persona-name">${per.name}</span>
            ${shown(per.oneLine) && html`<span class="im-persona-line">${per.oneLine}</span>`}`}
    </button>`
  }
  const f = map.personas[p.i].forces[p.f]
  // A row in its direction's bubble, not a card of its own: the bubble is the frame.
  return html`<button type="button" onClick=${click} aria-pressed=${pressed} class=${`im-force ${stop || ""}`} style=${{ ...style, left: box.x + 4, width: box.w - 8 }}>
    <${ForceSign} dir=${f.dir} place=${state === "place"} size="27px" t=${t} />
    ${state === "place"
      ? html`<span class=${`im-force-name clamp-1 ${DIR[f.dir]}`}>${t(f.dir === "+" ? "forcePlaceToward" : "forcePlaceAway")}</span>`
      : html`<span class="im-force-name">${f.name}</span>${open > 0 ? html`<${Open} n=${open} short />` : html`<${Score} total=${f.total} proposed=${f.proposed.length > 0} t=${t} size="16px" />`}`}
  </button>`
}

/** The map's foot: on a part, the parts before and after by name and n / total between; on the whole map, the way in. */
function MapNav({ map, t, path, part, named, end, again, hidden = false, onStep }) {
  let middle = null
  // In the workshop's zoom the pill leads, and the walk waits for the whole map.
  if (hidden) middle = null
  else if (part) {
    const before = stepPath(path, part, -1)
    const after = stepPath(path, part, 1)
    const afterName = after ? stopName(map, after, t) : end ? t("walkEnd") : null
    middle = html`
      <button type="button" class=${named ? "im-ghost im-step" : "im-ghost im-step-small"} aria-label=${t("previousPart")} onClick=${() => onStep(-1)}>
        ${svg(ICON.left)}${named && html`<span class=${before ? "" : "muted"}>${before ? stopName(map, before, t) : t("wholeMap")}</span>`}
      </button>
      <span class="muted im-place" aria-live="polite">${t("place", { n: placeOf(path, part) + 1 || "–", of: path.length })}</span>
      <button type="button" class=${named ? "im-ghost im-step" : "im-ghost im-step-small"} aria-label=${t("nextPart")} onClick=${() => onStep(1)}>
        ${named && html`<span class=${afterName ? "" : "muted"}>${afterName ?? t("wholeMap")}</span>`}${svg(ICON.right)}
      </button>`
  } else if (again)
    middle = html`
      <button type="button" class="im-ghost im-step-icon" aria-label=${t("previousPart")} onClick=${() => onStep(-1)}>${svg(ICON.left)}</button>
      <button type="button" class="im-ghost im-step" onClick=${() => onStep(1)}>${t("walkAgain")}</button>
      <button type="button" class="im-ghost im-step-icon" aria-label=${t("nextPart")} onClick=${() => onStep(1)}>${svg(ICON.right)}</button>`
  else if (path.length)
    middle = html`<${Button} primary onClick=${() => onStep(1)}>${t("walk")} ${svg(ICON.arrow)}<//>${named && html`<span class="muted im-hint">${t("walkHint")}</span>`}`
  return html`<nav data-object="impact-map-nav" aria-label=${t("walk")} class="im-nav" style=${{ height: NAV_H }}>${middle}</nav>`
}

/** What a part's card holds in the area; a persona's and each of its forces' keep the persona's forces at the edge. */
function SlideContent({ map, t, part, expand, onGo, onClose, narrow }) {
  const details = html`<div class="im-slide-body"><${Details} map=${map} t=${t} part=${part} expand=${expand} onGo=${onGo} onClose=${onClose} brief /></div>`
  if (!hasForceEdge(part)) return details
  return html`<div class=${narrow ? "im-slide-split narrow" : "im-slide-split"}>${details}<${ForceEdge} map=${map} t=${t} i=${part.i} current=${part} onGo=${onGo} narrow=${narrow} /></div>`
}

/** A persona's forces by direction and score, the current one ringed. */
function ForceEdge({ map, t, i, current, onGo, narrow }) {
  const p = map.personas[i]
  return html`<aside data-object="impact-map-slide-forces" aria-label=${t("forces")} class=${narrow ? "im-force-edge narrow" : "im-force-edge"}>
    ${["+", "-"].map((dir) => {
      const fs = p.forces.map((f, k) => ({ f, k })).filter(({ f }) => f.dir === dir)
      fs.sort((a, b) => (b.f.total ?? -1) - (a.f.total ?? -1))
      if (!fs.length) return null
      const anyPlace = fs.some(({ k }) => isPlace(map, { kind: "force", i, f: k }))
      return html`<ul key=${dir} aria-label=${dirWord(dir, t)} class=${`im-edge-list ${DIR[dir]} ${anyPlace ? "place" : ""}`}>
        ${fs.map(({ f, k }) => {
          const part = { kind: "force", i, f: k }
          const empty = isPlace(map, part)
          return html`<li key=${k}>
            <button type="button" aria-current=${samePart(current, part) ? "step" : undefined} class="im-edge-row" onClick=${() => onGo(part)}>
              <${ForceSign} dir=${dir} place=${empty} size="20px" t=${t} />
              <span class="im-edge-name">${empty ? html`<span class=${DIR[dir]}>${t(dir === "+" ? "forcePlaceToward" : "forcePlaceAway")}</span>` : f.name}</span>
              ${!empty && html`<${Score} total=${f.total} proposed=${f.proposed.length > 0} t=${t} />`}
            </button>
          </li>`
        })}
      </ul>`
    })}
  </aside>`
}

const Close = ({ onClose, t, dark = false }) => onClose && html`<button type="button" class=${dark ? "im-ghost im-close dark" : "im-ghost im-close"} aria-label=${t("wholeMap")} onClick=${onClose}>${svg(ICON.x)}</button>`

/** One labelled paragraph of a part's card; with a `path`, written back to the yaml when changed. */
const Para = ({ label, text, t, path }) =>
  text ? html`<div class="im-para"><p class="im-label">${label}</p><p class="im-relaxed"><${MapValue} text=${text} t=${t} path=${path} multiline /></p></div>` : null

const USAGE = { discovery: "usageDiscovery", arrival: "usageArrival", behaviour: "usageBehaviour", decision: "usageDecision" }
const ASK = { goal: "askGoal", persona: "askPersona", "+": "askToward", "-": "askAway" }

/** Where a part's name lives in the yaml. */
const namePath = (map, part) =>
  part.kind === "goal" ? fieldPath.goal(part.i, "name") : part.kind === "persona" ? fieldPath.persona(part.i, "name") : part.kind === "force" ? fieldPath.force(part.i, part.f, "name") : undefined

/** A place's card: not written yet, the workshop that fills it, what is needed and the skill's opening question. */
function PlaceCard({ map, t, part, kind, onClose }) {
  const n = workshopOf(part) ?? 1
  const needed = neededList(map, part)
  const ask = part.kind === "goal" ? ASK.goal : part.kind === "persona" ? ASK.persona : part.kind === "force" ? ASK[map.personas[part.i].forces[part.f].dir] : undefined
  return html`<div class="im-details">
    <${Close} onClose=${onClose} t=${t} />
    <div><p class="muted">${kind}</p><${Title} text=${t("notWritten")} value="" path=${namePath(map, part)} t=${t} cls="im-title muted" /></div>
    <p class="im-relaxed">${t("filledIn")} <strong>${part.kind === "goal" ? t("workshopGoals", { n }) : t("workshop", { n })}</strong>${part.kind === "goal" ? t("filledTailGoal") : t("filledTailPersona")}</p>
    ${needed.length > 0 &&
    html`<div class="im-para"><p class="im-label">${t("needed")}</p>
      <ul class=${part.kind === "persona" ? "im-needed-list two" : "im-needed-list"}>${needed.map((w) => html`<li key=${w}><span class="im-dot" aria-hidden="true" /><span>${w}</span></li>`)}</ul>
    </div>`}
    ${ask && html`<p class="im-ask">“${t(ask)}”</p>`}
  </div>`
}

const ScoreNote = ({ map, t }) => html`<p class="muted im-xs">${t("scoreHowHigh")}${map.scoresNote && html` · <${MapValue} text=${map.scoresNote} t=${t} />`}</p>`

/** A part's card: in the area with a close, in its tab without; `brief`, a persona's card in the area holds who it is and what it serves. */
function Details({ map, t, part, expand, onGo, onClose, brief = false }) {
  if (part.kind === "product")
    return html`<div class="im-product-card">
      <div class="im-product-head">
        <${Close} onClose=${onClose} t=${t} dark />
        <p class="im-faint">${t("colProduct")}</p>
        <h3 class="im-product-title">${map.product}</h3>
        ${map.line && html`<${Editable} path=${fieldPath.line()} value=${map.line} t=${t} cls="im-on-dark">${isNeeded(map.line) ? html`<span class="im-product-needed">${neededWhat(map.line) || t("open")}</span>` : html`<span class="im-product-says" dangerouslySetInnerHTML=${{ __html: renderInline(map.line) }} />`}<//>`}
      </div>
      <div class="im-details-plain">
        <${Para} label=${t("vision")} text=${map.vision} t=${t} path=${fieldPath.vision()} />
        <div class="im-para"><p class="im-label">${t("reaches")}</p><p class="im-relaxed muted">${t("reachesHow", { goals: map.goals.length, personas: map.personas.length })}</p></div>
      </div>
    </div>`
  if (part.kind === "goal") {
    const g = map.goals[part.i]
    const kind = `${g.id} · ${t("goalKind")}`
    if (isPlace(map, part)) return html`<${PlaceCard} map=${map} t=${t} part=${part} kind=${kind} onClose=${onClose} />`
    const serving = map.personas.map((p, i) => ({ p, i })).filter(({ p }) => p.goals.includes(g.id))
    return html`<div class="im-details">
      <${Close} onClose=${onClose} t=${t} />
      <div><p class="muted">${kind}</p><${Title} text=${g.name} path=${fieldPath.goal(part.i, "name")} t=${t} /></div>
      <${Para} label=${t("why")} text=${g.why} t=${t} path=${fieldPath.goal(part.i, "why")} />
      ${g.objectives.length > 0 &&
      html`<div class="im-para"><p class="im-label">${t("objectives")}</p>
        <ul class="im-objectives">${g.objectives.map(
          (o, k) => html`<li key=${k}><span><${MapValue} text=${o.objective} t=${t} path=${fieldPath.objective(map, part.i, k, "objective")} /></span>${o.target && html`<span class="im-target"><${MapValue} text=${o.target} t=${t} path=${o.plain ? undefined : fieldPath.objective(map, part.i, k, "target")} /></span>`}</li>`,
        )}</ul>
      </div>`}
      ${serving.length > 0 &&
      html`<div class="im-para"><p class="im-label">${t("servedBy")}</p>
        <div class="im-chips">${serving.map(({ p, i }) => html`<button key=${i} type="button" class="im-chip" onClick=${() => onGo({ kind: "persona", i })}>${isPlace(map, { kind: "persona", i }) ? placeLabel(map, { kind: "persona", i }, t) : p.name}</button>`)}</div>
      </div>`}
    </div>`
  }
  if (part.kind === "persona") {
    const p = map.personas[part.i]
    const kind = `${t("placePersona", { n: part.i + 1 })} · ${t("personaKind")}`
    if (isPlace(map, part)) return html`<${PlaceCard} map=${map} t=${t} part=${part} kind=${kind} onClose=${onClose} />`
    const tag = hypothesesTag(map, p)
    const usage = Object.keys(USAGE).filter((k) => p.usage[k])
    const links = [...p.goalLinks, ...p.goals.filter((id) => !p.goalLinks.some(([l]) => l === id)).map((id) => [id, ""])]
    return html`<div class="im-details roomy">
      <${Close} onClose=${onClose} t=${t} />
      <div class="im-persona-head">
        ${(p.priority || tag) && html`<div class="im-chips">${p.priority && html`<span class="badge secondary">${p.priority}</span>`}${tag && html`<span class="im-tag small">${tag}</span>`}</div>`}
        <${Title} text=${p.name} path=${fieldPath.persona(part.i, "name")} t=${t} />
        ${p.oneLine && html`<p class="muted im-snug"><${MapValue} text=${p.oneLine} t=${t} path=${fieldPath.persona(part.i, "oneLine")} /></p>`}
        ${p.priorityNote && html`<p class="muted im-xs im-relaxed"><${MapValue} text=${p.priorityNote} t=${t} path=${fieldPath.persona(part.i, "priorityNote")} multiline /></p>`}
      </div>
      <${Para} label=${t("who")} text=${p.who} t=${t} path=${fieldPath.persona(part.i, "who")} />
      ${!brief && html`<${Para} label=${t("psychology")} text=${p.psychology} t=${t} path=${fieldPath.persona(part.i, "psychology")} />`}
      ${!brief && html`<${Para} label=${t("innerState")} text=${p.internalState} t=${t} path=${fieldPath.persona(part.i, "internalState")} />`}
      ${!brief &&
      usage.length > 0 &&
      html`<div class="im-para"><p class="im-label">${t("usage")}</p>
        <dl class="im-usage">${usage.map((k) => html`<dt class="muted">${t(USAGE[k])}</dt><dd><${MapValue} text=${p.usage[k]} t=${t} path=${fieldPath.usage(part.i, k)} multiline /></dd>`)}</dl>
      </div>`}
      ${!brief &&
      ["+", "-"].map((dir) => {
        const fs = p.forces.map((f, k) => ({ f, k })).filter(({ f }) => f.dir === dir)
        fs.sort((a, b) => (b.f.total ?? -1) - (a.f.total ?? -1))
        if (!fs.length) return null
        return html`<div key=${dir} class="im-para"><p class="im-label">${dirWord(dir, t)}</p>
          <ul class="im-force-list">${fs.map(
            ({ f, k }) => html`<li key=${k}><button type="button" class="im-force-item" onClick=${() => onGo({ kind: "force", i: part.i, f: k })}>
              <${ForceSign} dir=${dir} place=${!f.name || isNeeded(f.name)} size="20px" t=${t} />
              <span class="im-grow">${!f.name || isNeeded(f.name) ? html`<span class="im-needed">${neededWhat(f.name) || t("open")}</span>` : f.name}</span>
              <${Score} total=${f.total} proposed=${f.proposed.length > 0} t=${t} />
            </button></li>`,
          )}</ul>
          ${dir === "-" && p.forces.some((f) => f.total !== undefined) && html`<${ScoreNote} map=${map} t=${t} />`}
        </div>`
      })}
      ${links.length > 0 &&
      html`<div class="im-para"><p class="im-label">${t("serves")}</p>
        <ul class="im-serves">${links.map(([id, how]) => {
          const g = map.goals.findIndex((x) => x.id === id)
          return html`<li key=${id}><button type="button" class="im-goal-id" onClick=${() => g >= 0 && onGo({ kind: "goal", i: g })}>${id}</button>
            <span class="im-relaxed">${how ? html`<${MapValue} text=${how} t=${t} path=${fieldPath.goalLink(part.i, id)} multiline />` : (shown(map.goals[g]?.name) ?? "")}</span></li>`
        })}</ul>
      </div>`}
      ${!brief && p.sources && html`<p class="muted im-xs im-relaxed im-sources">${t("sources")}: <${MapValue} text=${p.sources} t=${t} path=${fieldPath.persona(part.i, "sources")} multiline /></p>`}
    </div>`
  }
  const per = map.personas[part.i]
  const f = per.forces[part.f]
  const personaName = isPlace(map, { kind: "persona", i: part.i }) ? placeLabel(map, { kind: "persona", i: part.i }, t) : per.name
  if (isPlace(map, part)) return html`<${PlaceCard} map=${map} t=${t} part=${part} kind=${`${dirWord(f.dir, t)} · ${personaName}`} onClose=${onClose} />`
  const onMap = shownForces(map, part.i, expand).includes(part.f)
  return html`<div class="im-details">
    <${Close} onClose=${onClose} t=${t} />
    <div>
      <p class="muted im-kind"><${ForceSign} dir=${f.dir} size="20px" t=${t} /> ${dirWord(f.dir, t)} · <button type="button" class="im-link" onClick=${() => onGo({ kind: "persona", i: part.i })}>${personaName}</button></p>
      <${Title} text=${f.name} path=${fieldPath.force(part.i, part.f, "name")} t=${t} />
    </div>
    <dl class="im-para-list">${["what", "why", "when"].map((k) => (f[k] ? html`<div key=${k} class="im-para"><dt class="im-label">${t(k)}</dt><dd class="im-relaxed"><${MapValue} text=${f[k]} t=${t} path=${fieldPath.force(part.i, part.f, k)} multiline /></dd></div>` : null))}</dl>
    ${(f.total !== undefined || f.asked.length > 0 || f.proposed.length > 0) && html`<${ScoreTiles} map=${map} t=${t} f=${f} i=${part.i} k=${part.f} />`}
    ${!onMap && html`<p class="muted im-xs">${t("notOnMap")}</p>`}
  </div>`
}

/** A force's score as four tiles: frequency, intensity, fit and the total of 15; a proposed tile dashed, an asked one empty and dashed. */
function ScoreTiles({ map, t, f, i, k }) {
  const high = (f.total ?? 0) >= HIGH_SCORE
  const tiles = [
    ["f", f.f, t("frequency")],
    ["i", f.i, t("intensity")],
    ["fit", f.fit, t("fit")],
  ]
  const proposedTotal = f.proposed.length > 0 || f.asked.length > 0
  return html`<div class="im-para">
    <p class="im-label">${t("score")}</p>
    <div class="im-tiles">
      ${tiles.map(([tile, v, label]) => {
        const asked = f.asked.includes(tile)
        const proposed = f.proposed.includes(tile)
        return html`<div key=${tile} class=${asked || proposed ? "im-tile dashed" : "im-tile"} title=${asked ? t("asked") : undefined}>
          <${Editable} path=${fieldPath.force(i, k, tile)} value=${v} number then=${leaveProposal(i, k, tile)} t=${t} cls="im-block-edit"><span class=${proposed ? "im-tile-value muted" : "im-tile-value"}>${asked ? " " : (v ?? "–")}</span><//><p class="im-tile-label">${label}</p>
        </div>`
      })}
      <div class=${proposedTotal ? "im-tile dashed" : high ? "im-tile high" : "im-tile"}>
        <p class=${proposedTotal ? "im-tile-value muted" : "im-tile-value"}>${f.total ?? " "}</p><p class="im-tile-label">${high ? t("ofFifteenHigh") : t("ofFifteen")}</p>
      </div>
    </div>
    <p data-object="impact-map-score-explained" class="muted im-xs">${t("scoreExplain")}</p>
    ${f.proposed.length > 0 && html`<p class="muted im-xs">${t("proposal")}</p>`}
    ${map.scoresNote && html`<p class="muted im-xs"><${MapValue} text=${map.scoresNote} t=${t} /></p>`}
  </div>`
}

/**
 * The tabs under the map: Goals, Solution and one per target group, the persona's whole page and its forces on its tab;
 * while personas are to come, one Persona tab and + Add a persona. Solution holds what the map says as a whole.
 */
function MapTabs({ map, t, tab, onTab, onGo, expand }) {
  const tabs = mapTabs(map)
  const adding = personaToAdd(map)
  const label = (k) =>
    k === "goals" ? t("tabGoals") : k === "solution" ? t("tabSolution") : k === "add" ? t("tabAddPersona") : isPlace(map, { kind: "persona", i: Number(k.slice(8)) }) ? t("tabPersona") : map.personas[Number(k.slice(8))].name
  const i = tab.startsWith("persona-") ? Number(tab.slice(8)) : undefined
  return html`<section class="im-tabs" data-object="impact-map-tabs">
    <${Tabs} line tabs=${tabs.map((k) => ({ id: k, label: label(k) }))} value=${tab} onChange=${onTab} />
    ${tab === "goals" && html`<div class="im-goal-grid">${map.goals.map((_, g) => html`<div key=${g} class="im-card"><${Details} map=${map} t=${t} part=${{ kind: "goal", i: g }} expand=${expand} onGo=${onGo} /></div>`)}</div>`}
    ${tab === "solution" &&
    html`<div class="im-solution">
      <div class="im-card im-wide im-clip"><${Details} map=${map} t=${t} part=${{ kind: "product" }} expand=${expand} onGo=${onGo} /></div>
      <${MapRead} map=${map} t=${t} onGo=${onGo} />
    </div>`}
    ${i !== undefined && map.personas[i] && html`<div class="im-card im-wide"><${Details} map=${map} t=${t} part=${{ kind: "persona", i }} expand=${expand} onGo=${onGo} /></div>`}
    ${tab === "add" &&
    adding !== undefined &&
    html`<div class="im-add">
      <p class="muted">${t("addPersonaBody")}</p>
      <${PromptCopy} t=${t} does=${t("startWorkshopDoes", { n: workshopOf({ kind: "persona", i: adding }) })} prompt=${promptFor(map, { n: workshopOf({ kind: "persona", i: adding }), persona: adding }, t)} />
    </div>`}
  </section>`
}

// ---------- The summary (3.22 AC6): the goals, the target groups, the forces by score, the key read and the points ----------

const Table = ({ head, children }) => html`<div class="im-table"><table><thead><tr>${head}</tr></thead><tbody>${children}</tbody></table></div>`

/** A row that takes the map to its part; the name in it is the keyboard's button. */
const Row = ({ part, onGo, quiet = false, children }) => html`<tr class=${quiet ? "quiet" : ""} onClick=${() => onGo(part)}>${children}</tr>`
const Go = ({ part, onGo, children }) => html`<button type="button" class="im-go" onClick=${(e) => (e.stopPropagation(), onGo(part))}>${children}</button>`
/** A place in a row: not written yet, and the workshop that fills it. */
const Place = ({ map, t, part }) => html`<span class="im-italic">${t("notWritten")} · ${t("workshop", { n: workshopOf(part) ?? 1 })}${part.kind === "force" && ` · ${placeLabel(map, part, t)}`}</span>`

function Summary({ map, t, onGo }) {
  return html`<section aria-label=${t("summary")} data-object="impact-map-summary" class="im-summary">
    <div class="im-block">
      <h3>${t("colGoals")}</h3>
      <${Table} head=${html`<th>${t("goal")}</th><th>${t("objective")}</th><th>${t("target")}</th>`}>
        ${map.goals.flatMap((g, i) => {
          const part = { kind: "goal", i }
          if (isPlace(map, part)) return [html`<${Row} key=${i} part=${part} onGo=${onGo} quiet><td><${Go} part=${part} onGo=${onGo}>${g.id} <${Place} map=${map} t=${t} part=${part} /><//></td><td /><td /><//>`]
          const rows = g.objectives.length ? g.objectives : [undefined]
          return rows.map(
            (o, k) => html`<${Row} key=${`${i}-${k}`} part=${part} onGo=${onGo}>
              ${k === 0 && html`<td rowspan=${rows.length} class="im-two-fifths"><${Go} part=${part} onGo=${onGo}><span class="muted">${g.id}</span> <${MapValue} text=${g.name} t=${t} /><//></td>`}
              <td>${o && html`<${MapValue} text=${o.objective} t=${t} />`}</td>
              <td>${o?.target && html`<${MapValue} text=${o.target} t=${t} />`}</td>
            <//>`,
          )
        })}
      <//>
    </div>
    <div class="im-block">
      <h3>${t("colPersonas")}</h3>
      <${Table} head=${html`<th>${t("priority")}</th><th>${t("persona")}</th><th>${t("goals")}</th>`}>
        ${map.personas.map((p, i) => {
          const part = { kind: "persona", i }
          const place = isPlace(map, part)
          return html`<${Row} key=${i} part=${part} onGo=${onGo} quiet=${place}>
            <td class="im-nowrap">${p.priority}</td>
            <td>
              <${Go} part=${part} onGo=${onGo}>${place ? html`<span>${t("placePersona", { n: i + 1 })}</span> <${Place} map=${map} t=${t} part=${part} />` : html`<span class="im-strong">${p.name}</span>`}<//>
              ${!place && p.oneLine && html`<span class="muted im-block-line"><${MapValue} text=${p.oneLine} t=${t} /></span>`}
            </td>
            <td class="im-nowrap">${p.goals.join(", ")}</td>
          <//>`
        })}
      <//>
    </div>
    <${MapRead} map=${map} t=${t} onGo=${onGo} />
  </section>`
}

/** What the map says as a whole: the driving forces of every persona by score, the key read and the points to consider. */
function MapRead({ map, t, onGo }) {
  return html`
    <div class="im-block">
      <h3>${t("forcesByScore")}</h3>
      <${Table} head=${html`<th class="im-w14">${t("score")}</th><th>${t("force")}</th><th>${t("persona")}</th><th>${t("direction")}</th>`}>
        ${forcesByScore(map).map(({ i, f, force }) => {
          const part = { kind: "force", i, f }
          const place = isPlace(map, part)
          const per = map.personas[i]
          return html`<${Row} key=${`${i}-${f}`} part=${part} onGo=${onGo} quiet=${place}>
            <td>${place ? null : html`<${Score} total=${force.total} t=${t} />`}</td>
            <td><${Go} part=${part} onGo=${onGo}>${place ? html`<${Place} map=${map} t=${t} part=${part} />` : force.name}<//></td>
            <td>${!per.name || isNeeded(per.name) ? t("placePersona", { n: i + 1 }) : firstName(per.name)}</td>
            <td><span class="im-dir"><${ForceSign} dir=${force.dir} place=${place} size="16px" t=${t} />${dirWord(force.dir, t)}</span></td>
          <//>`
        })}
      <//>
      <${ScoreNote} map=${map} t=${t} />
    </div>
    ${map.keyRead && html`<div class="im-block"><h3>${t("keyRead")}</h3><p class="im-relaxed im-prose-w"><${MapValue} text=${map.keyRead} t=${t} /></p></div>`}
    ${map.points.length > 0 && html`<div class="im-block"><h3>${t("points")}</h3><ul class="im-points">${map.points.map((p, k) => html`<li key=${k}><${MapValue} text=${p} t=${t} /></li>`)}</ul></div>`}`
}

if (globalThis.heimPort) mount(ImpactMapApp)
