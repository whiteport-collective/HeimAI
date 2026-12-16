---
tool: tiktok-studio
used_by: [viska]
skills: [social-report]
needs: the chrome-devtools tool, with the person logged in to TikTok on the computer
version: 0.1.0
status: untested, a stub; no export has been made with it
copied_from: northwind-kommunikation, agents/northwind/tools/tiktok-statistik.md (2026-11-20), rewritten in English as an untested stub
---

# tiktok-studio

**Untested.** This is a stub: what is known before the first export, and the steps to try. Nothing here has been done on a real account. The first time, go through the steps with a screenshot per step and rewrite this file with what was found.

Exports a TikTok account's statistics from TikTok Studio on the computer (an overview per day and one row per video), for [social-report](../../skills/social-report/SKILL.md). The transport is the person's logged-in browser, driven with [chrome-devtools](../chrome-devtools/tool.md). The agent never logs in for the person. Publishing on TikTok is not part of this tool.

## Known before the first time

From a web search, not confirmed on an account:

- The export (*Download data*) exists **only in the browser on a computer**, not in the app.
- The period is **7, 28 or 60 days** or a custom range. Several sources say **60 days is the longest**; one says 365. Count on 60 until tried.
- A business account may have its statistics in TikTok's own business suite instead of in Studio.
- The whole account history can be requested under *Settings*, *Download your data*, but that is another export.

**So TikTok is exported every month,** or the numbers are gone. The yearly analysis cannot be made in January from one export.

## Export (to try)

1. Open `https://www.tiktok.com/tiktokstudio/analytics` and check that the account is the brand's.
2. Choose the period: last month, or the last 60 days.
3. *Download data*. Choose CSV if there is a choice.
4. Put the files in `<project>/stats/<brand>/tiktok/` on the client's drive:
   - the videos, one row per video: `posts-<from>_<to>.csv` (or `.xlsx`)
   - the overview per day (views and followers): `overview-<from>_<to>.csv`
5. Run [social-stats](../social-stats/tool.md). If it does not recognize the columns it stops and prints the file's headings: add them to `TT` in `read_exports.py`, and write here what the export looks like.

## What applies

- Everything on TikTok is video, so the format is always *Video*.
- **Engagement** is likes, comments, shares and saves per view, as on Instagram.
- **The follower count** is read in Studio on the last day of the month and written in the project's `follow-up/readings.json`.

## Errors, auth, side effects

Not logged in: one line to the person, and wait. The login is the person's own; the agent never types a password or a code. The export only downloads files and is safe to repeat.
