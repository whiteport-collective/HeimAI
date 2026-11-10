---
title: Documentation style guide
description: How HeimAI's documentation is written
---

HeimAI's documentation follows the [Google developer documentation style guide](https://developers.google.com/style) and is sorted by what the reader wants to do, as in [Diátaxis](https://diataxis.fr/). BMad Method's style guide was the model. Only HeimAI's own rules follow.

## The yardstick

A high school student can run a Heim. Write so that they can follow the page without help.

- Say at the start what the page is for and what the reader gets from it.
- Short sentences and everyday words. Define a term the first time it is used.
- The gist first, then the details. Exact formats and settings go in reference pages.
- Literal language. A feature name is fine (the Watchdog, the Lighthouse), but the page explains what it does.
- Remove repetition, warm-up text and caveats that do not change what the reader does.

## Where a page goes

| Section | Kind of page | Example |
|---|---|---|
| `set-up/` | How-to: get one part running, step by step | Set up the Watchdog |
| `reference/` | Formats, settings and commands to look up | Process files |

New sections are added when there is something to put in them: `start/` for the first Heim, `use/` for working in a Heim day to day.

## Rules

| Rule | Why |
|---|---|
| No horizontal rules (`---`) | They break the reading flow |
| No `####` headings | Use bold text or an admonition instead |
| No "Related" or "Next" sections | The site's navigation handles it |
| No deeply nested lists | Break them into sections |
| Table cells and list items: one or two sentences | Longer text belongs in a paragraph |
| One or two admonitions per section | More and they stop being noticed |
| Fictional examples only | The repo is public; no real clients or people |

Admonitions use the Starlight syntax: `:::note`, `:::tip`, `:::caution`, `:::danger`, each closed with `:::`.

## One text, two ways to read it

Every guide is a markdown file in `docs/`, and that file is the guide. The website (The Front Yard) builds its pages from the same files, with layout, images and navigation, so a guide reads well on GitHub and looks good on heimai.org. Nobody writes a guide twice, and nobody edits the website's copy.

- **Images** go in `docs/images/`, next to the text they belong to, and are linked with a relative path so they show on GitHub too. Keep them small: WebP or PNG for screenshots, SVG for diagrams, each well under 500 KB. Video and large files go to the drive, with a link.
- **Every image has alt text** that says what it shows.
- **Layout comes from the website,** not from the markdown. Write plain markdown and the admonitions above; the website adds the design.

## When a page is written

In the same commit as the change it documents, together with a line in `CHANGELOG.md` under Unreleased.
