---
title: Set up the Watchdog
description: Keep a Heim's timeline current twice a day with a GitHub Action, without any computer running
---

The Watchdog keeps a Heim running when nobody is watching. Twice a day it goes through every process in the Heim, marks what was missed, saves the timeline the glass shows, and tells you if the agents' computer has stopped. It runs on GitHub, so it needs no computer of your own and uses no AI credits.

:::note[Prerequisites]
A Heim repo on GitHub with a `heim.yaml` at its root and processes under `tasks/`. See [Process files](../reference/process-files.md).
:::

## What it does

| When | What happens |
|---|---|
| 06:00 and 16:00 Swedish time (an hour later in summer) | The runner goes through every process and updates the timeline |
| A point's date has passed and it is still open | The point becomes missed, gets one history row, and shows as a consequence until it is dealt with |
| Anything changed | The Watchdog commits the processes and `.heim/timeline.json` to the Heim |
| The Heim names a Lighthouse that has not reported for 26 hours | It opens one GitHub issue, "The agents are asleep", and GitHub mails it to you |

## Set it up

1. Copy `watchdog/heim-run.mjs` from HeimAI into the Heim as `.heim/runner/heim-run.mjs`, with a `.heim/runner/.source` file that names where it came from and the version, such as `from: HeimAI/watchdog` and `version: 0.1.0`.
2. Copy `watchdog/watchdog.yml` into the Heim as `.github/workflows/watchdog.yml`. It is also shown below.
3. On GitHub, open the Heim's **Actions** tab and run **Watchdog** once by hand.
4. Check that the run committed `.heim/timeline.json`.

:::caution[Today the copy is by hand]
The sync that fetches the runner from HeimAI by itself is not built yet. Until it is, copy a new version when one is released.
:::

## The workflow

```yaml
name: Watchdog

on:
  schedule:
    - cron: "0 5 * * *"
    - cron: "0 15 * * *"
  workflow_dispatch:

permissions:
  contents: write
  issues: write

concurrency:
  group: watchdog
  cancel-in-progress: false

jobs:
  watch:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4

      - name: Run the processes and update the timeline
        run: node .heim/runner/heim-run.mjs --by watchdog

      - name: Tell the owner
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          [ -s .heim-notify.txt ] || exit 0
          while IFS=$'\t' read -r title text; do
            [ -n "$title" ] || continue
            open=$(gh issue list --state open --search "\"$title\" in:title" --json number --jq length)
            if [ "$open" = "0" ]; then
              gh issue create --title "$title" --body "$text"$'\n\n'"From the Watchdog, $(date -u '+%Y-%m-%d %H:%M') UTC."
            fi
          done < .heim-notify.txt

      - name: Save to git
        run: |
          git config user.name "The Watchdog"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add tasks .heim
          git diff --cached --quiet && exit 0
          git commit -m "watchdog: the timeline, $(date -u '+%Y-%m-%d %H:%M') UTC"
          git pull --rebase
          git push
```

## Watch the Lighthouse

To be told when the agents' computer stops, name it in `heim.yaml`:

```yaml
lighthouse: my-lighthouse
```

The Lighthouse's agents run the same runner with `--by lighthouse`, which writes `.heim/lighthouse.json` with the time of the last round. When that time is more than 26 hours old, the Watchdog raises the issue once, and keeps the house running until the agents wake.
