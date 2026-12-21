// The apps' shared parts (story 8.4a; decision 42 withdrawn, Mårten, 2026-12-18: "I would be very angry if the interface
// jumps and looks different every time I change something"). Every app builds what it shows from these, styled by
// heim-app.css, never markup of its own for the same thing, so every app looks the same and the same tomorrow.
//
//   import { Card, Badge, Button, Tabs, Question, Form, Draft, List } from "../_runtime/heim-parts.js"
//
// The kit (decision 64, design-system story 1.8): every agent and worker draws an interface with these parts first; a part
// that does not fit is proposed, tested and shown to Mårten before it joins, never drawn with markup of its own.
import { html, useState } from "./heim-app.js"

const FileIcon = () => html`<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/></svg>`
const FolderIcon = () => html`<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>`
const MessageIcon = () => html`<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/></svg>`
export const icons = { file: FileIcon, folder: FolderIcon, message: MessageIcon }

/** A badge: `tone` "secondary" for the quieter one. */
export const Badge = ({ tone, children }) => html`<span class=${tone === "secondary" ? "badge secondary" : "badge"}>${children}</span>`

/** A button: `primary` for the one thing the person is asked to do. */
export const Button = ({ primary, onClick, disabled, children, type = "button" }) =>
  html`<button class=${primary ? "button primary" : "button"} type=${type} onClick=${onClick} disabled=${disabled}>${children}</button>`

/** The glass's card: an icon and a title, its short text, a badge on the right, and a foot with a note and actions. */
export function Card({ icon, title, text, status, foot, actions, children, onClick }) {
  const I = icons[icon]
  return html`<div class=${onClick ? "card clickable" : "card"} onClick=${onClick}>
    <div class="card-head">
      <div class="card-title">${I && html`<${I} />`}<span>${title}</span></div>
      ${text && html`<div class="card-text">${text}</div>`}
      ${status && html`<div class="card-action"><${Badge}>${status}<//></div>`}
    </div>
    ${children && html`<div class="card-body">${children}</div>`}
    ${(foot || actions) && html`<div class="card-foot"><span class="muted">${foot || ""}</span><span class="actions">${actions}</span></div>`}
  </div>`
}

/** Tabs: `tabs` [{ id, label }], the chosen one's id in `value`; `line` for the underlined row over documents, as the glass's. */
export const Tabs = ({ tabs, value, onChange, line }) =>
  html`<div class=${line ? "tabs line" : "tabs"} role="tablist">${tabs.map((t) => html`<button key=${t.id} class="tab" role="tab" aria-selected=${t.id === value} onClick=${() => onChange(t.id)}>${t.label}</button>`)}</div>`

/**
 * A question an agent puts to the person, answered with one button: `answers` [{ id, label, primary? }]. When `answered`
 * is set, the question shows the answer given and no buttons.
 */
export function Question({ title, text, answers, answered, onAnswer }) {
  const given = answers.find((a) => a.id === answered)
  return html`<${Card} icon="message" title=${title} text=${text} status=${given && given.label}
    actions=${!given && answers.map((a) => html`<${Button} key=${a.id} primary=${a.primary} onClick=${() => onAnswer(a.id)}>${a.label}<//>`)} />`
}

/**
 * A short form: `fields` [{ id, label, kind: "text"|"long"|"choice"|"check", options?, hint? }], `values` the answers so
 * far; `onSubmit(values)` with the submit button's `submit` label.
 */
export function Form({ title, text, fields, values = {}, submit, onSubmit }) {
  const [now, setNow] = useState(values)
  const set = (id, v) => setNow({ ...now, [id]: v })
  const field = (f) => {
    const v = now[f.id] ?? (f.kind === "check" ? false : "")
    const input =
      f.kind === "long"
        ? html`<textarea class="input" rows="4" value=${v} onInput=${(e) => set(f.id, e.target.value)} />`
        : f.kind === "choice"
          ? html`<select class="input" value=${v} onChange=${(e) => set(f.id, e.target.value)}><option value=""></option>${(f.options || []).map((o) => html`<option key=${o} value=${o}>${o}</option>`)}</select>`
          : f.kind === "check"
            ? html`<input type="checkbox" checked=${v} onChange=${(e) => set(f.id, e.target.checked)} />`
            : html`<input class="input" value=${v} onInput=${(e) => set(f.id, e.target.value)} />`
    return html`<label key=${f.id} class=${f.kind === "check" ? "field check" : "field"}><span>${f.label}</span>${input}${f.hint && html`<small class="muted">${f.hint}</small>`}</label>`
  }
  return html`<${Card} icon="message" title=${title} text=${text}
    actions=${html`<${Button} primary onClick=${() => onSubmit(now)}>${submit}<//>`}><form class="form" onSubmit=${(e) => (e.preventDefault(), onSubmit(now))}>${fields.map(field)}</form><//>`
}

/** A draft to approve: its text as it will go out, with Approve and Change. `state` "approved" shows it approved. */
export function Draft({ title, text, body, approve, change, state, onApprove, onChange }) {
  return html`<${Card} icon="file" title=${title} text=${text} status=${state === "approved" ? approve : undefined}
    actions=${state !== "approved" && html`<${Button} onClick=${onChange}>${change}<//><${Button} primary onClick=${onApprove}>${approve}<//>`}><pre class="draft">${body}</pre><//>`
}

/**
 * A list to choose from, in groups (decision 64's first new part; Mårten, 2026-12-18: "if we want to list issues, we may
 * want them to look one way"). `groups` [{ id, label, items: [{ id, lead?, title, meta?, status?, badges?, sub? }] }]: a
 * group with no items is left out, one with no label has no heading. The chosen item's id in `value` is marked;
 * `onChoose(id)` on a click. `label` names the list for a screen reader; `empty` is said when no group has an item.
 * `badges` are quiet badges before the status (an issue's type); `sub` draws the item indented under the one before it
 * (a sub-issue under its parent; the issues app, issue #113).
 */
export function List({ groups, value, onChoose, label, empty }) {
  const shown = groups.filter((g) => g.items && g.items.length)
  if (!shown.length) return html`<p class="muted list-empty">${empty}</p>`
  return html`<nav class="list" aria-label=${label}>
    ${shown.map(
      (g) => html`<section key=${g.id} class="list-group">
        ${g.label && html`<h3 class="list-head">${g.label} <span class="muted">${g.items.length}</span></h3>`}
        <ul>
          ${g.items.map(
            (i) => html`<li key=${i.id} class=${i.sub ? "list-sub" : undefined}>
              <button type="button" class="list-item" aria-current=${i.id === value} onClick=${() => onChoose && onChoose(i.id)}>
                <span class="list-title">${i.lead && html`<b>${i.lead}</b> `}${i.title}</span>
                ${(i.meta || i.status || (i.badges && i.badges.length)) &&
                html`<span class="list-meta"><span class="muted">${i.meta || ""}</span><span class="list-badges">${(i.badges || []).map((b) => html`<${Badge} key=${b} tone="secondary">${b}<//>`)}${i.status && html`<${Badge} tone="secondary">${i.status}<//>`}</span></span>`}
              </button>
            </li>`,
          )}
        </ul>
      </section>`,
    )}
  </nav>`
}
