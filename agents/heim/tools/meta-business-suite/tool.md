---
tool: meta-business-suite
used_by: [viska]
skills: [social-publish, social-report]
needs: the chrome-devtools tool, with the person logged in to Meta Business Suite in its profile, with access to the client's Facebook page and Instagram account
version: 0.1.0
copied_from: "northwind-kommunikation, agents/northwind/tools/meta-business-suite.md and meta-statistik.md, and whiteport-agent-space, tools/social-media/meta-business-suite/tool.md (2026-11-20), merged: the flow with carousels, reels, tags and the statistics export from the first; the step detail and the input table from the second"
---

# meta-business-suite

Publishes and schedules on Facebook and Instagram in one flow in Meta Business Suite, with a text of its own per platform: an image, a carousel or a reel. Also exports the statistics of a Facebook page and an Instagram account (posts, and Results per day). The transport is [chrome-devtools](../chrome-devtools/tool.md), started visibly, in the profile where the person has logged in.

**Why this route:** Instagram on the web (instagram.com) stops automated uploads, and scheduling services' APIs do not take Instagram posts without media already uploaded to them. Business Suite has the page and the Instagram account linked, and costs nothing.

**When:** a production approved for Facebook or Instagram ([social-publish](../../skills/social-publish/SKILL.md)), and the monthly export ([social-report](../../skills/social-report/SKILL.md)). **Not for** collaborators (collab) on Instagram, which only the app can add; the person does that.

The labels are Business Suite's English interface, with the Swedish interface's words beside them where a session has met them.

## Tried

| What | State |
|---|---|
| One image, Facebook and Instagram, scheduled, a text per platform | Tried, Windows |
| Statistics export: posts and Results for Facebook and Instagram | Tried, Windows |
| A carousel (several images) | **Not tried.** The same upload with several files, one at a time if the box takes only one |
| A reel (9:16 video) | **Not tried.** Upload the mp4 under *Reel* instead of a post, if Business Suite separates them |
| Instagram stories export | **Not tried** |

What is not tried is done the first time as a dry run: everything up to the last button, a screenshot per step, and what differed is written here.

## Publish

**In:** the files per channel, in order (`01`, `02` …), the text per platform, the tags, date and time, and the approver's yes to exactly that post.

1. **Open** `https://business.facebook.com/latest/composer/`. A login page instead: the person logs in, the agent waits.
2. **Popups:** take a snapshot. Close any dialog (*Close*, *×*; *Stäng*) before anything else.
3. **The channels:** check that the right Facebook page and Instagram account are chosen at the top. Turn off the platform that should not get the post.
4. **Media:** *Photo/Video* or *Upload from desktop* (*Foto/Video*, *Ladda upp*), then `upload_file` on that button with the file's path. A carousel: the files in order. Wait for the preview and take a screenshot.
   - **The image may arrive twice.** Remove the second (*Remove*; *Ta bort*) at once.
5. **A text per platform:** turn on *Customize post for each platform* (*Anpassa inlägg för varje plattform*). The *Facebook* tab: click the box, `type_text`. The *Instagram* tab: the same with the Instagram text. Never `fill`: the composer is contenteditable.
6. **Tags and place:** those in the post's file. Instagram accounts are tagged in the text with `@account`.
7. **Schedule:** turn on scheduling (*Set date and time*; *Schemalägg*). Date: click the field, then the day in the calendar (*Next month*; *Nästa månad*, if needed); typed dates do nothing. Time: hours and minutes are separate spinbuttons: click, `Control+A`, `type_text "07"`, then the same with `"00"`. Repeat for Instagram if its row is separate. Take a snapshot and check the values.
8. **Check:** a screenshot of the whole composer. Compare text, images, order, channels, date and time with what the approver said yes to.
9. **The last click:** *Schedule* or *Publish* (*Schemalägg*, *Publicera*), only after an explicit yes to that post ([publish-approval](../../guardrails/publish-approval.md)). A confirmation shows; take a screenshot.
10. **The address:** under *Content*, *Scheduled* or *Published*; write it in the production.

## Export statistics (per account)

`https://business.facebook.com/latest/insights/`. **Switch account** in the switcher at the top left; each page and account is exported on its own. An account missing from the switcher means the person has no access to it: say so and go on with the others. Files go to `<project>/stats/<brand>/facebook/` and `…/instagram/` on the client's drive; [social-stats](../social-stats/tool.md) reads them.

| What | Where | File name |
|---|---|---|
| The posts | *Insights*, *Content*, *Export data*: the platform, *Posts*, the period, CSV | `posts-<from>_<to>.csv` |
| Views per day | *Insights*, *Results*, the *Views* chart, *Export*, CSV | `results-views-<from>_<to>.csv` |
| New followers per day | *Results*, the *Followers* chart, *Export* | `results-follows-<from>_<to>.csv` |
| Other charts (optional) | *Interactions*, *Link clicks*, *Visits* | `results-interactions-…`, `results-link-clicks-…`, `results-visits-…` |
| Stories (Instagram) | *Content*, *Export data*, *Stories* | `stories-<from>_<to>.csv` |

Old files stay. The scripts merge every file in the folder and count each post once, so each month only the month's files are put beside them.

- **Publish times are in Pacific Time;** social-stats converts them to the client's time zone.
- **The Results files are UTF-16** with a `sep=,` line first; the scripts read UTF-16 and UTF-8.
- **The follower count** is not in the export. Read it under *Insights*, *Audience* on the last day of the month and write it in the project's `follow-up/readings.json`. Age, gender and cities once every six months.
- **Engagement:** Facebook counts reactions, comments and shares; Instagram counts likes, comments, shares and saves.
- **Meta's summary** (the figures at the top of *Results*, with the percentage against the period before) can be read off and kept as `meta-summary-<date>.md` in the brand's folder.

## Errors

Not logged in, or no access to the page: one line to the person, and wait or go on. A locked profile: see [chrome-devtools](../chrome-devtools/tool.md). An element not found: a new snapshot and search again; write what differed here.

## Auth, side effects, safe to retry

The person's own Meta login in the tool's profile; the agent never logs in, never types a password or a code, never uses someone else's session. Publishing and scheduling speak in the client's name: never retried blindly, and only with the yes. Exports only download files and are safe to repeat. Code that stops before the last button unless given the post's id (as the guardrail asks) is not built yet; until then the agent stops by the flow above.
