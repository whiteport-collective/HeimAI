---
lang: en
worker: graphics-renderer
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  film:
    what: "The film's film.json beside the finished plate, as Viska wrote it with the person: the template, the client's design system, the plate, its word times, the cuts, the lifted words and the end"
    required: true
    format: [json]
    source: "motion-graphics' SKILL.md, The steps (2. film.json beside the clip) and the spoken-word template.md, film.json"
    date: 2026-12-13
  kind:
    what: "film for an MP4 with the plate, ready to deliver; overlay for the graphics layer alone with alpha, to lay over the plate in Resolve"
    required: true
    one_of: [film, overlay]
    source: "the hyperframes tool.md: render an MP4 for delivery, or build --overlay and render --format mov (ProRes 4444 with alpha, the first choice for Resolve)"
    date: 2026-12-13
  work:
    what: "A local work folder for the HyperFrames build: outside the repo, outside the plate's folder and any synced folder; build overwrites it"
    required: true
  out:
    what: "Where the render is written: a local path that does not exist yet, .mp4 for a film and .mov for an overlay, named for its version (<clip>-graphics-<n>)"
    required: true
    format: [mp4, mov]
    source: "the hyperframes tool.md, Output: renders go where --output says, a new name per version, never one that exists; --format mov for the overlay"
    date: 2026-12-13
---
# Graphics Renderer: the order form

The fields [Graphics Renderer](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  film: <work>/cidery/reel-1/film.json
  kind: film
  work: <local work>/hyperframes/cidery-reel-1
  out: <local work>/renders/cidery-reel-1-graphics-1.mp4
```

Before the worker starts, `worker.py check graphics-renderer <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **Write `film.json` first.** Which words are lifted, where the boxes sit and what the end says are Viska's choices with the person ([motion-graphics](../../skills/motion-graphics/SKILL.md), the craft); the worker builds what `film.json` says and never changes it. Its keys are in the [template](../../templates/spoken-word/template.md#filmjson).
- **The plate is cut finished,** with sound, and its `fps`, `width`, `height` and `duration` in `film.json` are the plate's own; the worker measures them and stops on a mismatch. Today's one template, spoken-word, fits a plate of 10 to 30 seconds ([its template.md](../../templates/spoken-word/template.md)).
- **The client's look is ready:** `tokens.css` and `film.css` with every role in the client's `brand/design-system/`. A client without `film.css` gets one from Viska and whoever owns the design system first; the worker never writes it.
- **Work locally.** The plate, `film.json` and the render are on this computer; video is rendered locally and copied to the drive when finished ([storage](../../skills/media-ingest/references/storage.md#working-and-sharing)).
