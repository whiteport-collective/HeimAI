# HeimAI — instructions for all AI agents

Applies to every agent working in this repo: Claude, Copilot, Codex and others.

## What this repo is

The public source of Heim: the released parts that Heims inherit, and the documentation. It is not a Heim, and nothing in progress goes here, because every Heim syncs from it. Development happens in a separate private repo and reaches this one only as a release.

## Policy

- **Public.** Nothing private and no client material: no real client or partner names, no personal email addresses, nothing about anyone's finances, health or family. Use fictional examples.
- **No secrets in any file.** Keys live in Bitwarden. A file may name the Bitwarden item, never the value.
- **Only what is released.** Each part has its own folder, named after it (`watchdog/`), and is released with a tag `<part>-v<version>` (semver; 0.x while experimental).
- **Nothing is done until it is documented.** A release updates `docs/` and `CHANGELOG.md` (under Unreleased) in the same commit. Guides are markdown in `docs/`; the website builds its pages from them.
- **The one who made the change decides when it goes out.** After a release, ask whether it should go out to every Heim; on a yes, start the sync on GitHub. Never push into another repo without that yes.
- **Every rule lives in one place.** Link to it; do not repeat it.
- **English** for all files. Folder and file names in lowercase.
- Push only when asked.

## Where things are

- Documentation conventions: [docs/_style-guide.md](docs/_style-guide.md).
- The process file format and the runner: [docs/reference/process-files.md](docs/reference/process-files.md).

## Running and verifying

- The runner: `node watchdog/heim-run.mjs --root <a heim folder> --dry` prints every process and its status without writing.
- The agents: `python agents/heim/tools/capability-lint/lint.py agents` checks every agent and capability against the conventions; `python agents/heim/tools/heim-sync/sync.py --heim <a heim folder> --from agents` prints what a sync into that Heim would change, without writing.
