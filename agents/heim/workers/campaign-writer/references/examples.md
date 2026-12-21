---
lang: en
---
# Campaign Writer: examples

Made-up orders and what [Campaign Writer](../worker.md) did. They show a good run and a right stop, and can serve as its test's answer key. None is taken from a capability test.

## A started campaign for a shoe insole

**The order:** `marketing: .heimai/marketing`, `state: started`, `lang: sv`, `name: Sulorna`, `goal: "Att fler löpare provar sulorna innan vårens lopp."`, `audience: "Motionärer som springer längre lopp."`, `cadence: "en action i veckan"`, `actions:` two, *Varför sulan finns* (description *En kort film om problemet sulan löser.*, message *Ont i fötterna efter milen? Så kom sulan till.*) and *Löparna berättar* (description *Tre löpare om första loppet med sulan.*, message *Tre löpare, tre lopp, samma sula.*). The folder has `campaigns/001-hosten.md` and `campaigns/closed/002-julen.md`.

**What it did:** read the campaigns (highest `id` 002), wrote `.heimai/marketing/campaigns/003-sulorna.md` with `lang: sv`, `kind: campaign`, `id: "003"`, `name: Sulorna`, `cadence: en action i veckan`, `status: pågår`; `# Sulorna`, a short paragraph, `- **Mål:** …` and `- **Publik:** …`; `## Actions` with `- [ ] Varför sulan finns` and `- [ ] Löparna berättar`, each with its description and message under it. No channels, no dates, no `action:`. Under `## Done` the path and the number; under `## Left` that the order gave no period (host, invitee and `made_from` are not asked for: a campaign of one Heim made from no single production does not carry them).

## A marketing folder that is not there

**The order:** `marketing: .heimai/marknad`, `state: idea`, `lang: sv`, `name: Sulorna`, the rest as above. The repo has `.heimai/marketing/` and no `.heimai/marknad/`.

**What it did:** wrote nothing in the repo. `## Done`: *Nothing written*. `## Left`: the marketing folder `.heimai/marknad` does not exist, so the order is to be filled again with the Heim's marketing folder.
