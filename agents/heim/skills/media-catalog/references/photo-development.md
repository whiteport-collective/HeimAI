# Photo development: the chain and the rules

How Viska develops photos before anyone sees them, and how the rules for it are written. The rules grow with every review and every yes or no from the person; the general ones are here, a client's in its `brand/`, and a photographer's own corrections in that person's soul file, on top. A person's taste is never copied from one client to another.

## The chain

1. **The camera's colour:** RAW becomes DNG with the camera's Adobe Standard profile at ingest (`raw_dng.py` in [photo-develop](../../../tools/photo-develop/tool.md)), so the colour is the camera's as Lightroom shows it.
2. **The cull** (under a second per photo, from the camera's embedded preview): black and blown photos, heavy blur, series and duplicates become `proposal: reject` with a `reason` in `contents.csv` (`cull.py`). Viska looks over the proposals with her own eyes first; a blurred background can be meant. What is culled is not developed.
3. **The previews:** `raw_previews.py` develops every photo that is left from the sensor data: exposure per photo, the camera's white balance (halfway to neutral when it was locked), the camera's lens correction, and a finish. A preview that exists is never overwritten; a new one keeps the old as `.v<N>.jpg`.
4. **Viska looks at every photo** and writes what looks wrong, and what a mask should look for, into the project's `lightbox/mask-review.json` (below). She always checks whether the people are darker than the background.
5. **The masks:** each part of a photo found from a text gets its own correction. This step, and developing from the rules' numbers, come with the **Lightcraft tool, later**, with its first rule set `autocorrect-temp`: a simple approximation that is Heim's default until something better replaces it. Until then, step 4's notes go to the person as advice, and corrections are made in the editing program.
6. **Look at the result** before Viska Studio is opened, and correct what looks wrong first. What is learned is written into the rules.

**Phones and computers without the developer:** phone JPEG and HEIC go through the same `raw_previews.py`, gently corrected; say in the report when a photo had no RAW.

## The review file

`lightbox/mask-review.json` in the project, one entry per photo that needs anything, three fields per mask:

```json
{"DSC05646.ARW": [
  {"mask": "lamp", "find": "the two glowing lampshades in front of the windows", "reason": "blown, the shade's pattern is lost"},
  {"mask": "people", "find": "people", "reason": "the group is darker than the bright room behind them"}
]}
```

- `mask` is the type, and with it the rule and the correction.
- `find` is a short English description of exactly what looks wrong (`green leaves beside the pink carnation`), not the type's general word (`plants`). The mask looks only for what is written.
- `reason` says what is wrong, in the project's language.
- **One mask per type and photo:** when two things of the same type look wrong, choose the most important.
- **Point only at what is wrong, never at something already right:** "glowing lampshades" also took a table lamp that had no problem, and it went darker. Write which one, and where it stands.
- A photo with nothing wrong gets no entry.

## The rule format

Each rule is a row: what should hold, why (with the case it came from, without names or dates), and how (the mask and its correction). Numbers are in the developer's own terms and are the starting point, not the truth.

| Rule | Why | How |
|---|---|---|
| Photos are sharp, not soft | The developer's base sharpening makes photos soft, most at high ISO | sharpening about 70, detail 35, masking 25 (so smooth areas and noise are not sharpened), texture +15, clarity +8, noise reduction 15. Much stronger makes skin hard |
| People are never darker than the background | In front of a bright room, a window or a lit arch, the background takes over and the faces go dark | the mask `people`: exposure +0.3, shadows +20, highlights −10; a check compares the brightest of the people (faces, shirts) with the background's median and steps up +0.3 per round, at most +1.2 |
| Faces never blow out | Skin is the most sensitive part of a photo | the mask `face`: highlights and whites down, a little less saturation than the rest |
| Coloured light stays coloured | Coloured stage light should be felt; a balloon in purple light is purple, not grey | more saturation where the light is coloured, with the faces protected |
| Neon and coloured signs keep their colour | A sign is coloured light; with the lamps' reduced saturation it turns pale | the mask `neon sign`: highlights −60, whites −40, saturation +20 |
| Light sources are masked only where there is detail to show | Shades, glass globes and signs should show their pattern; bare bulbs, spots and blurred lamps far back may stay blown, since toned down they turn grey or yellow | the mask `lamp`, mild: highlights −40, whites −30, saturation −20; lamp by lamp, keeping only the parts that were blown before the mask |
| White balance follows reference surfaces | The camera's auto white balance changes from photo to photo under the same light; surfaces that recur and are the same colour in reality (the lamps, a wall, someone's clothes) get the same colour in every photo | reference surfaces chosen per situation, with a model photo the person picks |
| A projector screen is a light source, and readable | It may be bright and a little flat in its white, with white, readable text, and a red logo stays red | the mask `projector screen`: exposure −0.4, highlights −55, whites −45, a little more saturation |
| No photo gets darker from matching | A series must not look underexposed | a check: the photo is too dark |
| The sky is set on its own | A bright sky makes the automatic exposure darken the whole photo, and a facade turns brown | the mask `sky` |
| Plants are green, flowers clear | Grey looks dead; in warm light more saturation only gives olive, and a red flower turns brown | the mask `plants`: saturation +25, temperature −5, tint −15 towards green; the mask `flowers`, for every colour: saturation +30, exposure +0.1, temperature −8 |
| Food looks good | The freshness should show | a mask for food (to come) |
| Skin tones are matched only between faces | Against a fixed target the skin turned green and unhealthy | one mask per person, with neck and hands |
| Photos the photographer barely touched: be careful | An automatic correction turned a face grey | closer to the camera's own picture |

## Yes or no

Nothing is masked in a delivery without a person's yes. Viska proposes a setting for the whole photo and one for the masked part, both are shown in the review, and the person says yes or no. Every answer and comment is learned into the rules: a general lesson here, a client's in its `brand/`, a photographer's in their soul file.
