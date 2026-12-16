#!/usr/bin/env node
// cv-render: an application's HTML to PDF (always) and Word (on request).
// Usage: node render.cjs <file.html> [--pdf [out.pdf]] [--docx [out.docx]] [--modules <dir>]
// With neither --pdf nor --docx, writes the PDF beside the HTML.
// See tool.md.
'use strict';
const fs = require('fs');
const path = require('path');
const { createRequire } = require('module');
const { spawnSync } = require('child_process');

function args(argv) {
  const a = { html: null, pdf: null, docx: null, modules: [] };
  for (let i = 0; i < argv.length; i++) {
    const v = argv[i];
    const next = () => (argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : '');
    if (v === '--pdf') a.pdf = next();
    else if (v === '--docx') a.docx = next();
    else if (v === '--modules') a.modules.push(argv[++i]);
    else if (!a.html) a.html = v;
  }
  if (!a.html) {
    console.error('Usage: node render.cjs <file.html> [--pdf [out.pdf]] [--docx [out.docx]] [--modules <dir>]');
    process.exit(2);
  }
  a.html = path.resolve(a.html);
  if (!fs.existsSync(a.html)) { console.error('No such file: ' + a.html); process.exit(2); }
  const base = a.html.replace(/\.html?$/i, '');
  if (a.pdf === null && a.docx === null) a.pdf = '';
  if (a.pdf === '') a.pdf = base + '.pdf';
  if (a.docx === '') a.docx = base + '.docx';
  return a;
}

// puppeteer is looked up in the given folders (the person's style folder first), then beside this tool.
function loadPuppeteer(dirs) {
  for (const d of [...dirs, __dirname]) {
    try { return createRequire(path.join(path.resolve(d), 'x.js'))('puppeteer'); } catch (e) { /* next */ }
  }
  console.error('puppeteer not found. Install it once: npm i puppeteer (in ' + __dirname + '), or pass --modules <a folder that has it>.');
  process.exit(3);
}

function countPages(buf) {
  const m = buf.toString('latin1').match(/\/Type\s*\/Page(?!s)/g);
  return m ? m.length : 0;
}

async function pdf(a) {
  const puppeteer = loadPuppeteer(a.modules);
  const browser = await puppeteer.launch({ headless: true, args: ['--no-sandbox'] });
  try {
    const page = await browser.newPage();
    await page.goto('file:///' + a.html.replace(/\\/g, '/'), { waitUntil: 'networkidle0', timeout: 60000 });
    await page.evaluate(() => document.fonts && document.fonts.ready);
    const missing = await page.evaluate(() =>
      Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src')));
    const buf = await page.pdf({ path: a.pdf, printBackground: true, preferCSSPageSize: true });
    console.log(`PDF: ${a.pdf} (${countPages(Buffer.from(buf))} pages)`);
    if (missing.length) console.log('Images that did not load: ' + missing.join(', '));
  } finally {
    await browser.close();
  }
}

// Word: a real conversion, never an altChunk (many readers and applicant tracking systems show those as empty).
function docx(a) {
  const out = path.resolve(a.docx);
  if (fs.existsSync(out)) fs.unlinkSync(out);
  let r;
  if (process.platform === 'win32') {
    const ps = `$ErrorActionPreference='Stop'; $w = New-Object -ComObject Word.Application; $w.Visible = $false; ` +
      `try { $d = $w.Documents.Open('${a.html.replace(/'/g, "''")}', $false, $true); ` +
      // Word links the images of an HTML file; embed them, or they vanish when the file is sent.
      `foreach ($s in @($d.InlineShapes)) { if ($s.LinkFormat) { $s.LinkFormat.SavePictureWithDocument = $true; $s.LinkFormat.BreakLink() } }; ` +
      `foreach ($s in @($d.Shapes)) { if ($s.LinkFormat) { $s.LinkFormat.SavePictureWithDocument = $true; $s.LinkFormat.BreakLink() } }; ` +
      `$d.SaveAs2('${out.replace(/'/g, "''")}', 16); $d.Close($false) } finally { $w.Quit() }`;
    r = spawnSync('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', ps], { encoding: 'utf8' });
  } else if (process.platform === 'darwin') {
    r = spawnSync('textutil', ['-convert', 'docx', a.html, '-output', out], { encoding: 'utf8' });
  }
  if (!fs.existsSync(out)) {
    r = spawnSync('soffice', ['--headless', '--convert-to', 'docx', '--outdir', path.dirname(out), a.html], { encoding: 'utf8' });
    const made = a.html.replace(/\.html?$/i, '.docx');
    if (fs.existsSync(made) && made !== out) fs.renameSync(made, out);
  }
  if (!fs.existsSync(out)) {
    console.error('Word file not written: needs Microsoft Word (Windows), textutil (macOS) or LibreOffice (soffice).' +
      (r && r.stderr ? '\n' + r.stderr.trim() : ''));
    process.exit(4);
  }
  console.log(`Word: ${out}`);
}

(async () => {
  const a = args(process.argv.slice(2));
  if (a.pdf) await pdf(a);
  if (a.docx) docx(a);
})().catch(e => { console.error(e && e.message ? e.message : e); process.exit(1); });
