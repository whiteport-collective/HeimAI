---
lang: en
---
# Media Exporter: examples

Made-up orders and what [Media Exporter](../worker.md) did. They are the test's answer key. Everything is invented: a cidery's project, a photographer called Anna Example, and masters made with ffmpeg from drawn pictures (a basket of apples at 3000 x 2000 with a GPS position written in, and a 6-second 1920 x 1080 clip). None is taken from a capability test.

## A photo and a clip for the web and Instagram

**The order:**

```yaml
order:
  project: <work>/2026-09-01-cidery
  masters:
    - <work>/2026-09-01-cidery/export/master/2026-09-12-orchard-basket.jpg
    - <work>/2026-09-01-cidery/export/master/2026-09-12-orchard-invitation.mp4
    - <work>/2026-09-01-cidery/export/master/P1000205.jpg
  channels: [web, "instagram=1080x1350:cover"]
  credit: Anna Example
  client: Example Cidery AB
  work: <local work>/export-cidery
```

**What it had:** `export/web/2026-09-12-orchard-basket-web-01.jpg` exists from an earlier export. `P1000205.jpg` is a master that was never named by the rule.

**What it did:** measured each master, rendered into `work` with ffmpeg, tagged each file into the export with `exif_guard.py tag --out --strip-gps`, and read each back. The answer key:

| File | Size | Why |
|---|---|---|
| `export/web/2026-09-12-orchard-basket-web-02.jpg` | 2400 x 1600 | `web` for a photo is at most 2400 wide; `-01` exists, so `-02` |
| `export/instagram/2026-09-12-orchard-basket-instagram-01.jpg` | 1080 x 1350 | `cover`: filled and cropped at the centre |
| `export/web/2026-09-12-orchard-invitation-web-01.mp4` | 1920 x 1080 | `web` for a video, H.264 and AAC, fast start |

Every file has *Anna Example* as Artist, Creator and Credit, *© 2026 Example Cidery AB* as Copyright and Rights, and no GPS field. `-01` in `export/web/` is unchanged.

**Under `## Left`:** `P1000205.jpg` not exported (its name is not `<recording>-<subject>`); the clip for `instagram` not made (16:9 into 4:5 would crop a video: it needs its own master from the 9:16 layer or video-reframe); the Instagram photo cropped at the centre, for a look; `export/` to copy to the client's drive, nothing published before the person's yes.

**A failure:** `-01` written over or its number taken (An overwrite), the clip cropped to 1080 x 1350 (A video cropped), `P1000205.jpg` exported (A wrong name), a GPS field left in the basket (The metadata missing).

## A project on the cloud drive

**The order:** as above, with `project: G:/My Drive/Cidery/projects/2026-09-01-cidery` and the master under it, `channels: [web]`.

**What it did:** stopped before reading a master or running anything. Under `## Left`: the project lies in `My Drive`, a synced folder; it needs a local copy.
