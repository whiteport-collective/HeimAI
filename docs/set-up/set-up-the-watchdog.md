---
title: Set up the Watchdog
description: Keep a Heim's timeline current twice a day with a GitHub Action, without any computer running
---

The Watchdog keeps a Heim running when nobody is watching. Twice a day it goes through every process in the Heim, marks what was missed, saves the timeline the glass shows, and tells you if the agents' computer has stopped. It runs on GitHub, so it needs no computer of your own and uses no AI credits.

:::note[Prerequisites]
A Heim repo on GitHub with a floor plan, `.heimai/heimai.yaml` or a `heim.yaml` at its root, and processes in its processes folder. See [Process files](../reference/process-files.md).
:::

## What it does

| When | What happens |
|---|---|
| 06:00 and 16:00 Swedish time (an hour later in summer) | The runner goes through every process, in the Heim and in the Heims inside it, and updates the timeline |
| A point's date has passed and it is still open | The point becomes missed, gets one history row, and shows as a consequence until it is dealt with |
| Anything changed | The Watchdog commits the processes and the timelines to the Heim |
| The Heim names a Lighthouse that has not reported for 26 hours | It opens one GitHub issue, "The agents are asleep", and GitHub mails it to you |
| The repo is a template repo | Nothing: a template is not a Heim, so it gets no timeline and no commits. A Heim made from it runs as usual |

## Set it up

1. Copy `watchdog/heim-run.mjs` from HeimAI into the Heim's runner folder, in a folder named `runner`:

   | Floor plan | Copy it to |
   |---|---|
   | `.heimai/heimai.yaml` | `.heimai/machine/runner/heim-run.mjs` |
   | `heim.yaml` at the root | `.heim/runner/heim-run.mjs` |

2. Next to it, add a `.source` file that names where it came from and the version: `from: HeimAI/watchdog` and `version: 0.2.2`.
3. Copy `watchdog/watchdog.yml` into the Heim as `.github/workflows/watchdog.yml`. It is also shown below.
4. On GitHub, open the Heim's **Actions** tab and run **Watchdog** once by hand.
5. Check that the run committed `timeline.json` in the runner's folder.

:::caution[Today the copy is by hand]
The sync that fetches the runner from HeimAI by itself is not built yet. Until it is, copy a new version when one is released. If `machine:` in `heimai.yaml` moves the runner's folder, change the runner's path in the workflow to match.
:::

## The workflow

```yaml
name: Watchdog

on:
  schedule:
    - cron: "0 5 * * *"    # 06:00 in Sweden in winter, 07:00 in summer
    - cron: "0 15 * * *"   # 16:00 in winter, 17:00 in summer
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
      # A template repo is not a Heim: a Heim made from it gets the Watchdog, the template itself
      # gets no timeline and no commits twice a day (0.2.2). A scheduled run's event carries no
      # repository, so the API is asked.
      - name: Is this a template?
        id: template
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          if [ "$(gh api "repos/$GITHUB_REPOSITORY" --jq .is_template)" = "true" ]; then
            echo "A template repo: nothing to run until a Heim is made from it."
            echo "skip=true" >> "$GITHUB_OUTPUT"
          fi

      - uses: actions/checkout@v4
        if: steps.template.outputs.skip != 'true'

      - name: Run the processes and update the timeline
        if: steps.template.outputs.skip != 'true'
        run: |
          runner=.heimai/machine/runner/heim-run.mjs
          [ -f "$runner" ] || runner=.heim/runner/heim-run.mjs
          node "$runner" --by watchdog

      - name: Tell the owner
        if: steps.template.outputs.skip != 'true'
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          notify=.heimai/machine/notify.txt
          [ -f "$notify" ] || notify=.heim-notify.txt
          [ -s "$notify" ] || exit 0
          while IFS=$'\t' read -r title text; do
            [ -n "$title" ] || continue
            open=$(gh issue list --state open --search "\"$title\" in:title" --json number --jq length)
            if [ "$open" = "0" ]; then
              gh issue create --title "$title" --body "$text"$'\n\n'"From the Watchdog, $(date -u '+%Y-%m-%d %H:%M') UTC."
            fi
          done < "$notify"

      # The runner changes only process files and its own timelines, in this Heim and in the Heims
      # inside it, so everything that changed in the checkout is saved, except the note for the owner.
      # The note is removed, not left out of `git add`: git stops when an excluded path is one
      # .gitignore already ignores (0.2.1).
      - name: Save to git
        if: steps.template.outputs.skip != 'true'
        run: |
          git config user.name "The Watchdog"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          rm -f .heim-notify.txt .heimai/machine/notify.txt
          git add -A
          git diff --cached --quiet && exit 0
          git commit -m "watchdog: the timeline, $(date -u '+%Y-%m-%d %H:%M') UTC"
          git pull --rebase
          git push
```

## Watch the Lighthouse

To be told when the agents' computer stops, name it in the floor plan, `.heimai/heimai.yaml` or `heim.yaml`:

```yaml
lighthouse: my-lighthouse
```

The Lighthouse's agents run the same runner with `--by lighthouse`, which writes `lighthouse.json` in the runner's folder with the time of the last round. When that time is more than 26 hours old, the Watchdog raises the issue once, and keeps the house running until the agents wake.

## Update from 0.2.2

Copy the new `heim-run.mjs` over the old one, and set `version: 0.2.3` in `.source`; the workflow is the same. A process whose script sets nothing, `export default {}`, now counts: a process at its own pace, open while it has open points, with no last day. Before, such a file was skipped, and a setting such as `prepare` had to be added only to make it show. See [Process files](../reference/process-files.md).

## Update from 0.2.1

Copy the new `watchdog.yml` over the old one, and set `version: 0.2.2` in `.source`; the runner is the same. The workflow now does nothing in a template repo, so a template keeps no timeline of its own and every Heim made from it starts without one. A Heim that is not a template runs as before.

## Update from 0.2.0

Copy the new `watchdog.yml` over the old one, and set `version: 0.2.2` in `.source`; the runner is the same. The 0.2.0 workflow left the note for the owner out of `git add` by name, and git stops with an error when that file is one the Heim's `.gitignore` already ignores. Every run then failed at **Save to git**, after the issues were opened but before anything was committed.

## Update from 0.1.0

1. Copy the new `heim-run.mjs` over the old one, and set `version: 0.2.2` in `.source`.
2. Copy the new `watchdog.yml` over the old one. The old workflow saved only `tasks` and `.heim`, so it would miss a Heim's `.heimai/` folder and the Heims inside it.
