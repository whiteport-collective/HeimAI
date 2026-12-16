---
name: own-channel
source: heim
owner: viska
description: "Makes a channel the client owns into one of the Heim's channels: a blog or news page on their website, a social stream on their site (like Whiteport's on whiteport.se), a newsletter. Finds or plans where it lives and how a post gets there, writes its channel document in marketing/channels/ so actions can choose it, and hands what must be built to whoever builds the site. Use when someone says \"egen kanal\", \"bloggen som kanal\", \"social stream\", \"socialstream\", \"nyheter på hemsidan\", \"own channel\" or \"our site as a channel\"."
used_by: [viska]
version: 0.1.0
tools: [heim/github, heim/browser-check]
guardrails: [heim/publish-approval, heim/no-invented-claims]
---

# Own channel: the client's own site as a channel

A channel of the client's own is not an account to find, as in [channel-setup](../channel-setup/SKILL.md); it is a place on their site where a post becomes a page. It is the one channel nobody else controls: no algorithm decides who sees it, and every post on the platforms can point to it (Mårten, 2026-12-14: "[Vi behöver också kunna ha en skill för att skapa egna kanaler till exempel bloggsidor på en hemsida eller som för Whiteport, socialstream]{lang=sv}").

**Done means:** the channel has its document in the Heim's `marketing/channels/`, so an action can choose it and get a version for it; how a post gets published is written there and has been tried once (on staging, or as a draft); what must be built first is handed over, with the document saying so.

## 1. What it is and where it lives

Find out, from the site and its repo before asking:

- **The site and how it is made:** a static site in a repo (Astro, for example, where a post is a Markdown file such as `src/content/blog/<slug>.md`), or a CMS (WordPress, Joomla) reached through its tool.
- **The page a post becomes:** the layout and what it shows (title, text, images and their sizes, video, links); read the layout's code or a published post, never guess. Whiteport's social stream, for example, has one layout, `SocialStreamPost.astro`, with a portrait mode (image beside the text, when the image's `height` is larger than its `width`) and a landscape mode (image on top).
- **The address** a post gets, and the list page where it shows.
- **Who publishes:** who may approve a post in the client's name ([publish-approval](../../guardrails/publish-approval.md)), and where staging is.

## 2. The channel's document

Write `marketing/channels/<platform>-<account>.md` like any channel ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 1), with `platform:` naming the kind (`site`, `blog`, `newsletter`) and `account:` the site's owner, plus what an own channel adds:

```yaml
own: true
site: https://<the site>
repo: <owner>/<site repo>                     # or cms: wordpress
post_path: src/content/blog/<slug>.md         # or the CMS's post type
post_address: https://<the site>/blog/<slug>
staging: <the staging address>
requirements:
  text: …          # from the layout: the title's length, the excerpt (max 160 characters), the body
  image: …         # the sizes the layout uses, and what a portrait or landscape image does
  tags: …          # the site's categories and tags
watch: none        # or the site's analytics, when Munin can read it
status: live       # or planned, while it is being built
```

A `## How a post is published` section says it in a few lines: the file or the CMS post, its front matter (a template with every field the layout reads), where the images go, and the way to staging and live.

## 3. When it must be built first

A channel that does not exist yet (a social stream that is still an idea) gets its document with `status: planned`, and what must be built: the layout, the list page, the front matter. That is development on the client's site: write it as a handover of type development to whoever builds the site, and link it from the document. Actions can choose the channel already; their versions wait until it is live.

## 4. The first post

Try the way once, on staging or as a draft: one post made from an action's version, shown to the person in the browser, never published without their yes to exactly that post ([publish-approval](../../guardrails/publish-approval.md)). When it works, the document's `## How a post is published` is what was done, and a post on the channel gets its post record in `marketing/posts/` like any other ([social-publish](../social-publish/SKILL.md), step 4).
