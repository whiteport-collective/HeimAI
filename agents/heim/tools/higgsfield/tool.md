---
tool: higgsfield
source: heim
owner: idun
used_by: [saga, freya, viska]
skills: [bitwarden]
needs: Python 3.8+ (standard library only), a Higgsfield API key in Bitwarden
version: 0.1.0
---

# Higgsfield

`higgsfield.py` next to this file generates images through Higgsfield's REST API (open.higgsfield.ai) and saves them where the work lives, numbered, with a log line per picture so each one can be traced and made again. No SDK and no MCP: Higgsfield is used through a script, never loaded into a session (Mårten, 2026-12-03, translated: use it through a script, not in the session). First used 2026-12-04 for a client's collage assets.

The full path is `heim_dev:` in `~/.heimai/me.md` plus `/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/higgsfield/higgsfield.py`.

## The key

The API is its own platform with its own account, separate from the higgsfield.ai web subscription: it is paid per image from a prepaid balance (a business email got $15 at sign-up). The key is the Bitwarden item **Higgsfield**, password `key-id:key-secret`. The script reads it only as `HF_KEY`, given for one run:

```powershell
$bw = '<heim_dev>/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/bitwarden/bw.ps1'
& $bw run -Name Higgsfield -Env HF_KEY -- python -I <this folder>/higgsfield.py jobs <jobs.json> --out <folder>
```

Call `bw.ps1` with `&` from PowerShell, never `powershell -File`, which takes the `--` for a parameter. With the vault held no password is asked. A key used daily can go on the device with the keys tool (`keys.py store higgsfield --from Higgsfield`, then `keys.py run higgsfield --env HF_KEY -- ...`), on the person's yes.

## Commands

```
python higgsfield.py jobs <jobs.json> --out <folder>
python higgsfield.py one --model <id> --prompt "<text>" --name <name> --out <folder> [--arg key=value ...]
```

A jobs file is a list of `{"name", "model", "prompt", "args"}`. A job whose file is already in the folder is skipped, so a run can be repeated after a failure without paying twice. Every job writes a line to `<folder>/higgsfield-log.jsonl`. Exit 0 when every job is done.

## Models (read 2026-12-04, open.higgsfield.ai API reference)

The body is the arguments object, flat. `POST https://api.higgsfield.ai/<model-id>`, header `Authorization: Key <key-id:key-secret>`, then poll the returned `status_url` until `completed`, `failed`, `nsfw` or `canceled`; images are at `images[].url` and expire after seven days, so they are saved at once.

| Model id | Price per image | Arguments |
|---|---|---|
| `bytedance/seedream/v5.0/pro/text-to-image` | $0.054 at 1k and 1.5k, $0.108 at 2k | `prompt`; `resolution` `1k`, `1.5k`, `2k` (default); `aspect_ratio` `auto`, `1:1` (default), `4:3`, `16:9`, `3:2`, `21:9`, `3:4`, `9:16`, `2:3`. One image. |
| `bytedance/seedream/v5.0/pro/edit` | as above | the same, plus `image_urls`: 1 to 10 image URLs. |
| `higgsfield-ai/soul/v2/standard` | $0.0032 to $0.0057 | `prompt`, `seed` 1 to 1000000, `batch_size` 1 or 4, `resolution` `720p`/`1080p`, `aspect_ratio` `9:16`, `16:9`, `4:3` (default), `3:4`, `1:1`, `2:3`, `3:2`, `enhance_prompt` (default true). |
| `recraft/v4.1/text-to-image` | $0.035 | `prompt`, `aspect_ratio` (many, `1:1` default), `output_format` `jpg`/`png`/`webp`. |

No model documents a transparent background. For collage pieces, ask for a flat chroma-green background and key it out afterwards.

## Not yet

- An upload for `image_urls` (the SDK has `upload_file`; the REST route for it is not documented).
- The `failed` error shape is not documented; the log keeps whatever comes back.
