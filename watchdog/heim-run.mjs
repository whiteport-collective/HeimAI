#!/usr/bin/env node
// The Heim runner: one program, used by the Lighthouse agents on their rounds and by the Watchdog
// twice a day. It reads every process file under tasks/, runs the script at its end, and updates the
// whole timeline: points whose date has passed become consequences, the history gets a row, and
// .heim/timeline.json (what the glass reads) is rewritten. Safe to run twice: it checks the history
// before it writes. No dependencies.
//
//   node heim-run.mjs [--root <heim folder>] [--by watchdog|lighthouse] [--today YYYY-MM-DD] [--dry]
//
// The format of a process file is documented in docs/reference/process-files.md.

import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = path.resolve(opt('--root', '.'));
const BY = opt('--by', 'lighthouse');
const DRY = args.includes('--dry');
const TODAY = opt('--today', new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Stockholm' }).format(new Date()));
const LIGHTHOUSE_MAX_HOURS = 26;

const DATE = /\b(\d{4}-\d{2}-\d{2})\b/;
const days = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 86400000);

// ── Reading a process file ──────────────────────────────────────────────
function sections(text) {
  const out = { _head: [] }; let cur = '_head';
  for (const line of text.split(/\r?\n/)) {
    const m = line.match(/^## (.+?)\s*$/);
    if (m) { cur = m[1].toLowerCase(); out[cur] = []; continue; }
    out[cur].push(line);
  }
  return out;
}
function table(lines = []) {
  const rows = lines.filter((l) => l.trim().startsWith('|'));
  if (rows.length < 2) return { header: [], rows: [] };
  const cells = (l) => l.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
  return { header: cells(rows[0]), rows: rows.slice(2).map(cells) };
}
function runScript(code, file) {
  const m = code.match(/```js\s*([\s\S]*?)```/);
  if (!m) return {};
  const src = m[1].replace(/export\s+default/, 'module.exports =');
  const sandbox = { module: { exports: {} } };
  try { vm.runInNewContext(src, sandbox, { timeout: 200, filename: file }); }
  catch (e) { return { _error: String(e.message || e) }; }
  return sandbox.module.exports || {};
}
function readProcess(file) {
  const text = fs.readFileSync(file, 'utf8');
  const s = sections(text);
  const title = (s._head.find((l) => l.startsWith('# ')) || '').slice(2).trim();
  const meta = s._head.find((l) => /Field:|Owner:/.test(l)) || '';
  const field = (meta.match(/Field:\s*([^·]+)/) || [])[1]?.trim() || null;
  const owner = (meta.match(/Owner:\s*([^·]+)/) || [])[1]?.trim() || null;
  const points = table(s.points);
  const history = table(s.history);
  const script = runScript((s.script || []).join('\n'), file);
  return { file, text, title, field, owner, points, history, script };
}

// ── Updating one process ────────────────────────────────────────────────
function evaluate(p, doneIds) {
  const id = path.relative(path.join(ROOT, 'tasks'), p.file).replace(/\\/g, '/').replace(/\.md$/, '');
  const sc = p.script;
  const consequences = []; const newHistory = []; let text = p.text;
  const iStatus = p.points.header.findIndex((h) => /status/i.test(h));
  const iWhen = p.points.header.findIndex((h) => /when/i.test(h));
  const open = p.points.rows.filter((r) => /open/i.test(r[iStatus] || ''));
  const blockedBy = sc.after && !doneIds.has(sc.after) ? sc.after : null;
  const has = (what) => p.history.rows.some((r) => r.some((c) => c.includes(what)));

  // A point whose date has passed while it is open becomes missed, once (a history row is written).
  // A missed point stays a standing consequence on every run until someone deals with it.
  const late = p.points.rows.filter((r) => /open|missed/i.test(r[iStatus] || ''));
  for (const r of late) {
    const d = (r[iWhen] || '').match(DATE)?.[1];
    if (!d || TODAY <= d) continue;
    const what = `Missed: ${r[0]} (${d})`;
    const api = { warn: (m) => consequences.push(m), skip: () => consequences.push(`${r[0]} skipped`) };
    const before = consequences.length;
    if (typeof sc.onMissed === 'function') { try { sc.onMissed(api); } catch {} }
    if (consequences.length === before) consequences.push(`${r[0]} missed`);
    if (!has(what)) newHistory.push(`| ${TODAY} | ${what} | ${consequences.at(-1)} · by the ${BY} |`);
    if (/open/i.test(r[iStatus] || '')) {
      const oldRow = `| ${r.join(' | ')} |`;
      const newRow = `| ${r.map((c, i) => (i === iStatus ? 'missed' : c)).join(' | ')} |`;
      text = text.replace(oldRow, newRow);
    }
  }
  if (newHistory.length) {
    text = text.replace(/(## History\r?\n(?:.*\r?\n)*?\|[-| ]+\|\r?\n(?:\|.*\|\r?\n)*)/, (blk) => blk + newHistory.join('\n') + '\n');
  }
  const prepareDays = parseInt(String(sc.prepare || '0'), 10) || 0;
  const due = sc.due || null;
  const status = sc._error ? 'script-error'
    : consequences.length ? 'consequence'
    : open.length === 0 ? 'done'
    : due && TODAY > due ? 'overdue'
    : blockedBy ? 'blocked'
    : due && days(TODAY, due) <= prepareDays ? 'upcoming'
    : 'open';
  return { id, title: p.title, field: p.field, owner: p.owner, due, status, blockedBy,
           then: sc.then || null, consequences, error: sc._error || null, changed: text !== p.text, text };
}

// ── The whole Heim ──────────────────────────────────────────────────────
function walk(dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const f = path.join(dir, e.name);
    if (e.isDirectory()) return walk(f);
    return e.name.endsWith('.md') && !['inbox.md', 'field.md'].includes(e.name) ? [f] : [];
  });
}
const procs = walk(path.join(ROOT, 'tasks')).map(readProcess).filter((p) => p.script && Object.keys(p.script).length);
const idOf = (p) => path.relative(path.join(ROOT, 'tasks'), p.file).replace(/\\/g, '/').replace(/\.md$/, '');
const doneIds = new Set(procs.filter((p) => {
  const iS = p.points.header.findIndex((h) => /status/i.test(h));
  return p.points.rows.length && p.points.rows.every((r) => /done|skipped/i.test(r[iS] || ''));
}).map(idOf));
const results = procs.map((p) => evaluate(p, doneIds));

const heimDir = path.join(ROOT, '.heim');
const warnings = results.filter((r) => r.consequences.length).map((r) => ({ process: r.id, text: r.consequences.join('; ') }));
const heimYaml = fs.existsSync(path.join(ROOT, 'heim.yaml')) ? fs.readFileSync(path.join(ROOT, 'heim.yaml'), 'utf8') : '';
const hasLighthouse = /^lighthouse:\s*\S/m.test(heimYaml);
const lhFile = path.join(heimDir, 'lighthouse.json');
let lighthouse = null;
if (fs.existsSync(lhFile)) { try { lighthouse = JSON.parse(fs.readFileSync(lhFile, 'utf8')); } catch {} }
if (BY === 'watchdog' && hasLighthouse) {
  const age = lighthouse?.last ? (Date.now() - Date.parse(lighthouse.last)) / 3600000 : Infinity;
  if (age > LIGHTHOUSE_MAX_HOURS) warnings.push({ process: null, notify: true, title: 'The agents are asleep',
    text: (lighthouse?.last ? `The lighthouse has been dark since ${lighthouse.last.slice(0, 16).replace('T', ' ')} UTC.` : 'The lighthouse has not reported yet.') + ' Nothing is lost: the Watchdog keeps the house running and the glass current until the agents wake.' });
}

const timeline = { updated: new Date().toISOString(), today: TODAY, by: BY, warnings,
  processes: results.map(({ text, changed, ...r }) => r) };

if (!DRY) {
  for (const r of results) if (r.changed) fs.writeFileSync(path.join(ROOT, 'tasks', r.id + '.md'), r.text, 'utf8');
  fs.mkdirSync(heimDir, { recursive: true });
  // Rewrite the timeline only when something besides the timestamp changed, so git stays quiet.
  const tlFile = path.join(heimDir, 'timeline.json');
  const strip = ({ updated, by, ...rest }) => JSON.stringify(rest);
  let prev = null; try { prev = JSON.parse(fs.readFileSync(tlFile, 'utf8')); } catch {}
  if (!prev || strip(prev) !== strip(timeline)) fs.writeFileSync(tlFile, JSON.stringify(timeline, null, 2) + '\n', 'utf8');
  if (BY === 'lighthouse') fs.writeFileSync(lhFile, JSON.stringify({ last: new Date().toISOString() }, null, 2) + '\n', 'utf8');
  // What the Watchdog should tell the owner: one stable title per line, so a warning is raised once.
  fs.writeFileSync(path.join(ROOT, '.heim-notify.txt'), warnings.filter((w) => w.notify).map((w) => `${w.title || w.text}\t${w.text}`).join('\n'), 'utf8');
}

for (const r of results) console.log(`${r.status.padEnd(12)} ${r.id}${r.due ? '  due ' + r.due : ''}${r.blockedBy ? '  after ' + r.blockedBy : ''}${r.consequences.length ? '  → ' + r.consequences.join('; ') : ''}${r.changed ? '  (file updated)' : ''}`);
for (const w of warnings.filter((w) => !w.process)) console.log(`WARNING      ${w.text}`);
console.log(`${results.length} processes · ${warnings.length} warnings · ${TODAY} · by the ${BY}${DRY ? ' · dry run' : ''}`);
