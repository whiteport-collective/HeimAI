# Import report: Taste, visual quality for what agents build

2026-11-11, https://github.com/Leonxlnx/taste-skill at `f6b7657`

## Taken

| From | To | Files | KB |
|---|---|---|---|
| `skills/taste-skill/SKILL.md` | `skills/design-taste-frontend/SKILL.md` | 1 | 30 |
| `skills/taste-skill/references` | `skills/design-taste-frontend/references` | 22 | 402 |
| `LICENSE` | `skills/design-taste-frontend/LICENSE` | 1 | 1 |
| `skills/taste-skill/scripts` | `tools/taste-kit/scripts` | 12 | 1,542 |
| `skills/taste-skill/assets` | `tools/taste-kit/assets` | 1594 | 33,823 |
| `skills/taste-skill/library` | `tools/taste-kit/library` | 2 | 68 |
| `LICENSE` | `tools/taste-kit/LICENSE` | 1 | 1 |

## Not taken

- `README.md, CHANGELOG.md, assets/, examples/`: the repo's own marketing and history, not part of the skill
- `install.sh, .claude-plugin/, .codex-plugin/, .agents/`: Taste's own installers; heim-sync puts the pointers in place instead
- `tests/, .github/`: Taste's own tests of its kit

## Applied

- front matter `hooks` of `skills/design-taste-frontend/SKILL.md` moved to `dependencies/taste-gate-hook.md`
- front matter `metadata` set in `skills/design-taste-frontend/SKILL.md`
- split `## 6. Never` out of `skills/design-taste-frontend/SKILL.md` into `guardrails/taste-never.md`
- corrected `skills/design-taste-frontend/SKILL.md`: the kit lies in the tools layer, so every `<skill>/scripts` and `<skill>/assets` path in the skill points there
- corrected `skills/design-taste-frontend/SKILL.md`: Heim's order of visual authority; Taste was written for pages with no design of their own

## For the person

- **Question:** House rule 9 removes house numbers, postcodes and real phone numbers and puts contacts on `.example`. That is right for a demo page, but a real client's site needs its real address and phone. Should the rule apply only to stand-in pages, with the client's own details used as given (and the matching checks waived on client work)? (the checker enforces rule 9 [street-number, postcode, phone-number], so it decides whether real client pages can pass the gate)
- **Question:** copy-lint and the copy references are written for English. Should Swedish pages skip copy-lint (and be read aloud instead), or should Heim add Swedish rules to the recipe later? (the gate blocks on copy-lint FAILs, which would misfire on Swedish copy)
- **Question:** The kit is 35 MB (photographs 12 MB, objects 6 MB, layouts 5 MB, 932 icons). Should it be committed into the Heim, or fetched at the pinned commit as a dependency when a computer first needs it? (every Heim that takes Taste would carry 35 MB in git otherwise)

## Flags for governance

- Network: `photos.mjs` searches Unsplash, Wikimedia Commons and Picsum; `icons.mjs` fetches from GitHub and jsDelivr; `start.mjs` loads Google Fonts; `fx-map/bake.mjs` calls the Overpass API. Each is a vendor for tools.md, and stand-in photographs need their licence kept (`photos.mjs credits`).
- Processes: the checks start a headless Chrome and, for posters, ffmpeg, one at a time with a 10-minute timeout.
- The Stop hook runs a shell command at the end of every turn; it is held back until a person approves it (dependencies/taste-gate-hook.md).
