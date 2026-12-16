---
name: film-sourcing
source: heim
owner: viska
description: Fetches what a film's gap list says is missing, in the order own archive, licensed stock, AI-generated, and logs the source and rights of every clip. Use when an approved script has beats to license or generate, a film needs B-roll or music, or someone asks whether a clip may be used ("får vi använda det här klippet?").
used_by: [viska]
version: 0.1.1
copied_from: northwind-kommunikation agents/northwind/skills/film-sourcing (2026-11-14)
tools: [heim/resolve, heim/ffmpeg, heim/exiftool]
workers: [heim/stock-sourcer]
guardrails: [heim/ask-before-cost-and-consent, heim/ai-marking, heim/no-invented-claims]
references: [references/rights-and-vendors.md]
---

# B-roll, stock and AI clips

B-roll shows what is said. It is fetched from the script, not from the library: every beat in `film.yaml` says what the picture must show and why ([film-production](../film-production/SKILL.md)). Vendors, prices, licence terms and the law are in [rights-and-vendors](references/rights-and-vendors.md) and Viska's research ([b-roll-and-rights](../../agents/viska/research/b-roll-and-rights.md), [ai-video](../../agents/viska/research/ai-video.md)); they go stale, so check them before money is spent.

**Done means:** every beat with source `license` or `generate` has an approved clip under the project's `sources/` on the client's drive, a row in the film's `rights.csv`, and, for an AI clip, a provenance card. Nothing has been bought without the person's yes.

## The order

1. **Own archive.** All the client's projects on its drive: `contents.csv` (description, keywords, rating), the transcripts and the clips' notes. The client's own material is always best, because it shows the client's real people and places. Check consent: someone filmed for an internal event has not agreed to an ad.
2. **Licensed stock** for general settings and mood.
3. **AI-generated** for the stylized and abstract, when neither archive nor stock will do.

**Proof is always real.** A beat with the role `proof` (a customer telling their story, a number, the product in use) is never stock or AI.

## B-roll that looks chosen

- **Show the specific**, not wallpaper: the client's hands, rooms and product. Handshakes, light bulbs, chessboards and coin towers say nothing.
- **A sequence, not three loose clips:** when a beat needs several shots, take wide, close and the person from the same shoot or photographer, so light and lenses match.
- **Start on the word** that motivates the picture, and hold it two to five seconds (shorter in 9:16).
- **Close or clearly different:** a stock shot either looks like the same place and day as the own material, or clearly something else. Almost matching looks like a mistake.
- Local details match the client's country: season, clothes, cars, signs, sockets and money. No visible brands.

## Stock and music

Pick the vendor tier and the music licence from [rights-and-vendors](references/rights-and-vendors.md). The rules that do not go stale:

- **Never "editorial only"** in commercial work.
- **Recognizable people in marketing need consent;** free stock without model releases does not hold there.
- **Download only what was chosen**, after the person's yes to the list. No bulk downloads, and never upload stock to a cloud AI service; several vendors forbid it.
- Prefer 25 or 50 fps and flat (log) sources.
- **Before delivery,** add the client's YouTube and Meta channels to the music service's list of cleared channels, or Content ID claims follow.

## AI-generated

### May it be AI?

Ask in this order, and write the answer on the beat's provenance card ([ai-marking](../../guardrails/ai-marking.md)):

1. What must the picture say? Can own material or stock say it as well? Then use that.
2. **Does the picture carry a truth?** Customer case, documentary, real staff, the client's real place, a product feature. **Then never AI.**
3. Does it resemble a real person, place, thing or event so that it could be taken as real? Then it **is marked** and the client approves it explicitly.

AI works for establishing shots without people, abstract images for an idea, impossible camera moves, stylized product shots and transitions. It fails with faces and hands, text and logos, physics, several people moving, and anything that must be true.

### The steps

1. **Image-to-video from own stills** is the best way to keep the look: an approved frame from the shoot, and the prompt describes only the movement.
2. **The prompt** is built from the beat, the client's light and colours and the camera language of the surrounding clips: `[subject and action], [place], [framing and angle], [camera move and speed], [lens], [light and time], [colour and style], [texture: natural film grain, slight motion blur], [length], [format]`. No brands, celebrities, artists' names or real place names.
3. **Three to six variants** at draft quality, the chosen one at full resolution, and **download at once** (some APIs keep files only about a week).
4. **Review** frame by frame: faces, hands, text, physics, flicker. If it looks generated next to the real clips, it does not go in.
5. **Match** in Resolve: frame rate to the timeline's, upscale, soften the over-sharp surface, black and white point and white balance against the hero shot on the scopes, and the same grain as everything else ([film-assembly](../film-assembly/SKILL.md#6-colour)).
6. **Mark and log** per the card.

## The rights log

`rights.csv` in the film's folder in the repo, **one row per use** of a clip that is not the client's own. Write the row when the clip is fetched, not afterwards:

`use, film, version, timeline, tc_in, tc_out, source (stock/ai/music/sfx), vendor, vendor_id, url, creator, sha256, path, licence, licence_date, licence_copy, licensee (agency/client), order, downloaded, channels (web/social/ad/tv/event), valid_until, terms_for_new_version, editorial_only, recognizable_people, model_release, property_release, visible_brands, ai, credit, channels_cleared_for_music`

- **Save a copy of the licence page** (PDF) and the receipt in `sources/<vendor>/licences/`; terms change.
- Write `vendor:id` and the licence in the clip's comment in Resolve, so it follows the clip and shows in smart bins.
- **At the lock,** compare the timeline's clip list with the log: one rights report per delivery and a music list (title, author, publisher, collecting society or direct licence, length). The client gets both, with what cannot be transferred and the terms for new versions.

## Not yet

Search and download through the stock APIs, generation through a generator's API, and printing the rights report are not built. Until they are, the [Stock Sourcer](../../workers/stock-sourcer/worker.md) proposes per beat (the archive with its consent, then stock tiers and search terms, then AI with its prompt), Viska searches the web, the person downloads what was chosen, and Viska writes the log. AI clauses in client contracts are reviewed by a lawyer before use.
