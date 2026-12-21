---
lang: en
---
# Post Writer: examples

Made-up orders and what [Post Writer](../worker.md) did. They show a good run and a right stop, and can serve as its test's answer key. None is taken from a capability test.

## An action's post on Instagram

**The order:** `marketing: .heimai/marketing`, `lang: sv`, `channel: instagram-anna-berg`, `format: reel`, `action: 000-02-ny-butik-i-lund`, `title: "Ny butik i Lund"`, `voice: .heimai/marketing/social.md`, `opening: any`. The action's message: *Den 3 mars öppnar butiken på Klostergatan 4 i Lund. Välkommen in!*; its `## instagram-anna-berg` prompt asks for a shorter text, the link in the profile, tag @lundsbutiken. The channel's requirements: at most 2200 characters, the first 125 before *more*, links cannot be clicked. The action has no posts yet.

**What it did:** wrote `.heimai/marketing/posts/2026/12/2026-12-16-instagram-ny-butik-i-lund.md` and its `.csv` with the header only with `number: "000-02-01"`, `channel: instagram-anna-berg`, `platform: instagram`, `account: Anna Berg`, `format: reel`, `action: 000-02-ny-butik-i-lund`, `status: planned`, no `action_id`; `# Ny butik i Lund`; in a fenced block a short text with the date and the address from the message and *Länk i profilen.*, no other fact; `## Taggar` with @lundsbutiken; `## Uppladdning` with a reel in 9:16, made in Viska Studio, missing; no `## Steg`, since the action has no chain yet. Added the `Post:` line linking `../../../posts/2026/12/2026-12-16-instagram-ny-butik-i-lund.md` last in the action's Instagram section. Under `## Done` the path, the number and the length against 2200.

## An action with no section for the channel

**The order:** as above, with `channel: linkedin-anna-berg`, `format: post`. The action has no `## linkedin-anna-berg` section.

**What it did:** wrote nothing in the repo. Under `## Left`: the action `000-02-ny-butik-i-lund` has no section for `linkedin-anna-berg`; the channel is to be chosen on the action and its prompt written (action-writer) before the post.
