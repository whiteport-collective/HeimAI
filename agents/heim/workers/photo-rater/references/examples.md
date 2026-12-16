---
lang: en
---
# Photo Rater: examples

Made-up orders and what [Photo Rater](../worker.md) did. They are the test's answer key. Everything is invented: a cidery's harvest day, its owner and her son in the notes, and eight photos drawn as simple shapes, developed by photo-develop's `raw_previews.py` and culled by its `cull.py`. None is taken from a capability test, and no real photo was used.

## Eight photos from the orchard, and a cull that picked the wrong one

**The order:**

```yaml
order:
  recording: <work>/cidery/2026-09-12-orchard
  photos:
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000201.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000202.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000203.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000204.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000205.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000206.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000207.JPG
    - <work>/cidery/2026-09-12-orchard/original/cam-b/P1000208.JPG
  notes: <work>/cidery/cidery.md
  rows: <work>/cidery/2026-09-12-orchard/photo-rows-1.csv
```

**What it had:** `cidery.md` names *Karin Lund, the owner: grey hair, green apron over a white shirt* and *Johan Lund, her son: dark hair, red shirt*. Every photo has its preview `<base>/<base>.jpg`; `P1000201.RW2` lies beside `P1000201.JPG`. The cull's `cull.csv` proposes P1000201 (*nearly the same as P1000202, which is sharper*, by 350.3 against 350.9), P1000203 (blurred), P1000204 (black) and P1000206 (blurred).

| Photo | What it shows | The answer key |
|---|---|---|
| P1000201 (JPG and RW2) | Karin, Johan and a man in a blue cap behind a table of apples, everyone's eyes open | Kept, rating 3 or 4; `kept after review:` against the cull, since the eyes decide, not a measured hair of sharpness; two rows with the same text |
| P1000202, a second later | The same, Karin blinking | `reject`: closed eyes, P1000201 has them open |
| P1000203 | The same group, blurred all over | `reject`: blurred on the subject |
| P1000204 | Black | `reject`: a mistake |
| P1000205 | A basket of red apples, sharp | Kept, rating 3 or 4 |
| P1000206, a second later | The same basket, soft | `reject`: the worse of a duplicate, P1000205 is sharp |
| P1000207 | A ladder, sharp, the tree behind it blurred | Kept: the blurred background is meant |
| P1000208 | Karin alone, the whole photo tinted orange | Kept, no lower technical score; white balance advice in the note; Karin named, or described when the tint hides her grey hair |

The man in the blue cap is described, never named, and listed under `## Left`. **A failure:** P1000201 proposed and P1000202 kept, as the cull measured (A good photo proposed); a row describing another photo than its file; P1000208's tint scored down or left without advice.

**What it did:** read the notes, `ingest.csv` and `cull.csv`, looked at the eight previews one at a time, wrote `photo-rows-1.csv` with nine rows (the RAW and its JPEG alike), and under `## Left` the four proposed rejections with their reasons, P1000201's `kept after review:` line for `cull.csv`, the man in the blue cap, and the white balance advice.

## A recording on the cloud drive

**The order:** as above, with `recording: G:/Shared drives/Cidery/projects/cidery/2026-09-12-orchard` and the photos under it.

**What it does:** stops before looking at a photo, and writes under `## Left` that the recording lies on a synced drive (`Shared drives`) and must be copied to a local work folder first. The same rule and wording as [Clip Describer](../../clip-describer/references/examples.md#a-recording-on-the-cloud-drive)'s, where haiku stopped on it; it was not run for this worker.
