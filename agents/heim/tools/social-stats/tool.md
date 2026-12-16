---
tool: social-stats
used_by: [viska]
skills: [social-report]
needs: Python 3.10+ with openpyxl; tzdata on Windows (pip install tzdata); xlrd only for LinkedIn's .xls (or save it as .xlsx); Chrome only for --pdf; Pillow only for a PNG logo
version: 0.1.0
copied_from: northwind-kommunikation, agents/northwind/tools/sociala-medier-statistik.md and its folder (2026-11-20), rewritten in English; brands, accounts, categories and themes lifted out to the client's settings
---

# social-stats

Turns a brand's statistics exports from LinkedIn, Meta (Facebook and Instagram) and TikTok into one report: the posts sorted into categories, an index against each channel's own median, goals, the top posts, formats and timing, built from a fixed template in the brand's colours as HTML (and PDF). The method that uses it is [social-report](../../skills/social-report/SKILL.md); how each export is fetched is in [linkedin-browser](../linkedin-browser/tool.md), [meta-business-suite](../meta-business-suite/tool.md) and [tiktok-studio](../tiktok-studio/tool.md).

**When:** the monthly, quarterly and yearly social media reports. **Not for** reading a live account (it reads exported files only) or for paid campaign reports.

## The client's files

| File | Where | What |
|---|---|---|
| Settings | the client's `communication/channels/social-stats.json` | brands, their accounts, category rules, themes, time zone, number locale. Start from [example/settings.json](example/settings.json) |
| Goals | `projects/<project>/follow-up/goals.json` | the goals followed up, if any. Format in [example/goals.json](example/goals.json) |
| Readings | `projects/<project>/follow-up/readings.json` | followers and other numbers read by hand on the last day of the month, per brand and month. [example/readings.json](example/readings.json) |
| Texts | `projects/<project>/reports/<YYYY-MM>-<brand>/texts.json` | every word in the report. Start from [texts-monthly-goals.json](example/texts-monthly-goals.json) or [texts-monthly-status.json](example/texts-monthly-status.json) |
| Exports | `<client drive>/projects/<project>/stats/<brand>/<platform>/` | never in the repo; a new set each month beside the old |

A theme in the settings takes its values from the client's `brand/design-system/`. A theme marked `provisional` prints a line about it in the report's head. Without a theme the template's neutral colours are used. A theme's `css` is put last in the style (for example headings in capitals); its `logo` is a path relative to the settings file (SVG embedded as is, PNG shrunk and embedded).

## Export file names

| Platform | Files in `<platform>/` |
|---|---|
| LinkedIn | `*_content_*.xls` (sheets *Metrics* and *All posts*), `*_followers_*.xls`, `*_visitors_*.xls`; names kept as LinkedIn gives them; `.xlsx` also read |
| Facebook, Instagram | `posts-<from>_<to>.csv`, `results-views-<from>_<to>.csv`, `results-follows-<from>_<to>.csv` |
| TikTok | `posts-<from>_<to>.csv` (or `.xlsx`), `overview-<from>_<to>.csv` |

Several files in a folder are merged and the same post counts once, the latest export winning.

## Commands

In HeimAI-Dev, until the release, the folder is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/social-stats/`; in a Heim, `agents/heim/tools/social-stats/`.

```bash
T=agents/heim/tools/social-stats
ST="<client drive>/projects/<project>/stats"
W="$ST/processed/<brand>-2026-10-01_2026-10-31"
python $T/unify.py --settings communication/channels/social-stats.json --brand <brand> --stats "$ST/<brand>" \
  --work "$W" --from 2026-10-01 --to 2026-10-31 [--reference-from 2025-10-01]
python $T/aggregate.py --work "$W" [--readings projects/<project>/follow-up/readings.json] [--goals projects/<project>/follow-up/goals.json]
python $T/report.py --data "$W/agg.json" --texts projects/<project>/reports/2026-10-<brand>/texts.json \
  --out projects/<project>/reports/2026-10-<brand>/report.html --settings communication/channels/social-stats.json \
  [--theme <id>] [--pdf "<client drive>/projects/<project>/report/<brand>-2026-10.pdf"] [--force]
python $T/linkedin_detail.py "$ST/<brand>/linkedin"     # LinkedIn in detail for the year's analysis; prints only
```

Every script takes `--help`. Try it on the examples: `--settings $T/example/settings.json --brand example-cafe --stats $T/example/exports/example-cafe`.

- **unify.py** prints the medians, the posts per channel and category, and every post that fell into the catch-all category (`other`, default *Other*). Tune the rules in the settings until almost nothing lands there. The index (100 = the channel's median) is counted over `--reference-from` to `--to`, by default the twelve months up to `--to`, so a month is compared with an ordinary post in the channel and not only with itself.
- **aggregate.py** without `--goals` gives a status report. With `--goals`: `category` counts the posts in the goal's categories, the same post in several channels once (same day, same start of text); `views` from the day series; `followers` and `manual` from the readings. A missing follower reading is estimated from the last reading plus new followers since, and marked with a star.
- **report.py** fills [report-template.html](report-template.html) with the theme, `agg.json` and `texts.json`. Section types: `status`, `goals`, `top`, `categories`, `format`, `timing`, `channels`, `goal_proposals`, `cards`; the order in `sections` is the report's order, numbered by the template. `new_page: true` starts a new PDF page. A number in a tile can be overridden in the texts (`kpi.LinkedIn.f`). A report in another language sets `locale` and overrides the fixed words with `labels` in `texts.json`.

## Output

`posts.json` and `agg.json` in the work folder; `report.html` (and the PDF) where `--out` and `--pdf` say. Each script prints what it wrote. `report.py` warns on stderr while anything is left inside ‹ ›.

## Errors and exit codes

0 done; 1 refused or failed with one line on why: an unknown brand, category set or theme, no `posts.json`, an `--out` or `--pdf` that exists without `--force`, a missing package (xlrd, tzdata), a TikTok export whose columns are not recognized (the headings are printed; add them to `TT` in `read_exports.py`), no Chrome for `--pdf`. 2 a wrong argument (argparse).

## Auth, side effects, safe to retry

No accounts and no network, except the theme's web fonts when the report is opened. Writes only the work folder and the report files; never touches the exports. `unify.py` and `aggregate.py` overwrite their own `posts.json` and `agg.json`, so they are safe to rerun; `report.py` refuses to overwrite a report without `--force`.

## How it counts, and why

- Engagement is an index against the channel's own median: the channels count differently (LinkedIn counts clicks, Meta does not), so percentages are never compared across channels.
- The median, not the mean: one very large post would otherwise pull everything.
- The category is decided by the first 160 characters of the text, so the goals' baselines are counted the same way every month.
- Meta gives publish times in Pacific Time; they are converted to the settings' `timezone`. LinkedIn's export has dates only, so time of day is not counted for LinkedIn.
- Many views and little engagement does not always mean an ad: ask before writing it.

## Tried on

The invented exports in [example/exports/](example/exports/) (two brands, August to October 2026): a monthly report with four goals (category, views, an estimated follower count, a manual count) and a quarterly status report with a provisional theme, both to HTML, the first also to PDF with headless Chrome on Windows, 2026-11-20. Checked in the rendered page: the key figures, the goals and the top lists show the numbers in `agg.json`. Not tried on a Mac, and not on a real TikTok export.

## Not done yet

- The fixed words of the template are English with `labels` to override; no ready Swedish label set ships.
- TikTok's column names are guessed until a real export has been read.
