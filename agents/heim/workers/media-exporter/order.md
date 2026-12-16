---
lang: en
worker: media-exporter
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  project:
    what: "The project's folder, <start-date>-<project>, as a local working copy on this computer: never a path in a synced or cloud folder (Google Drive, Shared drives, My Drive, OneDrive, Dropbox, iCloud, Box)"
    required: true
  masters:
    what: "The finished files the person approved for these channels, as a list of paths in <project>/export/master/, each named <recording>-<subject>.<ext> in lowercase letters, digits and hyphens"
    required: true
    format: [jpg, jpeg, tif, tiff, mp4, mov]
    source: "media-export's SKILL.md, The source: Resolve exports the edited images at full size (JPEG or TIFF) to export/master/ and renders the timeline there; the resolve tool's renders are .mp4, steady's .mov"
    date: 2026-12-13
  channels:
    what: "The channels to make files for, as a list: web, or <name>=<W>x<H>:fit or <name>=<W>x<H>:cover from the client's communication/channels/ or the media brief (instagram=1080x1350:cover)"
    required: true
  credit:
    what: "The photographer or filmmaker of every master in this order, as their soul file names them; masters by different people are separate orders"
    required: true
  client:
    what: "The client, as the copyright holder written into every file (© <year> <client>)"
    required: true
  work:
    what: "A local work folder for the channel renders before they are tagged: outside the project, the repo and any synced folder"
    required: true
---
# Media Exporter: the order form

The fields [Media Exporter](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  project: <work>/2026-09-01-cidery
  masters:
    - <work>/2026-09-01-cidery/export/master/2026-09-12-orchard-basket.jpg
    - <work>/2026-09-01-cidery/export/master/2026-09-12-orchard-invitation.mp4
  channels: [web, "instagram=1080x1350:cover"]
  credit: Anna Example
  client: Example Cidery AB
  work: <local work>/export-cidery
```

Before the worker starts, `worker.py check media-exporter <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **Only what the person approved.** The masters are the person's: exported from Resolve with their selection, colour, crop and cut ([media-export](../../skills/media-export/SKILL.md), The source). The worker makes channel files of them and judges nothing; consent for people in the pictures is settled before the order (media-export, Metadata). RAW never goes to a channel.
- **Name the masters.** Set Resolve's export to name each master `<recording>-<subject>`; the worker builds every channel file's name from it and refuses a master named otherwise.
- **The channels' sizes** come from the client's `communication/channels/` and the media brief, written as `<name>=<W>x<H>:fit` (inside the box, never enlarged) or `:cover` (filling the box, cropped at the centre), the syntax of [image-to-glass](../../tools/image-to-glass/tool.md#formats-for-a-channel). `web` alone is [ffmpeg](../../tools/ffmpeg/tool.md)'s default. A video is never cropped to another shape: an upright 9:16 is the clip's own layer (video-edit) or [video-reframe](../../tools/video-reframe/tool.md), exported as a master of its own.
- **Work on a local copy,** and copy `export/<channel>/` to the client's drive in one checked go afterwards ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing)). Publishing is a later yes of the person's ([publish-approval](../../guardrails/publish-approval.md)).
