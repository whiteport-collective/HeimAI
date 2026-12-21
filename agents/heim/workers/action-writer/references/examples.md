---
lang: en
---
# Action Writer: examples

Made-up orders and what [Action Writer](../worker.md) did. They show a good run and a right stop, and can serve as its test's answer key. None is taken from a capability test.

## A loose action on two profiles

**The order:** `marketing: .heimai/marketing`, `lang: sv`, no campaign, `name: "Ny butik i Lund"`, `description: "Butiken öppnar på Klostergatan."`, `message: "Den 3 mars öppnar butiken på Klostergatan 4 i Lund. Välkommen in!"`, `media:` one piece, `### Fotot av skylten`, *Skylten över dörren.*, `Kommentar: saknas.`, `channels: [facebook-anna-berg, instagram-anna-berg]`, `voice: .heimai/marketing/social.md` (warm, short, *du*), `tags: instagram-anna-berg: @lundsbutiken`, `link: https://lundsbutiken.se`, no `chain`. The folder has `actions/000-01-julhalsning.md`; `channels/facebook/facebook-anna-berg.md` (requirements: few or no hashtags) and `channels/instagram/instagram-anna-berg.md` (requirements: links cannot be clicked, the link lies in the profile; reels 9:16).

**What it did:** read the two channel documents and the actions (highest loose 000-01). Wrote `.heimai/marketing/actions/000-02-ny-butik-i-lund.md`: `kind: action`, `channels: [facebook-anna-berg, instagram-anna-berg]`, no `campaign:`; `# Ny butik i Lund`, the description; `## Budskapet` with the message word for word; `## Media` with the piece as given; `## facebook-anna-berg` with a prompt (the message, the link last, no hashtags); `## instagram-anna-berg` with a prompt (a shorter text, the link in the profile, tag @lundsbutiken); no `## Kedjan`. No `Post:` line, no post. Under `## Done` the path and number 000-02; under `## Left` that the chain is the ordering agent's, from the platform skill.

## A channel with no document

**The order:** as above, with `channels: [facebook-anna-berg, tiktok-anna-berg]`. The folder has no `tiktok-anna-berg.md` in `channels/`.

**What it did:** wrote nothing in the repo. Under `## Left`: the channel `tiktok-anna-berg` has no document in `channels/`; channel-setup makes one, then the order can be sent again.
