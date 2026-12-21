---
name: social-report
source: heim
owner: viska
description: "Reports how a client's social media are doing, brand by brand: exports the statistics from LinkedIn, Facebook, Instagram and TikTok every month, unifies and aggregates them, and builds the report in the brand's colours, against goals where the client has them and as a status report where not. Use at the turn of the month, the quarter and the yearly analysis, or when someone says \"report\", \"statistics\", \"how are the channels doing\", \"follow up the goals\", \"rapport\" or \"statistik\"."
used_by: [viska]
version: 0.1.4
copied_from: "northwind-kommunikation, agents/northwind/skills/social-report (2026-11-20), split: the method kept and rewritten in English; the brands, accounts and goals stay with that client"
workers: [instagram-reader, facebook-reader, linkedin-reader, tiktok-reader]
tools: [heim/social-stats, heim/linkedin-browser, heim/meta-business-suite, heim/tiktok-studio, heim/chrome-devtools]
guardrails: [heim/no-invented-claims, heim/publish-approval]
---

# Social report: export, unify, aggregate, build

One report per brand, from the platforms' own exports, in a fixed format so months can be compared. Where the client has goals, the report follows them up; elsewhere it says how things are going in general. Each brand has its own colours, so the reports are told apart at a glance.

**Done means:** the period's exports are in the brand's folder on the client's drive; one report per brand exists as HTML in the repo (and as PDF on the drive if the client wants it); the goals' row in the project's follow-up is filled in; the approver has the reports with the most important points in a few lines.

## What the client keeps

The brands and their accounts, the category rules and the themes are in the client's settings for [social-stats](../../tools/social-stats/tool.md) (`communication/channels/social-stats.json`). The goals are in the project (`follow-up/goals.json`); they stay proposals until the client has decided them. The approver for passing a report on comes from the client's governance. A new account goes into the settings; a new brand also gets a theme there, taken from its `brand/design-system/`.

## When

| When | What | Period |
|---|---|---|
| First working day of the month | The monthly reports: goals where there are goals, status elsewhere | last month |
| After each quarter | The same reports for three months, with timing and channel by channel, and which goals are falling behind | the quarter |
| First week of January | The yearly analysis | the year |

**Export every month, also when no report is written.** TikTok likely keeps only 60 days and LinkedIn twelve months; a yearly analysis cannot be made in January from one export.

## The flow

1. **Export** in the person's logged-in browser, brand by brand and account by account: [linkedin-browser](../../tools/linkedin-browser/tool.md), [meta-business-suite](../../tools/meta-business-suite/tool.md) and [tiktok-studio](../../tools/tiktok-studio/tool.md), driven with [chrome-devtools](../../tools/chrome-devtools/tool.md). If the person is not logged in, or an account is missing from the account switcher, say so in one line and go on with the others. The files go to `<project>/stats/<brand>/<platform>/` on the client's drive.
   **The watched posts, beside the export.** For a project whose posts lie in `marketing/posts/` and whose account has a rules file, order the channel's reader with `posts: due` before step 3 ([instagram-reader](../../workers/instagram-reader/worker.md), [facebook-reader](../../workers/facebook-reader/worker.md), [linkedin-reader](../../workers/linkedin-reader/worker.md), [tiktok-reader](../../workers/tiktok-reader/worker.md)), so each watched post's CSV (its `views` and `comment` rows) and the case files beside it are current; the report may then count the period's cases by type (questions, praise) from them. A reader reads only the posts on its watch plan, so it never replaces the export, which holds the whole account. Its report's *for the coordinator* lines go to Munin, who hands what needs an answer to Hugin, never into the report.
2. **Read the followers** on the last day of the month (or as close as possible) for every account, and anything a goal counts by hand. Write them in the project's `follow-up/readings.json`.
3. **Unify and aggregate** with social-stats (`unify.py`, then `aggregate.py`, with `--goals` for a brand with goals). Look at the list of posts in the catch-all category. If more than 5 % land there, or a category looks wrong, tune the rules in the settings and run again. The first time for a brand the categories are a proposal: go through them with the person.
4. **Write the texts** in `projects/<project>/reports/<YYYY-MM>-<brand>/texts.json`, starting from the tool's examples. Read the numbers in `agg.json` and say what they mean, briefly: easy to grasp, no index numbers in the running text, goals a reader can count themselves, the client's words for things. **Never guess causes:** a rise or a fall is reported as it is, and an explanation is written only when the person has given it ([no-invented-claims](../../guardrails/no-invented-claims.md)). The person's own rules for reports, if any, are in their soul file.
5. **Build** the report with `report.py` in the brand's theme. Open the HTML file and look at it before showing it: the charts, the goals, and that nothing is left inside ‹ ›.
6. **Fill in** the goals' row in the project's monthly follow-up, from the goals in the report.
7. **Show** the reports to the approver: the most important three to five lines per brand, and the link. A report goes to anyone outside the project only with the approver's yes ([publish-approval](../../guardrails/publish-approval.md)).
8. **Write down** what was done in the project's log.

## Goals

The report shows each goal's value for the period, the target and how far is left. The comment under a goal says which posts counted, or what was missing, never why. The goals file's format is in the tool.

## The status report

For a brand with no goals: how many posts, how far they reached and whether the followers grow, which posts reached furthest, which format works and what was published. End with three pieces of advice on what to do more of. Compare with last month when there is one, never with another brand's channels: the audiences differ.

Figures shown as a deck are built as [folder-presentation](../folder-presentation/SKILL.md) says, read from the numbers and never a PowerPoint unless the person asks for the file.

## The first time

A platform or account never exported before is done with a screenshot per step, and what differed is written into its tool the same day. The TikTok export is untested ([tiktok-studio](../../tools/tiktok-studio/tool.md)).
