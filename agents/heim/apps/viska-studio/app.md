---
app: viska-studio
name: viska-studio
start: python agents/heim/apps/viska-studio/server.py --no-open   # from the Heim's root; add --media <folder> and --renders <folder>
url: http://127.0.0.1:8790/
used_by: [viska, film-assembly]
needs: Python 3.10+, PyYAML; ffmpeg and ffprobe for posters, durations and the sound in VS Code's built-in browser
customizable: [settings, theme, texts, plugins]   # story 5.11: the points a Heim customizes it at; see Customizing it
forkable: [static/]                              # files the studio reads from the customization in place of its own (a fork)
copied_from: a client's Viska Studio (2026-11-18); the client keeps its own studio unchanged
version: 0.1.2
---

# Viska Studio (`viska-studio`)

Where a person and Viska work on a Heim's photos and films: every project as a page of its own with its media in one lightbox, what is on its way in and what is to be delivered (story 4.2), and each film reviewed version by version: play each version, write what to change at the right second, ask Viska for the next version, approve one (story 4.1). A small server on the person's computer and a page in the browser. Stories [4.1](../../../../prd/prd.md#story-41-review-a-film-version-by-version-in-any-heim) and [4.2](../../../../prd/prd.md#story-42-the-studios-projects-lightbox-ingest-and-delivery-for-photo-and-film) in the Agents Quarters PRD.

**An app, not a tool** (decision 24): the person opens it and works in it. **It runs from the repo it concerns** (decision 35): from the Heim's own copy, `agents/heim/apps/viska-studio/` in that Heim, never from HeimAI-Dev, unless the Heim's `heimai.yaml` says otherwise. **It takes the whole window** when opened from the Heim menu in the glass, since it needs the computer (a local server, ffmpeg, the renders on disk) and is not built in the glass's stack (decision 35, open-glass story 3.11). **Its own Heim menu** at the top left leads back: *Back to the Heim* opens this Heim in the glass, *All Heim* the glass's start. The glass's address is `--glass` (default: `glass:` in the app's `settings.yaml`, then `glass_url:` in `~/.heimai/me.md`, then `https://heim.heimai.org`, decision 49); the Heim's address there is its repo's folder name. **Rebuilt in the glass's stack** (answered 2026-11-14 in the [skill review](../../../../05-progress/skill-review-viska.md#questions-for-the-owner), question 2; [open-glass story 3.13](../../../../../open-glass/prd/prd.md#story-313-viska-studio-in-the-glass)): the page at `/` is now the glass's React, shadcn and language files, built into `web/`, and this server is its file part (the work mode). The first page, in `static/`, stays at `/classic/` until it is retired on the owner's yes (3.13 criterion 9); both read and write the same files.

Copied from a client's Viska Studio and made neutral (Mårten, 2026-11-15, translated: "without the client's name, data and taste"). What was left out, and why, is listed in the handover of 2026-11-15, "neutral viska studio", in HeimAI-Dev's sessions under Done: the client's photo lightbox, Lightcraft, batches and delivery, the shared thumbnail folder, the git sync, the Publishing, Preview and Footage steps, and the client's colours.

## Start

```bash
# from the Heim's root
T=agents/heim/apps/viska-studio
python $T/server.py --media "<the person's media folder>" --renders <folder with the rendered versions>
```

The page opens on http://127.0.0.1:8790, on the Heim's projects. Without `--heim` the nearest folder with a `heim.yaml` at or above the current folder is used. `--media` is the folder where the Heim's media lie (a cloud drive folder); a project's media are in `<media>/projects/<project>/` (the storage mirrors the repo, decision 34). Until the person's Heim maps folders per computer, it is given at start. Without it the projects still show, with posters only where a `poster:` or `local:` is on the computer. `--renders` may be repeated. `--port`, `--lang en|sv`, `--user <id>` (default `user:` in `~/.heimai/me.md`), `--ravens-heim <the owner's Heim>` for the Post button ([The Post button](#the-post-button)) and `--no-open`. Start it in the background (Claude: `run_in_background`) and leave it running; it runs until it is stopped. Open it in VS Code's built-in browser with the [vscode-browser](../../tools/vscode-browser/tool.md) tool (`node agents/heim/tools/vscode-browser/vscode-browser.mjs navigate http://127.0.0.1:8790/`), so the person and Viska see the same page.

### The front end (`web/`)

`web/` is built, never edited here. Its source is the glass's web project, `open-glass/app/web/src/apps/viska-studio/` in HeimAI-Dev, with its words as `viska.*` keys in the glass's `locales/<lang>.json` ([3.13, Where the front end lives](../../../../../open-glass/prd/prd.md#story-313-viska-studio-in-the-glass)). After a change there:

```bash
cd heimdocs/04-projects/open-glass/app/web
npm run build:viska-studio            # writes this folder's web/
npm run dev:viska-studio              # or: live reload on :5180, against a server already running (VISKA_STUDIO, default :8790)
```

Commit `web/` with the change, so every Heim gets the built page through heim-sync and needs no Node. Without `web/` the server shows the first page at `/`.

A Heim on a shared media folder, run from its own repo (the media folder is shared through Google Drive for desktop; the renders are in the person's Videos folder, never read from Drive):

```bash
cd C:/dev/Example/example-heim
python $T/server.py --media "G:/.shortcut-targets-by-id/<folder id>/Nora Example media" --renders D:/Videos/example-renders
```

## What it reads

| What | Where |
|---|---|
| The projects | every folder under `projects:` that has a `lightbox/media.yaml` or a `film/*/film.yaml`, the newest first (the date the folder's name starts with). The name is the first heading of `00-index.md` |
| The lightbox | `projects/<project>/lightbox/media.yaml`, see [The project's files](#the-projects-files) |
| Ingest | the `ingest:` steps of each item in `media.yaml` |
| Delivery | `projects/<project>/lightbox/delivery.yaml` |
| The media brief | `A-Product-Brief/00-mediabrief.md`, else the first file in `brief/`; Overview shows the first paragraph of a section named Kort, Summary, Sammanfattning, Syfte or Purpose (else the first paragraph) in three lines |
| The films | every `film.yaml` under `<projects>/<project>/film/<film>/` (`projects:` in `heim.yaml`), and under `film/<film>/` at the Heim's root |
| The title | `title:` in `film.yaml`, else `name:`; the project's name is the first heading of its `00-index.md` |
| The versions | files named `<name>-version-NN` or `<name>-vNN` (`.mp4`, `.mov`, `.m4v`) in the film's `versions/`, in each folder under `renders:` in `film.yaml` (relative to the film, or absolute, `~` allowed), and in each `--renders` folder; the newest file wins when a number is in two places. With `final: true`, `<name>.mp4` is the delivered film |
| What changed per version | a film built from sections (`order:` in `film.yaml`, `[{section: vN}]`, one YAML per section in `sections/`, read also as `sektioner/`): the sections whose version differs from the version built before, with the section's own `history:` line for that version (`'v3 2026-11-18: what changed'`). The built versions come from `built-versions.json` in the film's folder or `scripts/`, read also as `skript/byggda-versioner.json`: `{"8": {"section": "v2", …}}`. A `versions.yaml` with `versions: [{n, time, feedback, changes, approved_by}]` (the record in [film-assembly](../../skills/film-assembly/SKILL.md#versions-and-checkpoints)) overrides what is derived |
| Changed since the last review | `reviewed: N` in `film.yaml`: the sections changed since version N get a dot |
| The documents | the film folder's `*.md` (brief, storyline, script, storyboard), shown as read-only pages |
| The look | `brand/design-system/tokens.css` in the Heim (`--accent`, `--accent-text`) when it has one; otherwise neutral greys; then the customization's `theme.css` ([Customizing it](#customizing-it)) |
| The words | `static/lang/<language>.json`. **Swedish by default in a Swedish Heim, with a language choice** (Mårten, 2026-11-19): the default is `--lang`, else `language:` in `heim.yaml`, else `language:` in `~/.heimai/me.md`, else English; the person changes it in the Heim menu at the top left, and the choice is kept in that browser. **Anyone can add a language:** copy `en.json` to `<code>.json` (`de.json`), translate the values and set `_name` (the name shown in the choice, `Deutsch`) and `_locale` (`de-DE`); it is a choice at the next start, and a key the file lacks falls back to the key itself |
| Names | `name:` in the Heim's `users/<id>/user.md`, first name only |

Heavy media are only read where the person points: the render folders are the computer's own disk unless the person names a cloud folder. Posters, durations and sound copies are cached in `~/.cache/heim/viska-studio/` and can be deleted at any time.

### Nothing heavy from the media folder

- **Durations and sizes** of catalogued media come from `media.yaml` and the file's entry in the folder (a stat), never from reading the file; ffprobe never runs on the media folder.
- **A video larger than 200 MB** (`PLAY_LIMIT` in `server.py`) is never streamed from it. The item shows its poster and *Play from Google Drive* (Drive's own player in a new tab, by `drive_id`), or plays a local copy when `local:` names one on this computer.
- **The poster** is made once and kept in the cache (`lightbox/<project>/<id>-<hash>.jpg`): from `poster:` (a still, or a local video at `poster_at` seconds), else from `local:`, else one frame of `file` (ffmpeg with `-ss` before `-i` and `-frames:v 1`). When `poster:` is named but not on this computer there is no poster; the drive is not read instead. Measured on 2026-11-19: one frame of the 700 MB `highlight-20min-version-08.mp4` on Google Drive for desktop made ffmpeg read 1.4 MB, but Drive fetched 37.7 MB into its cache. So for a large original (an example 6.9 GB film) Viska names a `poster:` from a local render of the same scene.

## Customizing it

A Heim makes the studio its own without forking it ([story 5.11](../../../../prd/prd.md#story-511-apps-customized-without-forking)): the studio reads `agents/heim/customizations/apps/viska-studio/` at start, a folder heim-sync never touches, so the studio keeps updating and the customization stays. Without the folder it runs as it is. `--custom <folder>` points elsewhere (for a test). heim-sync stops on a file there that is none of these points. **A fork is the last resort:** a page file at its own path under `static/` (`forkable: [static/]`) is served in place of the studio's own and no longer updates, and heim-sync says so at every run, with the upstream diff when the original changed; a fork of `server.py` or anything else the studio does not read from the customization stops the run.

**The contract.** These keys, files and slots stay through updates; one is removed or renamed only with a note under *Changes to the contract* below.

| Point | File | What it holds |
|---|---|---|
| `settings` | `settings.yaml` | `name` (the studio's name on the page), `logo` (a file under `assets/`), `lang` (the default language), `tabs` (which project tabs are on, in order: some of `overview`, `lightbox`, `ingest`, `delivery`), `media` and `renders` (the folders, so they need not be given at start), `port`, `glass`, `play_limit_mb`, and for the Post button `ravens_heim`, `paperclip_api` and `paperclip_company`. The command line wins over it, and it wins over the studio's own defaults |
| `theme` | `theme.css`, `assets/` | CSS loaded after the studio's own: set its custom properties (`--s-accent`, `--s-accent-text`, `--ink`, `--canvas`, `--panel`, `--font` …, the `:root` block of `static/studio.css`) or style its classes. `assets/` holds the logo, fonts and images it names, served at `/custom/assets/…` |
| `texts` | `texts/<lang>.json` | the page's words, merged over `static/lang/<lang>.json` key by key; a file for a language the studio lacks adds it as a choice (with `_name` and `_locale`) |
| `plugins` | `plugins/<name>/` | a part of the Heim's own, as a tab on every project page (slot `project-tab`, the only slot so far) |

A plugin's folder:

```yaml
# plugins/<name>/plugin.yaml
title: Batches              # the tab's name, unless the script gives label
slot: project-tab
script: plugin.js           # the page part, served at /plugins/<name>/plugin.js
server: plugin.py           # optional: the server part
```

The page part calls `Studio.register({name: '<name>', label?, count?(project), paint(project, route), wire?(project, route, el)})`: `paint` returns the tab's HTML (or a promise of it), `wire` binds it. `Studio` also gives `call(name, project, rest, options)` for the plugin's server part, `api`, `t`, `esc`, `toast` and `repaint`. The server part defines `handle(heim, project, rest, method, query, body)` and returns `(status, body)` or `(status, body, content type)`; it answers on `/api/plugins/<name>/<project>/<rest>`, GET and POST. A plugin that fails shows its error in its own tab; the studio goes on. A plugin is the Heim's own code, run by the studio on the person's computer: it is reviewed like any code the Heim commits.

**Changes to the contract:**
- 2026-11-21, the page in the glass's stack (open-glass 3.13): `settings` and `texts/<lang>.json` work as before (the texts keep the first page's keys and are laid over the new page's `viska.*` words, served at `/api/texts/<lang>`). `theme.css` is loaded by both pages, but the new one is styled by the glass's custom properties (`--primary`, `--background`, `--sidebar`, `--radius` …); the first page's (`--s-accent` …) apply only at `/classic/`. **Plugins** show only at `/classic/` until the new page has the `project-tab` slot (3.13 criterion 7, built after the first three).
- 2026-12-09, the Post button (story 4.5): `earl_heim`, `paperclip_api` and `paperclip_company` added to `settings`; nothing removed.
- 2026-12-14, the ravens (decision 59): the setting `earl_heim` renamed `ravens_heim`, and its start flag `--ravens-heim`; a customization that set the old key sets the new one.
- 2026-11-30, the client's layout (story 4.3): the new page has no project tabs, so `tabs` in `settings.yaml` applies only at `/classic/`; the new page shows Overview, Ingest and Delivery as the project's home and Lightbox as its own page, always.

## The project's files

Written by Viska, read by the studio. Paths in them are relative to the project's media folder (`<media>/projects/<project>/`), then to `<media>`, then to the project's folder in the repo; an absolute path is taken as it is.

`lightbox/media.yaml`, every photo and video in the project:

```yaml
media:
  - id: original                     # unique in the project
    kind: video                      # video or photo
    file: FILMER M.A/meeting.mp4     # in the media folder
    title: The whole meeting
    recorded: 2026-05-10
    duration: 8931.08                # seconds (video)
    width: 1920
    height: 1080
    drive_id: 1AbC…                  # Play from Google Drive (looked up with the Drive connector by file name)
    local: D:/Videos/meeting.mp4   # optional: a copy on this computer, played instead
    poster: D:/Videos/render.mp4   # optional: what the poster is made from
    poster_at: 9                     # seconds into poster (or file)
    note: One line about it
    ingest:                          # where it stands on its way in
      copied:     {status: done, file: FILMER M.A/meeting.mp4}
      preview:    {status: done, note: poster from a local render}
      transcript: {status: done, file: transkribering/aligned.json, time: 2026-11-15}
      cleaned:    {status: running, file: tvattad/meeting-clean.mp4}
      catalogued: {status: waiting}
```

A step's `status` is `done`, `running`, `waiting` or `failed`; `file`, `note` and `time` are optional. The steps are `copied`, `preview`, `transcript`, `cleaned` and `catalogued`; another name is shown as it is. An item with a step not done is in the ingest queue.

`lightbox/delivery.yaml`, what the project is to deliver and what went out:

```yaml
deliveries:
  - id: highlight
    title: The 20-minute highlight
    film: highlight-20min            # a film in film/, opens from Delivery
    version: 8
    channel: The client's drive
    format: 16:9, 1920×1080, H.264
    status: approved                 # to make, to approve, approved, delivered
    approved_by: <user id>           # the person who said yes, and when
    approved_at: 2026-11-17
    file: FILMER M.A/highlight-20min-version-08.mp4
    drive_id: 1AbC…
    link: https://…                  # where it was published
    delivered_at: 2026-11-20         # written when the file is handed over
    source: who, 1:20:45–1:21:47     # for a clip still to make
    note: One line
```

A film whose latest version the person approved in the studio counts as approved, even when `delivery.yaml` still says *to make*. A delivery with `film`, `version`, `approved_by` and status `approved` or `delivered` is shown as an approval of that version on the film's page too (the person said yes outside the studio); a newer version needs its own approval.

## What it writes

Only the film's `review/` folder, the project's `lightbox/events-<user>.jsonl` (and the cache). One file per person, so two computers never write the same file. And one post record per Post click, in the project's `marketing/posts/` ([The Post button](#the-post-button)).

In `lightbox/events-<user>.jsonl`, the person's marks on a lightbox item, the latest counting: `rate` with `item` and `value` (0 to 5, 0 clears), `favourite` with `item` and `value` (true or false), `note` with `item` and `text`. Each person sees their own.

In the film's `review/`:

- `review/events-<user>.jsonl`, one event per line with `time` and `by`:
  - `feedback` with `version` and `text`: the whole text each time; the last one counts
  - `make` with `version` and `feedback`: *Produce changes*, the film is in Viska's queue
  - `approve` with `version` and `value` (false takes it back): the person's yes to the latest version
  - `ask` with `text` and `context` (`hash`, `version`, `at` = where the film stood)
- `review/events-viska.jsonl`: Viska's answers, written with `reply.py`.

The studio never changes a version file and never writes `media.yaml` or `delivery.yaml`. The agent commits `review/` and `lightbox/` with its other work in the Heim. The studio runs git only for a post record, which it commits alone and pushes at the Post click, since Hugin reads it from the repo's origin.

## The Post button

Story [4.5](../../../../prd/prd.md#story-45-the-post-button-a-finished-production-posted-through-hugin). On a finished production's page, and on its film's page, *Post* asks which account and when, and the click is the approval of that post, on that account, at that time ([hugin-mandate](../../guardrails/hugin-mandate.md)). Hugin posts it and writes where it went; Munin watches it. Only in the work mode: the view mode has no Post.

- **Finished:** a delivery `approved` or `delivered` (also when the film's latest version was approved in the studio), or a film no delivery names whose latest version is approved. A film a delivery names is that delivery, so the same production is posted once from either page.
- **The accounts** are the profiles in the ravens' instructions (`instructions.md` in the owner's `ravens:` folder, [social-round](../../tools/social-round/tool.md#the-instructions)) that list this project; the project is the one whose `path` is this project's folder. The owner's Heim is this Heim when it has the ravens' instructions, else `--ravens-heim`, `ravens_heim:` in `settings.yaml`, or `ravens_heim:` in `~/.heimai/me.md`, in that order. When there is nothing to post on, the dialog says why.
- **When:** *Now*, or a time to come.
- **The click** writes `<project>/marketing/posts/<yyyy>/<mm>/<yyyy-mm-dd>-<platform>-<slug>.md`, and beside it `<stem>.csv` with only its header (the platform's name in lowercase, the date the post's day; `-2`, `-3` and so on on the slug when that stem is taken; the marketing folder is the project's floor plan key `marketing:`, else `marketing/`) with `address: ""`, `channel` (`<platform>-<account>` in lowercase, e.g. `linkedin-alex-berg`, the channel's document in `marketing/channels/`), `platform`, `account`, `campaign` (the delivery's `campaign:`, else the project's key in the ravens' instructions), `approved_by` (the person), `approved` (the time of the click), `posted_by: ""`, `status: approved`, `when` (`now` or `YYYY-MM-DDTHH:MM`), `production` (`<project>/<delivery or film>`), `title`, `film`, `version`, `media`, `drive_id` and `ordered_from: viska-studio`, then the text ([where-things-lie](../../../../../ravens/where-things-lie.md#the-record-at-publish-time)). It commits that one file (`viska-studio: Post approved, …`), pushes, and makes an issue `Post: …` for the agent named Hugin in Paperclip naming the record (`PAPERCLIP_API`, else `paperclip_api:` in `settings.yaml` or `~/.heimai/me.md`, else `http://127.0.0.1:3100/api`; the company `paperclip_company:`, else HeimAI-Dev).
- **The receipt:** *Hugin has it (HEI-…)*; or pushed but not pinged (Paperclip did not answer, or has no Hugin), and he takes it at his next round; or committed but not pushed, and the person pushes the Heim. A failed push pings nobody.
- **Refused, nothing written:** a production not finished, a project Hugin and Munin do not follow, an account the project is not posted on, no text, a time passed, and the same production on the same account while its record is approved, posted or watched. The records are read from `posts/<yyyy>/<mm>/*.md` in the project's marketing folder, nothing else in it ([where-things-lie](../../../../../ravens/where-things-lie.md), from 2026-12-14).

`GET /api/projects/<project>/post?delivery=<id>` (or `film=<id>`) gives `{accounts, posts, reason, finished}`; `POST /api/projects/<project>/post` with `{delivery | film, platform, account, when, text}` gives `{record, pushed, issue, ping}`. Tests: `python test_post.py` in this folder.

## Publishing for review

So the view mode at heim.heimai.org can play a version and show the lightbox on any device, the version is published to the repo's R2 folder ([open-glass story 7.8](../../../../../../open-glass/prd/prd.md#story-78-what-the-glass-shows-lies-in-the-repos-r2-folder), story 3.13 AC 4) with `publish.py`, from the Heim's root:

```bash
python $T/publish.py --film <project>/<film> [--version N] --renders <folder> --dry   # what would go where
python $T/publish.py --film <project>/<film> [--version N] --renders <folder>
python $T/publish.py --lightbox <project> --media "<the media folder>"
```

It makes a review copy (H.264 and AAC, at most 1920 wide) and a poster of the version, and the lightbox's thumbnails, photo copies and video previews, and puts them at the repo's own paths in R2 with the film's or the lightbox's `published.json`. Only what it makes goes up: never the render, an original or raw footage as it is. The links come from the storage Worker the floor plan names (`storage.previews:`), with the person's GitHub token (`gh auth token`), or from the bucket's own key through Heim's keys tool (the script's header). Viska publishes in the same way after a render ([film-assembly](../../skills/film-assembly/SKILL.md)).

**A video's low-resolution preview** (story 4.3, 2026-11-30): `--lightbox` makes each video item a preview of 360 lines (H.264 at CRF 30, mono AAC at 64 kbit/s, the moov atom first) from its `local:` copy, else its `file`, into the cache (`~/.cache/heim/viska-studio/review/<project>/lightbox/<id>.mp4`), and puts it at `<project>/lightbox/review/<id>.mp4` as the item's `copy` in `published.json`. The view mode plays it from R2, the work mode from the cache, both for a video too large for the drive, marked *Low-resolution preview*; the original stays where it is. It is made once and again only when the source is newer. Made from the drive, it reads the whole original once: give a `local:` copy when there is one.

## The state beside the film's name

- **Viska makes vN+1:** the latest `make` is on the latest version, and no approval came after it.
- **vN to review:** the latest version is not approved. A newer version found on disk always needs its own approval.
- **vN approved:** the latest version is approved.

## How Viska works with it

1. When the person says they have written something in the studio, read the new lines in `review/events-<user>.jsonl` (no watching; the person says when).
2. Collect the feedback on the version into one list, show it as a plan, then make the next version ([film-assembly](../../skills/film-assembly/SKILL.md#versions-and-checkpoints)). Render it as `<name>-version-NN` into a render folder; the studio finds it within 20 seconds and asks for a new approval.
3. Answer in the chat: `python $T/reply.py --film <film folder> [--quote "what you answer"] [--version N] "The answer"`. The page shows it within 20 seconds, with a red dot on the Viska button.
4. Keep the project's `lightbox/media.yaml` and `lightbox/delivery.yaml` true: a new item when media come in, its `ingest:` steps as the work goes, `drive_id` looked up with the Drive connector by file name, a delivery's status and `delivered_at` when it is handed over. Write `approved_by` only for a yes the person gave.
5. **Never press *Approve*, and never write an `approve` event.** Approved means the person said so or pressed the button (principle H1, film-assembly).

## The page

The same in both pages. The new one is the glass's shadcn components (the menu is sidebar-07's, inset), and an action's receipt stays at the foot of the page with the time (what was saved), where the first page showed a toast.

**Laid out as the client's studio** (story [4.3](../../../../prd/prd.md#story-43-one-viska-studio-for-every-heim-laid-out-as-the-clients), 2026-11-30; the client's `static/app.js` and `home.js` read as the pattern, Viska's inventory in 4.3 as the map): its addresses, its start page, its lightbox with the project's own column, one item over the whole window, and the productions as the deliveries. The first page at `/classic/` keeps 4.2's tabs. 4.2's addresses (`#/p/<project>/lightbox/<id>`, `/delivery`, `/ingest`, `/brief`) still lead to their place.

- **The start page** (`#/`, `#/s/<project>`): the projects as cards in the left column, each with its poster, name, date and one status line, the queue's first step that is not done: *N failed on the way in*, *N on the way in*, a film's *Viska makes vN* or *vN to review*, *N to make*, *N to approve*, *N ready to deliver*, then *All delivered* (or *All in*). A first click on a card chooses the project, a second opens its lightbox. On the right the chosen project's home (the first project when none is chosen):
  - the cover with *Open the lightbox · Pick up where you left off*, the date and the name;
  - **Brief:** the media brief in three lines with *Read more* (`#/s/<project>/brief`), or *Missing*;
  - **Material:** the totals, the six latest items (the last with *+N* to the lightbox), the statuses as pills that open the lightbox filtered, and what is on its way in with its ingest steps (4.2's Ingest, kept here);
  - **Deliveries:** the client's productions as rows A, B, C: each delivery in `delivery.yaml`, then each film no delivery names, with its state and the journey *Brief → Selected → Produced → Reviewed → Published* (a delivery is briefed by being listed; selected when it has a `source` or a `film`; produced when it is past *to make*, has a file or its film has a version; reviewed when approved or delivered, or its film's latest version is approved; published when delivered or it has a `link` or `delivered_at`). The letter turns green when published.
- **The lightbox** (`#/p/<project>`, filtered `#/p/<project>/f/show=fav&type=video&day=2026-05-10`): the left column is the project's own: its name and shooting days with the house back to its home, the deliveries (a film delivery opens the film), and the filters *Show* (all, favourites, on the way in, in), *Type* (photos, video clips) and *Shooting day*, each with the count a click would give and dimmed at zero. A click selects, Shift+click adds, nothing selected is all; within *Show* every value must hold. The cards: the poster, the length, the heart and the stars (both saved at once in the person's log), the title, kind, date and size. A filter on *On the way in* that comes out empty shows a tick and the way back to all.
- **An item** (`#/p/<project>/item/<id>`): over the whole window, as the client's photo and clip view: the item large on dark with ‹ › and the strip of the selection under it; on the right its meta, Viska's note, the rating (1–5, the same star again clears) and the heart, *Play from Google Drive*, the person's note (saved when the box loses focus), where it lies and its ingest steps; *Next* at the foot (*Back to the lightbox* after the last). Keys, ignored while writing: Esc back, Enter next, Shift+Enter previous, ← → browse, 1–5 rating, F favourite. A video too large for the drive plays its **low-resolution preview** when one is made ([Publishing for review](#publishing-for-review)), marked as such, else its poster and *Play from Google Drive*.
- **A delivery** (`#/p/<project>/prod/<delivery>`), in the project's column: the name and the journey, its state, the note, channel and format with *Read the brief*; *Result* (the file and whether it is in the media folder, *Open in Google Drive*, the link, who approved it and when it was delivered, or *Not produced yet*) and *Selected* (the `source`, the film it is made from, and the lightbox). A delivery whose film is in the Heim opens the film's page instead, as a production with versions opens the client's film page.
- **A film** (`#/f/<project>/<film>`), in the project's column with its delivery marked:
  the versions in a carousel, the latest first, with a check on the approved ones and a dot where there is feedback. The chosen version large with *Asked for* (the feedback that led to it), *What changed* and the feedback box. A click in the box pauses the film and writes the time first (`2:09 `); it is saved when the box loses focus. *Produce changes* and *Approve vN* in the corners. Then the film's sections in order, with the ones changed in the chosen version marked and their history on a click, and the film's documents.
- The page is not redrawn while a film plays or someone writes, and a redraw keeps where the film stood. Every 20 seconds it asks whether the project's files, the film, its log or its versions changed.

**VS Code's built-in browser** (Electron) decodes neither AAC nor LPCM. When the page is opened there, the server plays a copy with the sound as MP3, made with ffmpeg in the cache (the picture copied untouched). For a 19-minute film it took about 30 seconds the first time (2026-11-18), started in the background as soon as the film's page opens. A normal browser gets the file as it is.

## Errors

| Message | Meaning |
|---|---|
| `No heim.yaml in …` | Give the Heim with `--heim` |
| `Port 8790 is busy` | The studio is already running: open the address, or use `--port` |
| `No media folder at …` | The `--media` folder does not exist on this computer (is Google Drive for desktop running?) |
| *not found* beside a path | The file named in `media.yaml` or `delivery.yaml` is not in the media folder on this computer |
| *too large to play from the drive here* | A video over 200 MB in the media folder: use *Play from Google Drive*, or name a `local:` copy |
| `Viska Studio needs PyYAML` | `python -m pip install pyyaml` |
| *Not on this computer* on a version | The built record or `versions.yaml` knows it, but no file with that number is in a render folder |
| `Could not read …` in the terminal | A YAML file that does not parse; the film is still shown without it |

## Not yet

- Post text per channel in one go, Preview and Footage, as in the client's studio: they wait for a neutral form of channels and raw material in a Heim. One post per click and account is built ([The Post button](#the-post-button)).
- Clicking a section to jump to it in the film needs the section's start time in the render; the build scripts have it (`klipp.resolved.json` in an example film) but it is not yet a neutral file.
- Play from Google Drive for a film's versions (the lightbox and deliveries have it, by `drive_id`), and the sync between computers.
- Photo processing (the client's Lightcraft), crops and productions per channel: they wait for a neutral tool.
- The media folder per computer from the person's own Heim (decision 34); until then `--media` at start.
