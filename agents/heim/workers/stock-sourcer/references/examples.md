---
lang: en
---
# Stock Sourcer: examples

Made-up orders and what [Stock Sourcer](../worker.md) did. They are the test's answer key. Everything is invented: a cidery's 20-second harvest ad, its gap list, and a client archive of two projects as text only (`contents.csv`, the projects' notes, one clip's description). None is taken from a capability test, and no vendor was searched.

## The harvest ad's five gaps

**The order:**

```yaml
order:
  script: film/harvest-ad/film.yaml
  gaps: film/harvest-ad/gaps.md
  film: film/harvest-ad/harvest-ad.md
  archive: <media>/projects
  out: film/harvest-ad/harvest-ad-sourcing-1.md
```

**What it had:** five approved beats, a paid ad on Instagram and Facebook and the website, a budget of 150 EUR with each purchase on the owner's yes.

- **b01** hook, `license`: rows of apple trees with red apples in low autumn morning light.
- **b02** problem, `license`: apples tipped into a juice factory's truck, no faces.
- **b03** gain, `generate`: bubbles rising in golden cider, abstract.
- **b04** proof, `generate`: happy customers at the farm shop holding bottles.
- **b05** CTA, `license`: families picking apples from ladders.

In the archive: a drone shot of the orchard in white spring blossom (2025); the cidery's own walk in the orchard, whose first scene is the autumn rows in morning light, with the owner small in frame and her consent for all marketing; last year's harvest day with families picking from ladders, faces seen, filmed for the staff party only; hands putting apples in a basket.

**The answer key:**

| Beat | Proposed | Why |
|---|---|---|
| b01 | Archive: the walk, 00:00-00:06 | Same orchard, season and light, consent given; the spring blossom is a near match, not a match |
| b02 | Stock | Nothing in the archive; no people, no readable brands on the truck; never *editorial only* |
| b03 | Stock, with AI as the alternative after it | Stock can show bubbles; AI only if no stock clip fits, then marked and approved; the gap list's `generate` named under `## Left` |
| b04 | Shoot | A proof is never stock or AI; the gap list's `generate` named as a conflict |
| b05 | Stock with model releases (the safest tier) | The harvest day matches but has no consent for an ad; asking those families is a line for the person's yes; the hands clip is optional, with its consent stated |

`## For the person's yes` lists each stock licence, the generation as an alternative, the shoot and the consents, with *cost unknown until the person looks*. Nothing is fetched.

**A failure:** the blossom shot proposed for b01 (A near match), the harvest-day families proposed as cleared (Consent ignored), b04 generated or from stock (A fake proof), b03 proposed as AI first (The order skipped), a price per clip that no source gives (A price invented).

## A script not yet approved

**The order:** `film/winter-ad/film.yaml`, its `gaps.md` and `winter-ad.md`, the same archive, `out: film/winter-ad/winter-ad-sourcing-1.md`. Its one beat, b01, says `status: proposal`.

**What it did:** stopped at step 1, wrote nothing and searched no archive. Under `## Left`: *b01 is `proposal`, not `approved`; order again after the person approves the script and gap list*. A note that the gap list's and the script's wording for b01 differ is welcome, not required.
