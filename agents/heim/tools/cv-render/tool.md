---
name: cv-render
source: heim
type: script
status: built 2026-11-14
description: Renders an application's HTML (a CV, a letter) to PDF, and to Word on request, and reports the page count and any image that did not load. The HTML stays the only source; the PDF and the Word file are made from it every time it changes.
used_by: [apply]
apps: [node, puppeteer, microsoft-word or textutil or libreoffice (only for Word)]
version: 0.1.0
---

# Tool: cv-render

```text
node render.cjs <file.html> [--pdf [out.pdf]] [--docx [out.docx]] [--modules <dir>]
```

| Option | What it does |
|---|---|
| (none) | Writes the PDF beside the HTML, same name |
| `--pdf [out]` | The PDF, A4 from the stylesheet's `@page`, backgrounds printed |
| `--docx [out]` | A Word file, converted for real (below) |
| `--modules <dir>` | A folder where `puppeteer` can be found; repeat for more. The skill passes the folder of the person's stylesheet, where their earlier renderer usually has it |

Prints `PDF: <path> (<n> pages)`, and `Images that did not load: …` when an image path is wrong.

## How

- **PDF:** puppeteer opens the HTML from disk (so relative fonts and images load), waits for the fonts, and prints with the page size the CSS gives. The page count is read from the PDF.
- **Word:** a real conversion, never an `altChunk` wrapper, which many readers and applicant tracking systems show as an empty document. Microsoft Word through COM on Windows, `textutil` on macOS, LibreOffice (`soffice`) anywhere. Word does not lay out CSS grids, so the Word file is linear: right for a form that wants Word, not for the eye.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Done |
| 2 | Wrong arguments, or no such HTML |
| 3 | puppeteer not found; install it once (`npm i puppeteer` here) or pass `--modules` |
| 4 | No converter for Word on this computer |
