// Viska Studio for any Heim: the Heim's projects, each with Overview, Lightbox, Ingest and Delivery (story 4.2), and per
// film the versions to review (story 4.1, Agents Quarters PRD).
// Copied from a client's studio (its home.js and film.js, 2026-11-14) and made neutral.
// - Projects first: cards with a poster, the name, the date and the queue's first step that is not done.
// - A project's lightbox, ingest and deliveries come from lightbox/media.yaml and lightbox/delivery.yaml (written by
//   Viska); the person's rating, favourite and note are events in lightbox/events-<user>.jsonl.
// - The versions in a carousel, the latest first; the chosen version large beside what was asked for and what changed.
// - Feedback per version: a click in the box pauses the film and writes the time first, so Viska knows where. Saved when
//   the box loses focus (event feedback, the whole text each time).
// - Produce changes puts the film in Viska's queue (event make). Approve vN is the person's yes to the latest version
//   (event approve); a newer version must be approved again. The agent never presses it (principle H1).
// - The page is not redrawn while the film plays or someone writes; a redraw keeps where the film stood.
// - Every word on the page comes from static/lang/<language>.json, with the Heim's texts/<language>.json over it.
// - The Heim's customization (story 5.11, agents/heim/customizations/apps/viska-studio/): the name and logo, which tabs
//   are on, theme.css, and plugins that add a project tab through Studio.register (the contract is in app.md).
'use strict';
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const S = {heim: null, films: [], projects: [], project: null, lbf: {kind: 'all', status: 'all'}, L: {}, film: null, doc: null, ver: null, verOf: null, acc: null, vt: null, open: new Set(), chat: false, seen: {}};
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
function t(k, v = {}) { let s = S.L[k] ?? k; for (const [a, b] of Object.entries(v)) s = s.split('{' + a + '}').join(b); return s; }
async function api(u, o) {
  const r = await fetch(u, o);
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.status);
  return r.json();
}
const post = (q, e) => api('/api/films/' + enc(q.project) + '/' + enc(q.id) + '/events', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(e)});
const enc = encodeURIComponent;
const tcs = s => { s = Math.max(0, Math.floor(s || 0)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(x).padStart(2, '0'); };
const dayOf = s => s ? new Date(s).toLocaleDateString(t('_locale'), {day: 'numeric', month: 'short'}) : '';
const whenOf = s => s ? new Date(s).toLocaleString(t('_locale'), {day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'}) : '';
const approvedBy = a => a.by === S.heim.user ? t('approved_you') : t('approved_by_tag', {who: who(a.by)});
const who = id => id === S.heim.user ? t('you') : id === 'viska' ? 'Viska' : (S.heim.people[id] || id || '');
const filmKey = q => q.project + '/' + q.id;
function toast(m) {
  let el = $('#toast'); if (!el) { el = document.createElement('div'); el.id = 'toast'; el.className = 'toast'; document.body.appendChild(el); }
  el.textContent = m; el.classList.add('on'); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove('on'), 2400);
}

// ---------- a small Markdown reader for the film's documents (headings, lists, tables, quotes, emphasis, links) ----------
function inline(s) {
  return esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/\*([^*\s][^*]*)\*/g, '<i>$1</i>')
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, a, h) => /^https?:/.test(h) ? '<a href="' + h + '" target="_blank" rel="noopener">' + a + '</a>' : a);
}
function md(text) {
  const out = [], lines = text.replace(/<!--[\s\S]*?-->/g, '').split(/\r?\n/);
  if (lines[0] === '---') { const e = lines.indexOf('---', 1); if (e > 0) lines.splice(0, e + 1); }
  let i = 0;
  while (i < lines.length) {
    const l = lines[i];
    if (!l.trim()) { i++; continue; }
    let m;
    if ((m = l.match(/^(#{1,4})\s+(.*)$/))) { out.push('<h' + m[1].length + '>' + inline(m[2]) + '</h' + m[1].length + '>'); i++; continue; }
    if (/^\|/.test(l)) {
      const rows = []; while (i < lines.length && /^\|/.test(lines[i])) rows.push(lines[i++]);
      const cells = r => r.replace(/^\||\|$/g, '').split('|').map(c => c.trim());
      const body = rows.filter(r => !/^\|[\s:|-]+\|?$/.test(r));
      out.push('<table><thead><tr>' + cells(body[0]).map(c => '<th>' + inline(c) + '</th>').join('') + '</tr></thead><tbody>' +
        body.slice(1).map(r => '<tr>' + cells(r).map(c => '<td>' + inline(c) + '</td>').join('') + '</tr>').join('') + '</tbody></table>');
      continue;
    }
    if (/^>/.test(l)) { const q = []; while (i < lines.length && /^>/.test(lines[i])) q.push(lines[i++].replace(/^>\s?/, '')); out.push('<blockquote>' + md(q.join('\n')) + '</blockquote>'); continue; }
    if ((m = l.match(/^\s*([-*]|\d+\.)\s+/))) {
      const ol = /\d/.test(m[1]), items = [];
      while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) { items.push(lines[i].replace(/^\s*([-*]|\d+\.)\s+/, '')); i++; while (i < lines.length && /^\s{2,}\S/.test(lines[i]) && !/^\s*([-*]|\d+\.)\s+/.test(lines[i])) items[items.length - 1] += ' ' + lines[i++].trim(); }
      out.push((ol ? '<ol>' : '<ul>') + items.map(x => '<li>' + inline(x) + '</li>').join('') + (ol ? '</ol>' : '</ul>'));
      continue;
    }
    if (/^```/.test(l)) { const c = []; i++; while (i < lines.length && !/^```/.test(lines[i])) c.push(lines[i++]); i++; out.push('<pre><code>' + esc(c.join('\n')) + '</code></pre>'); continue; }
    const p = []; while (i < lines.length && lines[i].trim() && !/^(#{1,4}\s|\||>|```|\s*([-*]|\d+\.)\s)/.test(lines[i])) p.push(lines[i++]);
    out.push('<p>' + inline(p.join(' ')) + '</p>');
  }
  return out.join('\n');
}

// ---------- where the person is ----------
function route() {
  const h = location.hash.replace(/^#\/?/, '').split('/').map(decodeURIComponent);
  if (h[0] === 'f' && h[1] && h[2]) return {view: h[3] === 'doc' && h[4] ? 'doc' : 'film', pid: h[1], fid: h[2], doc: h[4]};
  if (h[0] === 'p' && h[1]) {
    const tab = h[2] === 'brief' || (S.heim && S.heim.tabs || []).includes(h[2]) ? h[2] : 'overview';
    return {view: tab === 'brief' ? 'brief' : 'project', pid: h[1], tab, item: tab === 'lightbox' && h[3] ? h[3] : null};
  }
  return {view: 'home'};
}
const filmHash = (pid, fid) => '#/f/' + enc(pid) + '/' + enc(fid);
const projHash = (pid, tab, item) => '#/p/' + enc(pid) + (tab && tab !== 'overview' ? '/' + tab : '') + (item ? '/' + enc(item) : '');
const isFilm = r => r.view === 'film' || r.view === 'doc';

// the state beside a film's name: Viska's turn, the person's turn, or approved
function stateTag(q) {
  if (!q.queue || q.latest == null) return '';
  if (q.latest === 'final') return '<span class="tag ok">' + t('state_final') + '</span>';
  const [k, c] = {'to-process': ['state_make', 'run'], 'to-approve': ['state_review', 'warn'], done: ['state_ok', 'ok']}[q.queue];
  return '<span class="tag ' + c + '">' + t(k, {n: q.queue === 'to-process' ? q.latest + 1 : q.latest}) + '</span>';
}
function stateShort(q) {
  if (!q.queue || q.latest == null) return '';
  const c = {'to-process': 'run', 'to-approve': 'warn', done: 'ok'}[q.queue];
  return '<span class="st ' + c + '">' + (q.queue === 'to-process' ? 'v' + (q.latest + 1) + ' …' : (q.latest === 'final' ? '✓' : 'v' + q.latest + (q.queue === 'done' ? ' ✓' : ''))) + '</span>';
}

// ---------- the frame ----------
function paintSide(r) {
  const letter = (S.heim.name || 'H').trim()[0].toUpperCase();
  const known = new Set(S.projects.map(p => p.id));
  const filmsOf = pid => S.films.filter(f => f.project === pid);
  const filmNav = f => '<a class="nav sub' + (isFilm(r) && r.pid === f.project && r.fid === f.id ? ' on' : '') + '" href="' + filmHash(f.project, f.id) + '" title="' + esc(f.title) + '"><span class="nm">' + esc(f.title) + '</span>' + stateShort(f) + '</a>';
  // The Heim menu at the top left leads back to the glass (open-glass story 3.11: an app takes the whole window,
  // and the person goes back through the Heim menu).
  const glass = S.heim.glass ? '<div class="heimmenu" id="heimmenu"><a href="' + esc(S.heim.glass) + '/#/' + encodeURIComponent(S.heim.heim_id || '') + '">' + t('back_to_heim') + '</a>' +
    '<a href="' + esc(S.heim.glass) + '/">' + t('all_heims') + '</a>' + langPicker() + '</div>' : '<div class="heimmenu" id="heimmenu">' + langPicker() + '</div>';
  // The side is repainted every 20 seconds; an open Heim menu stays open.
  const menuOpen = !!document.querySelector('#heimmenu.on');
  $('#side').innerHTML = '<button type="button" class="brand" id="brand" aria-haspopup="true" aria-expanded="false"><span class="mk">' + (S.heim.logo ? '<img src="' + esc(S.heim.logo) + '" alt="">' : esc(letter)) + '</span><span><b>' + esc(S.heim.name) + '</b><small>' + t('app') + '</small></span><span class="chev">⌄</span></button>' + glass +
    '<a class="nav' + (r.view === 'home' ? ' on' : '') + '" href="#/"><span class="nm">' + t('projects') + '</span><span class="st">' + S.projects.length + '</span></a>' +
    S.projects.map(p => '<a class="nav proj' + (!isFilm(r) && r.pid === p.id ? ' on' : '') + '" href="' + projHash(p.id) + '" title="' + esc(p.name) + '"><span class="nm">' + esc(p.name) + '</span>' + projShort(p) + '</a>' +
      filmsOf(p.id).map(filmNav).join('')).join('') +
    S.films.filter(f => !known.has(f.project)).map(filmNav).join('');
  if (menuOpen) { $('#heimmenu')?.classList.add('on'); $('#brand')?.setAttribute('aria-expanded', 'true'); }
}

document.addEventListener('click', e => {
  const m = document.getElementById('heimmenu'), b = e.target.closest && e.target.closest('#brand');
  if (!m) return;
  if (b) { const on = !m.classList.contains('on'); m.classList.toggle('on', on); b.setAttribute('aria-expanded', String(on)); }
  else if (!e.target.closest('#heimmenu')) m.classList.remove('on');
});

// The language choice: one option per file in static/lang/ (Mårten, 2026-11-19).
function langPicker() {
  const langs = S.heim.langs || [];
  if (langs.length < 2) return '';
  return '<label class="langpick"><span>' + t('language') + '</span><select id="langpick">' +
    langs.map(l => '<option value="' + esc(l.code) + '"' + (l.code === S.heim.lang ? ' selected' : '') + '>' + esc(l.name) + '</option>').join('') + '</select></label>';
}
document.addEventListener('change', e => {
  if (e.target.id !== 'langpick') return;
  try { localStorage.setItem('studio.lang', e.target.value); } catch (err) {}
  location.reload();
});

// ---------- the projects (story 4.2) ----------
const STATUS = {failed: ['st_failed', 'warn'], incoming: ['st_incoming', 'run'], film_make: ['state_make', 'run'], film_review: ['state_review', 'warn'],
  to_make: ['st_to_make', 'warn'], to_approve: ['st_to_approve', 'warn'], to_deliver: ['st_to_deliver', 'ok'], delivered: ['st_delivered', 'ok'], ready: ['st_ready', 'ok']};
function projTag(p) {
  const [k, c] = STATUS[p.status.key] || ['st_ready', 'ok'];
  return '<span class="tag ' + c + '"' + (p.status.film ? ' title="' + esc(p.status.film) + '"' : '') + '>' + t(k, {n: p.status.n}) + '</span>';
}
function projShort(p) {
  const [, c] = STATUS[p.status.key] || ['', 'ok'];
  return '<span class="st ' + c + '">' + ({ok: '✓', run: '…', warn: p.status.n ?? ''}[c]) + '</span>';
}
const plural = (n, one, many) => t(n === 1 ? one : many, {n});
function fmtSize(b) {
  if (!b) return '';
  const u = ['B', 'KB', 'MB', 'GB', 'TB']; let i = 0, x = b;
  while (x >= 1000 && i < u.length - 1) { x /= 1000; i++; }
  return x.toLocaleString(t('_locale'), {maximumFractionDigits: x < 10 && i ? 1 : 0}) + ' ' + u[i];
}
const dateOf = s => s ? new Date(s.length === 10 ? s + 'T12:00' : s).toLocaleDateString(t('_locale'), {day: 'numeric', month: 'short', year: 'numeric'}) : '';
const kindOf = it => t(it.kind === 'photo' ? 'kind_photo' : 'kind_video');
const stars = (n, cls = '') => n ? '<span class="stars ' + cls + '">' + '★'.repeat(n) + '<i>' + '★'.repeat(5 - n) + '</i></span>' : '';
const approvedWho = (by, when) => (by === S.heim.user ? t('approved_you') : t('approved_by_tag', {who: who(by)})) + (when ? ' ' + dayOf(when) : '');

function paintHome() {
  const ps = S.projects;
  $('#main').innerHTML = '<div class="page"><div class="hd"><div><h1>' + t('projects') + '</h1><p>' + esc(S.heim.name) + ' · ' + plural(ps.length, 'projects_one', 'projects_n') + '</p></div></div>' +
    (ps.length ? '<div class="cards">' + ps.map(p => '<a class="card" href="' + projHash(p.id) + '">' +
      (p.poster ? '<img class="pic" loading="lazy" src="' + p.poster + '" alt="">' : '<span class="pic"></span>') +
      '<div class="in"><b>' + esc(p.name) + '</b><div class="row faint">' + [dateOf(p.date), plural(p.counts.media, 'media_one', 'media_n'),
        plural(p.counts.films, 'films_one', 'films_n'), p.counts.deliveries ? plural(p.counts.deliveries, 'deliveries_one', 'deliveries_n') : ''].filter(Boolean).join(' · ') +
      '</div><div class="row">' + projTag(p) + '</div></div></a>').join('') + '</div>'
      : '<div class="empty">' + t('no_projects') + '</div>') + '</div>';
}

function filmCard(f) {
  return '<a class="card" href="' + filmHash(f.project, f.id) + '">' + (f.poster ? '<img class="pic" loading="lazy" src="' + f.poster + '" alt="">' : '<span class="pic"></span>') +
    '<div class="in"><b>' + esc(f.title) + '</b><div class="row">' + stateTag(f) + '<span class="faint">' + plural(f.count, 'versions_one', 'versions_n') + (f.time ? ' · ' + dayOf(f.time) : '') + '</span></div></div></a>';
}
function mediaCard(p, it) {
  const len = it.kind === 'video' && it.duration ? tcs(it.duration) : '';
  return '<a class="card mcard" href="' + projHash(p.id, 'lightbox', it.id) + '"><div class="picw">' +
    (it.poster ? '<img class="pic" loading="lazy" src="' + it.poster + '" alt="">' : '<span class="pic"></span>') +
    (len ? '<span class="len">' + len + '</span>' : '') + (it.favourite ? '<span class="fav" title="' + esc(t('favourite')) + '">★</span>' : '') + '</div>' +
    '<div class="in"><b>' + esc(it.title) + '</b><div class="row faint">' + [kindOf(it), fmtSize(it.size), dateOf(it.recorded)].filter(Boolean).join(' · ') + '</div>' +
    ((it.incoming || it.rating) ? '<div class="row">' + (it.incoming ? '<span class="tag ' + (it.failed ? 'warn' : 'run') + '">' + t(it.failed ? 'ing_failed' : 'ing_on_way') + '</span>' : '') + stars(it.rating) + '</div>' : '') + '</div></a>';
}

function paintProject(r) {
  const p = S.project, c = p.counts;
  const own = {overview: [t('tab_overview'), ''], lightbox: [t('tab_lightbox'), c.media], ingest: [t('tab_ingest'), c.incoming || ''], delivery: [t('tab_delivery'), c.deliveries]};
  const tabs = (S.heim.tabs || Object.keys(own)).map(k => {
    if (own[k]) return [k, ...own[k]];
    const pl = PLUG[k.slice(7)];   // 'plugin:<name>'
    return pl ? [k, esc(pl.label || pl.title), pl.count ? (pl.count(p) ?? '') : ''] : null;
  }).filter(Boolean);
  const head = '<div class="ftop"><div class="tt"><h1>' + esc(p.name) + '</h1><div class="sub">' + [dateOf(p.date), esc(S.heim.name)].filter(Boolean).join(' · ') + '</div></div><div class="act">' + projTag(p) + '</div></div>' +
    '<nav class="tabs">' + tabs.map(([k, l, n]) => '<a class="tab' + (r.tab === k ? ' on' : '') + '" href="' + projHash(p.id, k) + '">' + l + (n !== '' ? '<span class="n">' + n + '</span>' : '') + '</a>').join('') + '</nav>';
  const pl = r.tab.startsWith('plugin:') ? PLUG[r.tab.slice(7)] : null;
  if (pl) {   // a plugin's tab: its paint gives the html, its wire the behaviour; an error shows in the tab, not the studio
    let body;
    try { body = pl.paint ? pl.paint(p, r) : ''; } catch (e) { body = '<p class="faint">' + esc(pl.title + ': ' + e.message) + '</p>'; }
    $('#main').innerHTML = '<div class="page">' + head + '<div class="plugin" data-plugin="' + esc(pl.name) + '">' + (typeof body === 'string' ? body : '') + '</div></div>';
    if (body && typeof body.then === 'function') body.then(h => { const el = $('.plugin'); if (el) { el.innerHTML = h; pl.wire && pl.wire(p, r, el); } });
    else if (pl.wire) try { pl.wire(p, r, $('.plugin')); } catch (e) { toast(pl.title + ': ' + e.message); }
    return;
  }
  const body = r.tab === 'lightbox' ? (r.item ? lbItem(p, r.item) : lightbox(p)) : r.tab === 'ingest' ? ingest(p) : r.tab === 'delivery' ? delivery(p) : overview(p);
  $('#main').innerHTML = '<div class="page">' + head + body + '</div>';
  wireProject(r);
}

function overview(p) {
  const c = p.counts, b = p.brief;
  const brief = '<section class="box"><div class="lbl">' + t('media_brief') + '</div>' + (b ? '<p class="clamp3">' + inline(b.summary) + '</p><a class="more" href="' + projHash(p.id, 'brief') + '">' + t('read_brief') + ' ›</a>'
    : '<p class="faint">' + t('no_brief') + '</p>') + '</section>';
  const tile = (n, l, cls = '', href = '') => '<a class="tile ' + cls + '"' + (href ? ' href="' + href + '"' : '') + '><b>' + n + '</b><span>' + l + '</span></a>';
  const tiles = '<section class="box"><div class="lbl">' + t('at_a_glance') + '</div><div class="tiles">' +
    tile(c.media, t('tile_media', {v: c.video, p: c.photo}), '', projHash(p.id, 'lightbox')) +
    tile(c.incoming, t('tile_incoming'), c.failed ? 'warn' : c.incoming ? 'run' : '', projHash(p.id, 'ingest')) +
    tile(c.films, t('tile_films')) +
    tile(c['to make'], t('dl_to make'), c['to make'] ? 'warn' : '', projHash(p.id, 'delivery')) +
    tile(c['to approve'], t('dl_to approve'), c['to approve'] ? 'warn' : '', projHash(p.id, 'delivery')) +
    tile(c.approved, t('dl_approved'), c.approved ? 'ok' : '', projHash(p.id, 'delivery')) +
    tile(c.delivered, t('dl_delivered'), c.delivered ? 'ok' : '', projHash(p.id, 'delivery')) + '</div></section>';
  const latest = [...p.media].sort((a, b) => String(b.recorded).localeCompare(String(a.recorded))).slice(0, 4);
  return '<div class="ov">' + brief + tiles + '</div>' +
    '<h2 class="h2">' + t('latest_media') + '</h2>' + (latest.length ? '<div class="cards">' + latest.map(it => mediaCard(p, it)).join('') + '</div>' : '<div class="empty">' + t('no_media') + '</div>') +
    (p.films.length ? '<h2 class="h2">' + t('films') + '</h2><div class="cards">' + p.films.map(filmCard).join('') + '</div>' : '');
}

function lightbox(p) {
  const f = S.lbf;
  const show = p.media.filter(it => (f.kind === 'all' || it.kind === f.kind) &&
    (f.status === 'all' || (f.status === 'ready' && !it.incoming) || (f.status === 'incoming' && it.incoming) || (f.status === 'favourite' && it.favourite)));
  const chip = (g, v, l) => '<button class="chip' + (f[g] === v ? ' on' : '') + '" data-g="' + g + '" data-v="' + v + '">' + l + '</button>';
  const bar = '<div class="filters"><div class="chips">' + chip('kind', 'all', t('f_all')) + chip('kind', 'video', t('f_video')) + chip('kind', 'photo', t('f_photo')) + '</div>' +
    '<div class="chips">' + chip('status', 'all', t('f_any')) + chip('status', 'ready', t('f_ready')) + chip('status', 'incoming', t('f_incoming')) + chip('status', 'favourite', t('f_favourite')) + '</div>' +
    '<span class="faint">' + t('showing', {n: show.length, all: p.media.length}) + '</span></div>';
  return bar + (p.media.length ? (show.length ? '<div class="cards">' + show.map(it => mediaCard(p, it)).join('') + '</div>' : '<div class="empty">' + t('none_match') + '</div>')
    : '<div class="empty">' + t('no_media_long') + '</div>');
}

const driveUrl = id => 'https://drive.google.com/file/d/' + enc(id) + '/view';
function stepsList(p, it) {
  if (!it.ingest.length) return '<p class="faint">' + t('no_steps') + '</p>';
  return '<div class="steps">' + it.ingest.map(s => {
    const [c, mark] = {done: ['ok', '✓'], running: ['run', ''], waiting: ['', '…'], failed: ['warn', '!']}[s.status];
    return '<div class="step"><span class="tag ' + c + '">' + (mark ? mark + ' ' : '') + esc(t('step_' + s.step) === 'step_' + s.step ? s.step : t('step_' + s.step)) + '</span>' +
      '<span class="sst faint">' + t('ss_' + s.status) + (s.time ? ' · ' + dayOf(s.time) : '') + '</span>' +
      (s.file ? '<code class="path" title="' + esc(s.file) + '">' + esc(s.file) + '</code>' + (s.found === false ? '<span class="tag warn">' + t('not_found') + '</span>' : '') : '') +
      (s.note ? '<div class="note">' + inline(s.note) + '</div>' : '') + '</div>';
  }).join('') + '</div>';
}

function lbItem(p, iid) {
  const it = p.media.find(x => x.id === iid);
  if (!it) return '<div class="empty">' + t('no_item') + '</div>';
  const i = p.media.indexOf(it), prev = p.media[i - 1], next = p.media[i + 1];
  const src = '/lb/' + enc(p.id) + '/' + enc(it.id) + '/media';
  const ar = it.width && it.height ? it.width + ' / ' + it.height : '16 / 9';
  let stage;
  if (it.play === 'local' || it.play === 'file') {
    stage = it.kind === 'photo' ? '<img class="still" src="' + src + '" alt="">'
      : '<video id="lbvid" controls playsinline preload="metadata" style="--ar:' + ar + '"' + (it.poster ? ' poster="' + it.poster + '"' : '') + ' src="' + src + '"></video>';
  } else {
    stage = '<div class="posterbox" style="--ar:' + ar + '">' + (it.poster ? '<img src="' + it.poster + '" alt="">' : '') +
      '<div class="over"><b>' + t(it.found ? 'too_large' : 'not_in_folder', {size: fmtSize(it.size)}) + '</b>' +
      (it.drive_id ? '<a class="btn ink" href="' + driveUrl(it.drive_id) + '" target="_blank" rel="noopener">▶ ' + t('play_drive') + '</a>' : '<span>' + t('no_drive_id') + '</span>') + '</div></div>';
  }
  const meta = [kindOf(it), it.duration ? tcs(it.duration) : '', it.width ? it.width + '×' + it.height : '', fmtSize(it.size), dateOf(it.recorded)].filter(Boolean).join(' · ');
  const rate = '<div class="rate">' + [1, 2, 3, 4, 5].map(n => '<button class="star' + (n <= it.rating ? ' on' : '') + '" data-v="' + n + '" title="' + n + '">★</button>').join('') +
    '<button class="btn sm favb' + (it.favourite ? ' on' : '') + '" id="fav">' + (it.favourite ? '★ ' : '☆ ') + t('favourite') + '</button></div>';
  const play = [it.play === 'local' ? '<span class="tag ok">' + t('playing_local') + '</span>' : '',
    it.drive_id && it.play !== 'drive' ? '<a class="btn sm" href="' + driveUrl(it.drive_id) + '" target="_blank" rel="noopener">▶ ' + t('play_drive') + '</a>' : ''].filter(Boolean).join(' ');
  const where = '<div class="kv"><code class="path" title="' + esc(it.file) + '">' + esc(it.file) + '</code>' + (it.found ? '' : '<span class="tag warn">' + t('not_found') + '</span>') + '</div>' +
    (it.local ? '<div class="kv"><span class="faint">' + t('local_copy') + '</span> <code class="path">' + esc(it.local) + '</code>' + (it.local_found ? '' : '<span class="tag warn">' + t('not_found') + '</span>') + '</div>' : '');
  const nav = '<div class="lbnav"><a class="btn sm" href="' + projHash(p.id, 'lightbox') + '">‹ ' + t('tab_lightbox') + '</a><span class="faint">' + (i + 1) + ' / ' + p.media.length + '</span>' +
    (prev ? '<a class="btn sm" href="' + projHash(p.id, 'lightbox', prev.id) + '">←</a>' : '') + (next ? '<a class="btn sm" href="' + projHash(p.id, 'lightbox', next.id) + '">→</a>' : '') + '</div>';
  return nav + '<div class="vmain"><div class="player">' + stage + '</div><div class="vside"><div class="vh"><h3>' + esc(it.title) + '</h3></div><div class="faint">' + meta + '</div>' +
    (it.about ? '<p class="about">' + inline(it.about) + '</p>' : '') +
    (play ? '<div class="playrow">' + play + '</div>' : '') +
    '<div class="lbl">' + t('your_rating') + '</div>' + rate +
    '<div class="lbl">' + t('your_note') + '</div><textarea id="lbnote" placeholder="' + esc(t('note_ph')) + '">' + esc(it.note) + '</textarea><div class="faint hint">' + t('note_hint') + '</div>' +
    '<div class="lbl">' + t('where') + '</div>' + where +
    '<div class="lbl">' + t('tab_ingest') + '</div>' + stepsList(p, it) + '</div></div>';
}

function ingest(p) {
  const row = it => {
    const done = it.ingest.filter(s => s.status === 'done').length;
    return '<div class="ing"><a class="ih" href="' + projHash(p.id, 'lightbox', it.id) + '">' + (it.poster ? '<img src="' + it.poster + '" alt="">' : '<span class="ph"></span>') +
      '<div><b>' + esc(it.title) + '</b><div class="faint">' + kindOf(it) + ' · ' + t('steps_done', {n: done, all: it.ingest.length}) + '</div></div></a>' + stepsList(p, it) + '</div>';
  };
  const queue = p.media.filter(it => it.incoming);
  return '<h2 class="h2 first">' + t('queue') + '</h2>' + (queue.length ? queue.map(row).join('') : '<div class="empty glad">' + t('queue_empty') + '</div>') +
    (p.media.length ? '<h2 class="h2">' + t('all_media_steps', {n: p.media.length}) + '</h2>' + p.media.filter(it => !it.incoming).map(row).join('') : '') +
    '<p class="faint hint">' + t('ingest_hint') + '</p>';
}

function delivery(p) {
  if (!p.deliveries.length) return '<div class="empty">' + t('no_deliveries') + '</div>';
  const cls = {'to make': 'warn', 'to approve': 'warn', approved: 'ok', delivered: 'ok'};
  const row = d => {
    const status = d.status === 'approved' && d.approved_by ? approvedWho(d.approved_by, d.approved_at) : d.status === 'approved' && d.from_review ? t('approved_in_studio', {n: d.version})
      : d.status === 'delivered' && d.delivered_at ? t('delivered_on', {d: dayOf(d.delivered_at)}) : t('dl_' + d.status);
    const film = d.film ? (S.films.find(f => f.project === p.id && f.id === d.film) ? '<a class="btn sm" href="' + filmHash(p.id, d.film) + '">' + t('open_film') + (d.version ? ' · v' + esc(d.version) : '') + '</a>'
      : '<span class="faint">' + esc(d.film) + (d.version ? ' v' + esc(d.version) : '') + '</span>') : '';
    const where = (d.file ? '<div class="kv"><code class="path" title="' + esc(d.file) + '">' + esc(d.file) + '</code>' + (d.found ? '<span class="tag ok">' + t('in_folder') + '</span>' : '<span class="tag warn">' + t('not_found') + '</span>') + '</div>' : '') +
      (d.drive_id ? '<a class="btn sm" href="' + driveUrl(d.drive_id) + '" target="_blank" rel="noopener">▶ ' + t('open_drive') + '</a>' : '') +
      (d.link ? ' <a class="btn sm" href="' + esc(d.link) + '" target="_blank" rel="noopener">' + t('open_link') + '</a>' : '');
    return '<div class="dl"><div class="dt"><b>' + esc(d.title) + '</b><div class="faint">' + [d.channel, d.format].filter(Boolean).map(esc).join(' · ') + '</div>' +
      (d.source ? '<div class="muted small">' + esc(d.source) + '</div>' : '') + (d.note ? '<div class="muted small">' + inline(d.note) + '</div>' : '') + '</div>' +
      '<div class="dw"><span class="tag ' + cls[d.status] + '">' + esc(status) + '</span>' + film + where + '</div></div>';
  };
  return ['to approve', 'approved', 'to make', 'delivered'].map(s => {
    const ds = p.deliveries.filter(d => d.status === s);
    return ds.length ? '<h2 class="h2' + (s === 'to approve' ? ' first' : '') + '">' + t('dl_' + s) + ' <span class="faint">' + ds.length + '</span></h2><div class="dls">' + ds.map(row).join('') + '</div>' : '';
  }).join('');
}

const postLb = (pid, e) => api('/api/projects/' + enc(pid) + '/events', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(e)});
function wireProject(r) {
  const p = S.project;
  $$('.chip').forEach(c => c.onclick = () => { S.lbf[c.dataset.g] = c.dataset.v; paintProject(r); });
  if (!r.item) return;
  const it = p.media.find(x => x.id === r.item);
  if (!it) return;
  const save = async (e, after, msg) => {
    try { await postLb(p.id, {item: it.id, ...e}); } catch (err) { return toast(t('send_fail', {e: err.message})); }
    after(); toast(msg);
  };
  $$('.star').forEach(b => b.onclick = () => { const v = +b.dataset.v === it.rating ? 0 : +b.dataset.v;
    save({type: 'rate', value: v}, () => { it.rating = v; paintProject(r); }, v ? t('rated', {n: v}) : t('rating_cleared')); });
  const fav = $('#fav');
  if (fav) fav.onclick = () => { const v = !it.favourite; save({type: 'favourite', value: v}, () => { it.favourite = v; paintProject(r); }, t(v ? 'fav_on' : 'fav_off')); };
  const note = $('#lbnote');
  if (note) note.onchange = () => { const text = note.value.trim(); save({type: 'note', text}, () => { it.note = text; }, t('note_saved')); };
}

async function paintBrief(r) {
  let d; try { d = await api('/api/projects/' + enc(r.pid) + '/brief'); } catch (e) { d = {text: '# ' + t('media_brief') + '\n\n' + e.message}; }
  $('#main').innerHTML = '<div class="page"><a class="btn sm back" href="' + projHash(r.pid) + '">‹ ' + t('back', {name: S.project ? S.project.name : ''}) + '</a><div class="mdv">' + md(d.text) + '</div></div>';
  $('#main').scrollTop = 0;
}

// ---------- one film ----------
function accOpen(q, k) {
  if (!S.acc || S.acc.key !== filmKey(q)) S.acc = {key: filmKey(q), open: new Set([q.versions.length ? 'versions' : 'sections'])};
  return S.acc.open.has(k);
}
const acc = (q, k, title, sub, body, right = '') => '<section class="acc' + (accOpen(q, k) ? ' open' : '') + '" data-k="' + k + '"><div class="acch"><span class="chev">›</span><h2>' + title + '</h2><span class="faint">' + sub + '</span>' + right + '</div><div class="accb">' + body + '</div></section>';

function busy() {
  const v = $('#vid') || $('#lbvid'), a = document.activeElement;
  return !!(v && !v.paused) || !!(a && a.tagName === 'TEXTAREA');
}

function approveBtn(q) {
  const latest = q.versions.find(v => v.n === q.latest);
  if (!latest || latest.n === 'final') return '';
  if (latest.approved) return '<span class="btn sm okb" id="approve" data-v="0" title="' + esc(approvedBy(latest.approved) + ' ' + dayOf(latest.approved.time) + '. ' + t('click_undo')) + '">✓ ' + t('approved_btn', {n: latest.n}) + '</span>';
  return '<button class="btn sm" id="approve" data-v="1"' + (latest.file ? '' : ' disabled title="' + esc(t('not_here', {n: latest.n})) + '"') + '>' + t('approve', {n: latest.n}) + '</button>';
}

function paintFilm() {
  const q = S.film, vs = q.versions, key = filmKey(q);
  const old = $('#vid'); if (old && old.currentTime) S.vt = {key, n: S.ver, t: old.currentTime};
  if (S.verOf !== key || !vs.find(v => v.n === S.ver)) { S.ver = q.latest; S.verOf = key; }
  const v = vs.find(x => x.n === S.ver);
  const head = '<div class="ftop"><div class="tt"><h1>' + esc(q.title) + '</h1><div class="sub">' +
    (S.projects.some(p => p.id === q.project) ? '<a href="' + projHash(q.project) + '">‹ ' + esc(q.project_name) + '</a>' : esc(q.project_name)) + ' · <span title="' + esc(q.folder) + '">' + esc(q.name) + '</span></div></div>' +
    '<div class="act">' + stateTag(q) + (vs.length && q.latest !== 'final' ? '<button class="btn ink" id="make">' + t('produce') + '</button>' : '') + '</div></div>';
  let versions = '';
  if (v) {
    const isLatest = v.n === q.latest, fb = (v.feedback || {}).text || '';
    const src = '/media/' + enc(q.project) + '/' + enc(q.id) + '/' + enc(v.n);
    const ar = v.width && v.height ? v.width + ' / ' + v.height : '16 / 9';
    const player = v.file ? '<video id="vid" controls playsinline preload="metadata" style="--ar:' + ar + '" poster="/poster/' + enc(q.project) + '/' + enc(q.id) + '/' + enc(v.n) + '" src="' + src + '"></video>'
      : '<div class="none"><b>' + t('not_here', {n: v.n}) + '</b><span class="faint">' + t('not_here_sub') + '</span></div>';
    const meta = [whenOf(v.time), v.duration ? tcs(v.duration) : '', v.width ? v.width + '×' + v.height : ''].filter(Boolean).join(' · ');
    const sc = v.sections_changed, list = v.changes && v.changes.length ? v.changes.map(c => '<li>' + inline(c) + '</li>').join('')
      : sc && sc.length ? sc.map(c => '<li><b>' + esc(c.title) + '</b><span class="k ' + c.kind + '">' + (c.kind === 'dropped' ? t('dropped') : (c.kind === 'new' ? t('new') + ' · ' : '') + esc(c.version || '')) + '</span>' + (c.note ? '<p>' + esc(c.note) + '</p>' : '') + '</li>').join('')
      : '<li class="faint">' + t(sc && !sc.length ? 'first_version' : 'no_record') + '</li>';
    const side = '<div class="vside"><div class="vh"><h3>' + esc(v.label) + '</h3>' + (isLatest ? '<span class="tag">' + t('latest') + '</span>' : '') +
      (v.approved ? '<span class="tag ok">' + esc(approvedBy(v.approved)) + '</span>' : '') + '</div><div class="faint">' + meta + '</div>' +
      (v.asked ? '<div class="lbl">' + t('asked') + '</div><p class="asked">' + esc(v.asked) + '</p>' : '') +
      '<div class="lbl">' + t('changed') + '</div><ul class="chg">' + list + '</ul>' +
      '<div class="lbl">' + t('feedback_on', {n: v.label}) + '</div><textarea id="feed" placeholder="' + esc(t('fb_ph')) + '">' + esc(fb) + '</textarea>' +
      '<div class="faint hint">' + (isLatest ? t('fb_hint_latest') : t('fb_hint_old', {n: q.latest})) + '</div></div>';
    const car = '<div class="car">' + vs.map(x => '<div class="vc' + (x.n === v.n ? ' on' : '') + '" data-n="' + esc(x.n) + '">' +
      (x.file ? '<img loading="lazy" src="/poster/' + enc(q.project) + '/' + enc(q.id) + '/' + enc(x.n) + '" alt="">' : '<div class="none">' + t('not_here_short') + '</div>') +
      '<div class="vcl"><b>' + esc(x.label) + '</b><span class="faint">' + dayOf(x.time) + '</span>' + (x.approved ? '<span class="ok" title="' + esc(approvedBy(x.approved)) + '">✓</span>' : (x.feedback || {}).text ? '<i title="' + esc(t('has_feedback')) + '">●</i>' : '') + '</div></div>').join('') + '</div>';
    const latest = vs.find(x => x.n === q.latest) || vs[0];
    versions = acc(q, 'versions', t('versions'), t(vs.length === 1 ? 'versions_one' : 'versions_n', {n: vs.length}) + ' · ' + t('latest').toLowerCase() + ' ' + esc(latest.label) + ' · ' + dayOf(latest.time),
      car + '<div class="vmain"><div class="player">' + player + '</div>' + side + '</div>', approveBtn(q));
  } else {
    versions = acc(q, 'versions', t('versions'), t('no_versions'), '<div class="empty">' + t('no_versions_long') + '</div>');
  }
  // the sections in the film's order; what changed in the version shown is marked
  const here = new Set(((v && v.sections_changed) || []).map(c => c.section));
  const sinceN = q.sections.filter(s => s.changed_since_reviewed).length;
  const sections = q.sections.length ? acc(q, 'sections', t('sections'), t('sections_n', {n: q.sections.length}) + (q.reviewed && sinceN ? ' · ' + t('changed_since_n', {n: sinceN, r: q.reviewed}) : ''),
    '<div class="secs">' + q.sections.map((s, i) => '<div class="srow' + (s.kind === 'card' ? ' card-kind' : '') + (here.has(s.name) ? ' here' : '') + (S.open.has(key + '/' + s.name) ? ' open' : '') + '" data-s="' + esc(s.name) + '">' +
      '<span class="sn">' + String(i + 1).padStart(2, '0') + '</span><div class="ti"><b>' + esc(s.title) + '</b>' + (s.says ? '<div class="says">' + esc(s.says) + '</div>' : '') + '</div>' +
      '<div class="meta">' + (here.has(s.name) ? '<span class="tag warn">' + t('in_version', {n: v.label}) + '</span>' : '') +
      (s.changed_since_reviewed ? '<span class="dot" title="' + esc(t('changed_since', {n: q.reviewed})) + '"></span>' : '') +
      (s.status ? '<span class="tag">' + esc(s.status) + '</span>' : '') + '<span class="ver">' + esc(s.version) + '</span></div>' +
      (s.history.length ? '<ul class="hist">' + s.history.map(h => '<li>' + esc(h) + '</li>').join('') + '</ul>' : '') + '</div>').join('') + '</div>') : '';
  const docs = q.docs.length ? acc(q, 'docs', t('docs'), t('docs_n', {n: q.docs.length}),
    '<div class="docs">' + q.docs.map(d => '<a class="doc" href="' + filmHash(q.project, q.id) + '/doc/' + enc(d.file) + '"><span>' + esc(d.title) + '</span><span class="faint">' + esc(d.file) + '</span></a>').join('') + '</div>') : '';
  $('#main').innerHTML = '<div class="page">' + head + versions + sections + docs + '</div>';
  wireFilm();
}

function wireFilm() {
  const q = S.film, key = filmKey(q), latest = q.versions.find(v => v.n === q.latest);
  $$('.acch').forEach(h => h.onclick = e => {
    if (e.target.closest('#approve')) return;
    const s = h.parentElement, open = s.classList.toggle('open');
    S.acc.open[open ? 'add' : 'delete'](s.dataset.k);
  });
  $$('.vc').forEach(c => c.onclick = () => { const n = c.dataset.n; S.ver = /^\d+$/.test(n) ? +n : n; paintFilm(); });
  $$('.srow').forEach(r => r.onclick = () => { const k = key + '/' + r.dataset.s; r.classList.toggle('open') ? S.open.add(k) : S.open.delete(k); });
  const vid = $('#vid'), fb = $('#feed');
  if (vid && S.vt && S.vt.key === key && S.vt.n === S.ver) { const at = S.vt.t; vid.addEventListener('loadedmetadata', () => { vid.currentTime = at; }, {once: true}); }
  if (fb) {
    fb.onfocus = () => {
      if (!vid || !vid.currentTime) return;
      vid.pause();
      const at = tcs(vid.currentTime), lines = fb.value.split('\n'), last = lines[lines.length - 1];
      if (last.startsWith(at)) return;
      fb.value += (fb.value && last.trim() ? '\n' : '') + at + ' ';
      setTimeout(() => { fb.selectionStart = fb.selectionEnd = fb.value.length; }, 0);
    };
    fb.onchange = async () => {
      const text = fb.value.trim(), v = q.versions.find(x => x.n === S.ver);
      try { await post(q, {type: 'feedback', version: S.ver, text}); } catch (e) { return toast(t('send_fail', {e: e.message})); }
      v.feedback = {text, by: S.heim.user, time: new Date().toISOString()};
      toast(t('saved', {n: v.label}));
      const l = $('.vc[data-n="' + S.ver + '"] .vcl'); if (l && text && !l.querySelector('i, .ok')) l.insertAdjacentHTML('beforeend', '<i>●</i>');
    };
  }
  const ap = $('#approve');
  if (ap) ap.onclick = async e => {
    e.stopPropagation();
    if (ap.disabled) return;
    const value = ap.dataset.v === '1';
    try { await post(q, {type: 'approve', version: latest.n, value}); } catch (err) { return toast(t('send_fail', {e: err.message})); }
    latest.approved = value ? {by: S.heim.user, time: new Date().toISOString()} : null;
    q.queue = value ? 'done' : 'to-approve';
    syncList(q); paintFilm(); toast(t(value ? 'appr_done' : 'appr_undone', {n: latest.n}));
  };
  const mk = $('#make');
  if (mk) mk.onclick = async () => {
    if (fb && document.activeElement === fb) fb.blur();
    const text = ((latest.feedback || {}).text || '').trim();
    if (!text) return toast(t('write_first', {n: latest.n}));
    try { await post(q, {type: 'make', version: latest.n, feedback: text}); } catch (e) { return toast(t('send_fail', {e: e.message})); }
    q.queue = 'to-process'; syncList(q); paintFilm(); toast(t('queued', {n: latest.n + 1}));
  };
}
function syncList(q) {
  const f = S.films.find(x => filmKey(x) === filmKey(q));
  if (f) { f.queue = q.queue; paintSide(route()); }
}

async function paintDoc(r) {
  const q = S.film;
  let d; try { d = await api('/api/films/' + enc(r.pid) + '/' + enc(r.fid) + '/doc/' + enc(r.doc)); } catch (e) { d = {text: '# ' + r.doc + '\n\n' + e.message}; }
  $('#main').innerHTML = '<div class="page"><a class="btn sm back" href="' + filmHash(r.pid, r.fid) + '">‹ ' + t('back', {name: q ? q.title : ''}) + '</a><div class="mdv">' + md(d.text) + '</div></div>';
  $('#main').scrollTop = 0;
}

// ---------- the chat with Viska, about the film the person has open ----------
function paintChat() {
  const r = route(), q = isFilm(r) ? S.film : null;
  let el = $('#chat');
  if (!el) { el = document.createElement('div'); el.id = 'chat'; document.body.appendChild(el); }
  const talk = q ? q.talk : [];
  const replies = talk.filter(e => e.by === 'viska').length, k = q ? filmKey(q) : '';
  const unseen = q && S.seen[k] !== undefined && replies > S.seen[k] && !S.chat;
  if (S.chat || S.seen[k] === undefined) S.seen[k] = replies;
  const panel = S.chat ? '<div class="cpanel"><div class="chd"><span class="orb"></span><div><b>Viska</b><small>' + esc(q ? t('chat_where', {name: q.title}) : t('chat_none')) + '</small></div><span class="x" id="cx" title="' + esc(t('close')) + '">×</span></div>' +
    '<div class="cbody" id="cbody">' + (talk.length ? talk.map(e => '<div class="bub' + (e.by === 'viska' ? '' : ' me') + '">' + (e.quote ? '<div class="q">' + esc(e.quote) + '</div>' : '') + esc(e.text) +
      '<div class="m">' + esc(who(e.by)) + ' · ' + whenOf(e.time) + '</div></div>').join('') : '<div class="cempty">' + (q ? t('chat_empty') : t('chat_none')) + '</div>') + '</div>' +
    (q ? '<div class="cbar"><textarea id="cmsg" placeholder="' + esc(t('chat_ph')) + '"></textarea><button class="btn ink" id="csend">' + t('send') + '</button></div>' : '') + '</div>' : '';
  el.innerHTML = panel + '<span class="fab" id="cfab" title="' + esc(t('talk')) + '"><span class="orb"></span>Viska' + (unseen ? '<i class="new"></i>' : '') + '</span>';
  $('#cfab').onclick = () => { S.chat = !S.chat; paintChat(); if (S.chat && $('#cmsg')) $('#cmsg').focus(); };
  if (!S.chat) return;
  $('#cx').onclick = () => { S.chat = false; paintChat(); };
  const b = $('#cbody'); b.scrollTop = b.scrollHeight;
  const m = $('#cmsg');
  if (!m) return;
  const send = async () => {
    const text = m.value.trim(); if (!text) return;
    const vid = $('#vid');
    try { await post(q, {type: 'ask', text, context: {hash: location.hash, version: S.ver, at: vid && vid.currentTime ? tcs(vid.currentTime) : undefined}}); }
    catch (e) { return toast(t('send_fail', {e: e.message})); }
    q.talk.push({time: new Date().toISOString(), by: S.heim.user, type: 'ask', text});
    toast(t('sent')); paintChat(); $('#cmsg') && $('#cmsg').focus();
  };
  m.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } if (e.key === 'Escape') { S.chat = false; paintChat(); } };
  $('#csend').onclick = send;
}

// ---------- start, navigate, and pick up what Viska writes ----------
async function loadFilm(r) {
  S.film = await api('/api/films/' + enc(r.pid) + '/' + enc(r.fid));
}
async function loadProject(pid) {
  S.project = await api('/api/projects/' + enc(pid));
}
async function render() {
  const r = route();
  if (isFilm(r) && (!S.film || S.film.project !== r.pid || S.film.id !== r.fid)) {
    try { await loadFilm(r); } catch (e) { S.film = null; location.hash = '#/'; return; }
  }
  if ((r.view === 'project' || r.view === 'brief') && (!S.project || S.project.id !== r.pid || r.view === 'project')) {
    try { await loadProject(r.pid); } catch (e) { S.project = null; location.hash = '#/'; return; }
  }
  paintSide(r);
  if (r.view === 'home') paintHome();
  else if (r.view === 'project') { paintProject(r); $('#main').scrollTop = 0; }
  else if (r.view === 'brief') await paintBrief(r);
  else if (r.view === 'doc') await paintDoc(r);
  else paintFilm();
  paintChat();
  const it = r.item && S.project ? S.project.media.find(x => x.id === r.item) : null;
  document.title = (isFilm(r) && S.film ? S.film.title + ' · ' : !isFilm(r) && r.view !== 'home' && S.project ? (it ? it.title + ' · ' : '') + S.project.name + ' · ' : '') + t('app');
}
async function poll() {
  const r = route();
  if (r.view === 'home') {
    try { [S.projects, S.films] = await Promise.all([api('/api/projects'), api('/api/films')]); if (route().view === 'home') { paintSide(r); paintHome(); } } catch (e) {}
    return;
  }
  if (r.view === 'project' || r.view === 'brief') {
    if (!S.project || busy()) return;
    try {
      const {stamp} = await api('/api/projects/' + enc(r.pid) + '/stamp');
      if (stamp === S.project.stamp) return;
      await loadProject(r.pid);
      if (busy() || route().pid !== r.pid) return;
      if (route().view === 'project') paintProject(route());
    } catch (e) {}
    return;
  }
  if (!S.film || busy()) return;
  try {
    const {stamp} = await api('/api/films/' + enc(r.pid) + '/' + enc(r.fid) + '/stamp');
    if (stamp === S.film.stamp) return;
    await loadFilm(r);
    const f = S.films.find(x => filmKey(x) === filmKey(S.film)); if (f) { f.queue = S.film.queue; f.latest = S.film.latest; f.count = S.film.count; }
    if (busy()) return;
    paintSide(r); if (r.view === 'film') paintFilm(); paintChat();
  } catch (e) {}
}
// ---------- plugins (story 5.11) ----------
// A plugin is the Heim's own part of the studio, in customizations/apps/viska-studio/plugins/<name>/. Its script calls
// Studio.register({name, label?, count?(project), paint(project, route) -> html or a promise of it, wire?(project, route, el)}).
// Its server part, when it has one, answers on /api/plugins/<name>/<project>/<rest>.
const PLUG = {};
window.Studio = {
  register(def) { if (def && def.name && PLUG[def.name]) Object.assign(PLUG[def.name], def); },
  api: (u, o) => api(u, o), call: (name, pid, rest = '', o) => api('/api/plugins/' + enc(name) + '/' + enc(pid) + rest, o),
  t, esc, enc, toast, state: S, repaint: () => render(),
};
async function loadPlugins() {
  for (const pl of S.heim.plugins || []) {
    PLUG[pl.name] = {...pl};
    if (!pl.script) continue;
    await new Promise(ok => { const sc = document.createElement('script'); sc.src = pl.script; sc.onload = ok;
      sc.onerror = () => { toast(pl.title + ': ' + t('plugin_failed')); ok(); }; document.head.appendChild(sc); });
  }
}

async function start() {
  document.getElementById('app').innerHTML = '<div class="shell"><aside class="side" id="side"></aside><main class="main" id="main"></main></div>';
  S.heim = await api('/api/heim');
  // The person's own choice of language wins over the Heim's default, and is kept in this browser.
  let chosen = null; try { chosen = localStorage.getItem('studio.lang'); } catch (e) {}
  if (chosen && (S.heim.langs || []).some(l => l.code === chosen)) S.heim.lang = chosen;
  S.L = await api('/lang/' + S.heim.lang + '.json');
  if (S.heim.app_name) S.L.app = S.heim.app_name;
  document.documentElement.lang = S.heim.lang;
  await loadPlugins();
  [S.projects, S.films] = await Promise.all([api('/api/projects'), api('/api/films')]);
  window.addEventListener('hashchange', render);
  await render();
  setInterval(poll, 20000);
}
start().catch(e => { document.getElementById('app').innerHTML = '<div class="page"><h1>Viska Studio</h1><p>' + esc(e.message) + '</p></div>'; });
