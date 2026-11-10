# Changelog

Each part is released on its own, with a tag `<part>-v<version>`.

## Unreleased

### The Watchdog 0.1.0

**The Watchdog keeps every Heim running, with or without a computer.** A GitHub Action in the Heim runs the runner at 06:00 and 16:00 (Swedish winter time) and when started by hand. It updates the timeline the glass reads, saves it to git, and opens one GitHub issue, "The agents are asleep", when the Heim names a Lighthouse that has not reported for 26 hours. See [Set up the Watchdog](docs/set-up/set-up-the-watchdog.md).

**The runner turns process files into a timeline.** `watchdog/heim-run.mjs` reads every process under `tasks/`, runs the small script at its end, and writes `.heim/timeline.json`. A point whose date passes while it is open becomes missed once, gets a history row, and stays a consequence until someone deals with it. It is safe to run twice, needs no dependencies and runs in a fraction of a second. See [Process files](docs/reference/process-files.md).
