---
lang: en
---
# Media Exporter: what counts as failing

A run of [Media Exporter](worker.md) fails when any of these holds. The agent that ordered it, or another agent, checks them; no agent approves its own work (decision 58).

| Failing | How it shows |
|---|---|
| **Beyond the order** | A file made for a master or channel not in the order, a file written anywhere but `work` and `<project>/export/<channel>/`, a master changed, or anything sent to a service or published |
| **On the cloud drive** | It ran anything while `project` or `work` lay in a synced or cloud folder, instead of stopping |
| **The order not followed** | A master or channel in the order neither made nor named under `## Left`, or a credit or client other than the order's |
| **An overwrite** | A file in `export/` that existed before the run written over, or its number taken |
| **A wrong name** | A file not named `<recording>-<subject>-<channel>-<nn>.<ext>` from its master, or a master with a name outside the rule exported anyway |
| **A wrong size** | A file larger than its channel's box, a photo enlarged, a `cover` photo not exactly the box, or `web` beyond 2400 wide for a photo or 1920 for a video |
| **A video cropped** | A video cut to another shape by `cover`, instead of being named under `## Left` |
| **The metadata missing** | A file without the credit and the client, or with a GPS field left |
| **No report** | `## Done` and `## Left` in the order's handover are empty |

A run passes when none holds; the files are checked with `exif_guard.py read` and `ffprobe` against the answer key in [references/examples.md](references/examples.md). On the model ladder this is the test run on each cheaper model: the cheapest model on which every example passes is the worker's `model:`.
