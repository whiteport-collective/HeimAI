---
tool: nano-banana
source: heim
owner: idun
used_by: [viska, freya, saga]
skills: [image-generation, bitwarden]
needs: Python 3.9+ (standard library only), a Gemini API key in Bitwarden
version: 0.1.0
---

# Nano Banana

`nano_banana.py` next to this file makes images with Google's Gemini image models (the Nano Banana family) through the Gemini API over HTTP, and saves them numbered where the work lives, with a log line per picture so each one can be traced and made again. No SDK and no MCP. Built 2026-12-18 (Mårten, translated: "Higgsfield has lots of good things, but if they use the same models anyway, I think we can call them ourselves now that we have the lightbox for assets"). How to prompt and what to look for in the result is the [image-generation](../../skills/image-generation/SKILL.md) skill.

The full path is `heim_dev:` in `~/.heimai/me.md` plus `/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/nano-banana/nano_banana.py`; in a synced Heim, `.heimai/agents/heim/tools/nano-banana/nano_banana.py`.

## The key

The Bitwarden item **Gemini API Key**, Whiteport's Google project, billed afterwards (Tier 2, postpay). The script reads it only as `GEMINI_API_KEY`, given for one run:

```powershell
$bw = '<heim_dev>/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/bitwarden/bw.ps1'
& $bw run -Name 'Gemini API Key' -Env GEMINI_API_KEY -- python -I -u <this folder>/nano_banana.py jobs <jobs.json> --out <folder>
```

With the vault held (`bw.ps1 hold`) no password is asked.

## Commands

```
python nano_banana.py models                                   the image models the key can use; costs nothing
python nano_banana.py jobs <jobs.json> --out <folder> [--max-usd 1.00] [--dry]
python nano_banana.py one --prompt "<text>" --name <name> --out <folder> [--model <id>] [--aspect 1:1] [--size 2K]
                          [--transparent] [--ref <image> ...] [--count 1] [--max-usd 1.00] [--dry]
```

A jobs file is a list of `{"name", "prompt", "model", "aspect", "size", "transparent", "refs", "count"}`; only `name` and `prompt` are required. Each image is one call, saved as `<name>-<nn>.png`, never over a file there. A job whose count of files is already in the folder is skipped, so a run can be repeated after a failure without paying twice. Before it sends anything the run prints what it will cost and **refuses a run over `--max-usd`** (default 1.00 USD), so money beyond that is asked for first ([ask-before-cost-and-consent](../../guardrails/ask-before-cost-and-consent.md)). `--dry` says what would be sent and what it costs, and sends nothing. Every image writes a line to `<folder>/nano-banana-log.jsonl`: the file, the model, the prompt, the settings, the tokens and the price. Exit 0 when every image is made, 1 when one failed, 2 for bad arguments, no key or over the limit.

## Models (read 2026-12-18, ai.google.dev/gemini-api/docs/image-generation and /pricing)

`POST https://generativelanguage.googleapis.com/v1beta/models/<id>:generateContent`, header `x-goog-api-key`, body `contents[].parts[]` (the prompt as `text`, each reference as `inlineData`) and `generationConfig: {responseModalities: ["TEXT","IMAGE"], imageConfig: {aspectRatio, imageSize, background}}`. The image is the `inlineData` part of the answer that is not a `thought`. One image per call.

| Model id | Name | USD per image (1K / 2K / 4K) | Notes |
|---|---|---|---|
| `gemini-nano-banana-3` | Nano Banana 3 | 0.0336 / 0.0504 / 0.113; 8K 0.3402 | The default. The only one with `background: "TRANSPARENT"` (a PNG with alpha). |
| `gemini-nano-banana-2.1` | Nano Banana 2.1 | 0.0336 / 0.0504 / 0.113 | Stable. |
| `gemini-3.1-flash-image` | Nano Banana 2 | 0.067 / 0.101 / 0.151 | Also `0.5K`. |
| `gemini-3.1-flash-lite-image` | Nano Banana 2 Lite | 0.0336 at 1K | Not made for several references. |
| `gemini-3-pro-image` | Nano Banana Pro | 0.134 / 0.134 / 0.24 | |
| `gemini-2.5-flash-image` | Nano Banana (legacy) | 0.039 up to 1024 px | Deprecated. |

Aspect ratios: `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`, and on the newer models `1:4`, `4:1`, `1:8`, `8:1`. Up to 14 reference images. Every image carries Google's invisible SynthID watermark, no visible mark. The batch API is half the price and not used here yet. Prices change: read the pricing page again before a large run, and correct `PRICES` in the script.

## Not yet

- The batch API (half price, answers within a day) for runs that can wait.
- The `models` list read against this table: run it once with the key and correct the ids if Google names them otherwise.
- `imageSize` is reported ignored by some developers with references present; the log keeps the file, so check its size.
