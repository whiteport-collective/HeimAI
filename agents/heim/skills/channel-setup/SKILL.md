---
name: channel-setup
source: heim
owner: viska
description: "Sets up a Heim's social media channels: finds each account, tests in the person's own Chrome what access they have to it, looks at it the way a first-time visitor sees it, and proposes what to update, with the text drafted. Writes each channel's document in marketing/channels/. Use when a Heim gets its channels, when a new account is added, or someone says \"channel setup\", \"sätt upp kanalerna\", \"lägg upp kanalerna\", \"testa kanalerna\" or \"hur ser våra kanaler ut\"."
used_by: [viska]
version: 0.2.0
tools: [heim/chrome-devtools, heim/youtube-studio, heim/meta-business-suite, heim/linkedin-browser]
guardrails: [heim/publish-approval, heim/no-invented-claims]
---

# Channel setup: what we can reach, and how it looks the first time

Before a campaign's actions can go out on a channel, two things must be known about it: whether the person running the session can post there, and whether the account is worth landing on. A post sends people to the profile; a profile that is empty, out of date or with no way onward loses them. This skill answers both, for every account the Heim has, and proposes the updates (Mårten, 2026-12-14: "[Detta gör du i Chrome för att testa tillgången, och analysera hur det ser ut första gången. Jag föreslår att det blir en skill Channel setup.]{lang=sv}").

**Done means:** every account has its channel document in the Heim's `marketing/channels/` with `access:` and the first-impression check dated; the proposals are with the person, each with the text drafted and who can make it; nothing on any account has changed without the person's yes.

## 1. The accounts

List the accounts the Heim speaks through: the channel documents already in `marketing/channels/`, the links on the client's website, and the links each account gives to the others. Ask only for what those don't show. A person's own profile (the founder's LinkedIn, say) is a channel too when the Heim posts or shares through it, often the one with the largest audience; its versions are written in that person's voice. A channel the client owns, a blog or a social stream on their own site, is set up with [own-channel](../own-channel/SKILL.md).

## 2. Access, in the person's own Chrome

Use Claude in Chrome, where the person is signed in; never sign in, never type a password or a code, never ask for a role. Read the role where the platform shows it:

| Platform | Where | What it says |
|---|---|---|
| YouTube | Studio, the account menu, *Switch account* | the channel with its role: owner, manager, editor, viewer |
| LinkedIn | the page's address; an admin lands on `/admin/dashboard/` | administrator (and which role under the page's admin settings) |
| Facebook | `facebook.com/pages/?category=your_pages`, then Meta Business Suite: the asset switcher at the top left, its search over every business portfolio and the person's own account | the page among *Pages you manage* or as an asset, or not |
| Instagram | the same Business Suite search; the profile shows *Edit profile* instead of *Follow* | access, or not |

A Facebook page or Instagram profile can sit in the client's own business portfolio, shared with the person as a partner, or under another Facebook login of theirs: when the search finds nothing, ask which login they use for the client before calling it no access.

Note what the role allows: on YouTube an editor can change the profile (banner, picture, name, description, links) and the home tab, but not who has access. No access is a finding, not a stop: the account is still looked at as a visitor, and who can give access is part of the proposal.

## 3. The first time, as a visitor

Look at each account the way someone arriving from a post sees it: LinkedIn with `?viewAsMember=true`, the others signed in as the person but not as the account. Check:

- **Who it is:** name, handle, picture and banner (sharp, current, the same across the accounts), the category the platform shows.
- **What it is for:** the first line of the description, the part shown before *more*. Does it say what the account gives the visitor, in the client's voice?
- **Where to go next:** the links. The website, the other accounts, and the campaign's call to action (from the campaign's document) when it has one.
- **What to watch first:** the trailer or featured video, pinned or featured posts, playlists or highlights. Do they show the current campaign?
- **Alive:** the date of the last post and the rhythm, followers, and whether comments get answers.
- **The same story:** do the accounts tell the same thing, and point to each other?

Take a screenshot of each account's first screen.

## 4. The channel's document

Write or update `marketing/channels/<platform>/<platform>-<account>.md`, in the network's own folder (Mårten, 2026-12-14: "[Det är ok att ha mappen kanaler. låt varje nätverk bli en mapp.]{lang=sv}"; the file name stays the channel's name, used in an action's `channels:`, its versions' headings and its chain), titled with the network and what it is first, `# Facebook-sida · Coastwind`, so the menu reads by network beside the platform's mark the glass draws from the file name, with `type:` saying what it is: `page`, `profile` (a person's own, posted in their own voice), `account`, `channel`, `group`, `event` or `listing` (a Marketplace ad) (Mårten, 2026-12-14: "[vad det är är också viktigt det kan vara en grupp också eller ett event eller farför inte en annons på marketplace]{lang=sv}"), ([where-things-lie](../../../../../../ravens/where-things-lie.md), section 1): `platform`, `account`, `handle`, `address`, `formats`, `requirements` (from the platform skill or the platform's current specs), `watch`, and

```yaml
access:
  who: <the person whose session was used>
  role: editor          # owner, manager, editor, admin, none
  checked: 2026-12-14
first_look: 2026-12-14
```

**Formats.** A network is not one thing (Mårten, 2026-12-14: "[ett nätberk bevhöer inte vara en sak. På Youtube har vi shorts, poster, karuleller och videos.]{lang=sv}"): list the formats this account really uses, the one most posted first, since the first is the default an action gets when the account is ticked; each a lowercase name, alone or with what that format requires:

```yaml
formats:
  - video
  - short: 9:16, at most 3 minutes, uploaded as a video
  - post
  - carousel
  - image
```

Without `formats:` the glass uses the platform's default list (YouTube: video, short, post, carousel, image; Instagram: post, carousel, reel, story; Facebook: post, reel, story, event; LinkedIn: post, document, video, event, article; TikTok: video, image), so write it when the account differs: a page that never posts reels, a profile that posts documents. An action chooses an account in a format as `<channel>/<format>` and gets a version per account and format, `## youtube-coastwind/short` ([open-glass](../../../../../../open-glass/prd/prd.md) story 3.32 AC4a).

Then a `## First look` section (in the document's language: `## Första intrycket` in Swedish) with the findings, short, one line each. A channel nobody here can post to still gets its document, with `role: none`, so actions can choose it and its versions can be handed to whoever posts.

## 5. Proposals

One list, account by account, most effect first. Each proposal has:

- **what**, with the exact text or the image's size drafted, every fact checked against a source ([no-invented-claims](../../guardrails/no-invented-claims.md))
- **why**, the finding it answers
- **who can do it**: the person, through the access found, or the account's owner

Ask in one short list in the chat, or as `decide.yaml` questions on the channel documents when no one is in the session. Changing an account's profile is changing an account's settings: Viska makes it only after the person's yes to exactly that change, through the person's session, and shows the result. Access is asked for by the person from the account's owner, never by Viska.
