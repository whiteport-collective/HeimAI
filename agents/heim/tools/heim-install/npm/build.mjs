// Copies into the package what it carries beside bin/: install.py and screens.json from the tool, machine.py from the
// machine tool, and firstrun's locales, as firstrun's build copies the tool's files (warm-welcome PRD, Repository
// Structure). Run by `npm pack` (prepack); nothing is fetched and run from a web page (NFR2).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const TOOL = path.dirname(HERE);

function locales() {
  for (let d = HERE; d !== path.dirname(d); d = path.dirname(d)) {
    const p = path.join(d, 'warm-welcome', 'firstrun', 'locales');
    if (fs.existsSync(p)) return p;
  }
  throw new Error("firstrun's locales were not found above " + HERE);
}

fs.copyFileSync(path.join(TOOL, 'install.py'), path.join(HERE, 'install.py'));
fs.copyFileSync(path.join(TOOL, 'screens.json'), path.join(HERE, 'screens.json'));
fs.copyFileSync(path.join(path.dirname(TOOL), 'machine', 'machine.py'), path.join(HERE, 'machine.py'));
fs.rmSync(path.join(HERE, 'locales'), { recursive: true, force: true });
fs.mkdirSync(path.join(HERE, 'locales'));
for (const f of fs.readdirSync(locales()).filter(f => f.endsWith('.json'))) {
  fs.copyFileSync(path.join(locales(), f), path.join(HERE, 'locales', f));
}
console.log('built: install.py, screens.json, machine.py, locales/');
