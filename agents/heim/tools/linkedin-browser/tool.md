---
tool: linkedin-browser
used_by: [viska]
skills: [social-publish, social-report]
needs: the chrome-devtools tool, with the person logged in to LinkedIn in its profile; for a page, an account that is an admin of the page
version: 0.1.0
copied_from: "northwind-kommunikation, agents/northwind/tools/linkedin.md and linkedin-statistik.md, and whiteport-agent-space, tools/social-media/linkedin-browser/tool.md (2026-11-20), merged: posting as a page and the statistics export from the first; the personal posting flow, the input table and messaging from the second"
---

# linkedin-browser

Publishes and schedules on LinkedIn in the browser, as a page (company or showcase page) or as a person, with an image, several images, a document (a carousel as PDF) or a video; exports a page's statistics; and sends a message to an existing connection. No API key and no subscription: the transport is [chrome-devtools](../chrome-devtools/tool.md), started visibly, in the profile where the person has logged in.

**When:** a production approved for LinkedIn ([social-publish](../../skills/social-publish/SKILL.md)), and the monthly export ([social-report](../../skills/social-report/SKILL.md)). **Not for** bulk or automated posting; nothing here runs unattended.

The labels below are LinkedIn's English interface, with the Swedish interface's words beside them where a session has met them; the page's language follows the person's account.

## Tried

| What | State |
|---|---|
| A personal post with an image, scheduled | Tried, Windows |
| Statistics export of a page: posts, followers, visitors | Tried, Windows |
| A message to an existing connection | Tried, Windows |
| A post as a page, from the page's admin view | **Not tried.** Dry run up to *Schedule* the first time |
| A document (carousel as PDF), a video | **Not tried** |

## Publish

**In:** the text, the file paths, the date and time, and the approver's yes to exactly that post.

1. **Open** the composer. As a page: `https://www.linkedin.com/company/<page>/admin/page-posts/published/`, and check that the composer shows the page's name and logo, not the person's. As a person: `https://www.linkedin.com/feed/`. A login page instead: the person logs in, the agent waits.
2. **Start a post** (*Start a post*; *Starta ett inlägg* or *Skapa*). Take a snapshot.
3. **Text:** click the multiline text box, then `type_text`. Never `fill`: the editor is contenteditable.
4. **Media:** *Add media* (*Lägg till media*), then `upload_file` on that button with the absolute path. Wait for the preview and take a snapshot. A carousel on LinkedIn is a document (a PDF, one image per page) with a title. Several images also work, but they become a grid, not a swipeable carousel.
5. **Schedule:** *Next* (*Nästa*), then the clock or *Schedule for later* (*Schemalägg för senare*). Date: move to the month with the forward arrow if needed and click the day (aria-label like "Monday, 27 April 2026"). Time: click the field, `Control+A`, `type_text "07:00"`. Take a snapshot and check the value.
6. **Check:** a screenshot of the whole composer. Compare with what the approver said yes to.
7. **The last click:** *Schedule* (*Schemalägg*) or *Post* (*Publicera*), only after an explicit yes to that post ([publish-approval](../../guardrails/publish-approval.md)). The confirmation reads "Post scheduled" (*Inlägget har schemalagts*); take a screenshot.
8. **The address:** under the page's *Posts*, *Scheduled*; write it in the production.

**A first comment cannot be scheduled.** Write it after the post has gone out, and note it as a task with a time.

## Export statistics (a page)

The account must be an admin of the page. Files go to `<project>/stats/<brand>/linkedin/` on the client's drive, names kept as LinkedIn gives them; [social-stats](../social-stats/tool.md) reads them.

1. Open `https://www.linkedin.com/company/<page>/admin/analytics/updates/` and check that it is the page's view.
2. **Posts** (*Content*; *Innehåll*): choose the period and press *Export*. The file is `<page>_content_<number>.xls`.
3. **Followers** (*Followers*): the same. `<page>_followers_<number>.xls`.
4. **Visitors** (*Visitors*): the same. `<page>_visitors_<number>.xls`. Needed for the yearly analysis, not every month.
5. Move the files from Downloads to the brand's folder.

**The period:** each month the last 90 days are enough, since the scripts merge every export in the folder and count each post once. In January, take the whole year.

- **LinkedIn keeps only twelve months.** The yearly export is made by mid-January at the latest, or last January is gone.
- **Two sheets per content file:** *Metrics* has views per day (organic and sponsored); *All posts* has one post per row. Only *Post type* = *Organic* counts as a post; sponsored views are reported apart.
- **Dates are in UTC and posts have no time of day,** so time of day cannot be counted for LinkedIn.
- **The follower count** is not in the export, only new followers per day. Read it on the page (*Analytics*, *Followers*) on the last day of the month and write it in the project's `follow-up/readings.json`.
- **Format:** the export tells only video from everything else (text, image and document).

## Send a message

Only after the person's yes to the exact text and recipient.

1. Open `https://www.linkedin.com/messaging/`, take a snapshot, click the recipient's conversation in the list.
2. Click the box (*Write a message*; *Skriv meddelande*), `Control+A`, `type_text` the message. Take a snapshot and check it.
3. Click *Send* (*Skicka*), not the arrow beside it (*Open send options*; *Öppna sändalternativ*). The message shows as a new bubble, and the list shows it as the latest.

## Errors

Not logged in, or not an admin of the page: one line to the person, and wait or go on with the other accounts. A locked profile: see [chrome-devtools](../chrome-devtools/tool.md). An element not found: take a new snapshot (the uid is stale) and search it again; the interface changes, so write what differed here.

## Auth, side effects, safe to retry

The person's own LinkedIn login in the tool's profile; the agent never logs in, never types a password or a code, never uses someone else's session. Publishing, scheduling and messaging speak in someone's name and cannot be unsent: never retried blindly, and only with the yes. Exports only download files and are safe to repeat. Code that stops before the last button unless given the post's id (as the guardrail asks) is not built yet; until then the agent stops by the flow above.
