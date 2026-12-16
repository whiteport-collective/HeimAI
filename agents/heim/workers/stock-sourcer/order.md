---
lang: en
worker: stock-sourcer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  script:
    what: "The film's approved script, as the path of its film.yaml in the repo (one beat per entry with source and status)"
    required: true
    format: [yaml]
    source: "film-production's SKILL.md, Where the film lives and The script: film.yaml, one beat per entry with source (exists, shoot, license, generate, graphics) and status"
    date: 2026-12-13
  gaps:
    what: "The film's approved gap list, as the path of its gaps.md beside film.yaml"
    required: true
    format: [md]
    source: "film-production's SKILL.md, The gap list: gaps.md, a table of beat, need, source, cost and time, risk"
    date: 2026-12-13
  film:
    what: "The film's <film>.md beside film.yaml: its purpose, channels and format, budget and approver"
    required: true
    format: [md]
    source: "film-production's SKILL.md, Where the film lives: <film>.md holds purpose, channel, format, CTA, approver and decisions"
    date: 2026-12-13
  archive:
    what: "The client's projects folder on its media root, <media>/projects, as this computer sees it; only its text files are read (contents.csv, the projects' and clips' notes)"
    required: true
  out:
    what: "Where the sourcing proposal is written: a path beside film.yaml that does not exist yet, ending in .md (<film>-sourcing-<n>.md)"
    required: true
    format: [md]
    source: "film-production's SKILL.md: the film's text lives in its folder in the repo, as Markdown beside film.yaml"
    date: 2026-12-13
---
# Stock Sourcer: the order form

The fields [Stock Sourcer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  script: film/harvest-ad/film.yaml
  gaps: film/harvest-ad/gaps.md
  film: film/harvest-ad/harvest-ad.md
  archive: <media>/projects
  out: film/harvest-ad/harvest-ad-sourcing-1.md
```

Before the worker starts, `worker.py check stock-sourcer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **After checkpoint 3.** The script and the gap list are approved ([film-production](../../skills/film-production/SKILL.md), The gap list): every beat in `film.yaml` says `status: approved`, or the worker stops.
- **Catalogue the archive first.** It finds own material only through `contents.csv` and the clips' descriptions ([media-catalog](../../skills/media-catalog/SKILL.md)); a recording not catalogued is invisible to it.
- **It proposes; it fetches nothing.** It never downloads, licenses, buys or generates: every stock clip and every generation is the person's yes, and a download only of what was chosen ([film-sourcing](../../skills/film-sourcing/SKILL.md), [ask-before-cost-and-consent](../../guardrails/ask-before-cost-and-consent.md)). Search the vendors with its terms, show the person the list with the prices, and write the rights rows in `rights.csv` when a clip is fetched.
- **Check the vendors.** It picks tiers from [rights-and-vendors](../../skills/film-sourcing/references/rights-and-vendors.md), which goes stale; check the terms before money is spent.
