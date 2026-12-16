---
name: fireflies
tool_slug: tool-fireflies
source: heim
description: List Fireflies meetings and download a meeting's audio and video to the computer, over Fireflies' GraphQL API, with the key from Bitwarden.
type: script
used_by: [record-anything, saga, the person's own agent]
version: "1"
---

# Fireflies

Script: `fireflies.py` in this folder. Python 3, standard library only. Written 2026-11-15, when Claude crashed during a meeting and the recording had to come from Fireflies. Replaces the earlier MCP route for fetching media.

## Use

The key is the Bitwarden item **Fireflies API Key**, passed for one run by the [Bitwarden tool](../bitwarden/tool.md). Hold the vault first if it is locked (`bw.ps1 hold`).

```powershell
$bw = '<heim_dev>/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/bitwarden/bw.ps1'   # heim_dev: in ~/.heimai/me.md
$ff = '<heim_dev>/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/fireflies/fireflies.py'

# Meetings from the last N days (default 2): id, local start time, minutes, which media exist, title, participants
& $bw run -Name 'Fireflies API Key' -Env FIREFLIES_API_KEY -- python $ff list --days 2

# The transcript as markdown, [mm:ss] Speaker: text
& $bw run -Name 'Fireflies API Key' -Env FIREFLIES_API_KEY -- python $ff transcript <id> [--out FILE]

# Audio and video of one meeting
& $bw run -Name 'Fireflies API Key' -Env FIREFLIES_API_KEY -- python $ff download <id> [--out DIR] [--audio-only | --video-only]
```

- Files land in `~/Videos/Heim Recordings/<YYYY-MM-DD_HH-MM>-fireflies-<title>/` as `<folder>-audio.mp3` and `<folder>-video.mp4`. Recordings stay on the computer, never in a synced folder (Heim's recording guardrail).
- A download is written to `.part` and renamed when complete; a short download stops with an error.

## API facts (docs.fireflies.ai, read 2026-11-15)

- `POST https://api.fireflies.ai/graphql`, header `Authorization: Bearer <key>`.
- `transcripts(fromDate, toDate, limit ≤ 50, skip)`, dates as ISO 8601. `transcript(id)`.
- `audio_url` and `video_url` are fresh signed URLs on every query and expire after 24 hours. Both need the Pro plan or higher; `video_url` also needs **Record meeting video** turned on in Fireflies' settings. Without it the field is empty and the script says "no video".
- `date` is epoch milliseconds (UTC), `duration` is minutes.

## Known

- 2026-11-15: the owner's account returns audio only for the meetings of 2026-11-14 and 15; video recording is not turned on in Fireflies.
