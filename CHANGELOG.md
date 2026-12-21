# Changelog

Each part is released on its own, with a tag `<part>-v<version>`.

## Unreleased

### The agents 0.4.3

**The way in starts from what the person wants.** The text on firstrun.heimai.org is now the person's own request, in their voice: they are thinking of using Heim, ask the agent to read how it works at this release, to explain what Heim would give them so they can decide whether it is right for them, and, if they go on, to explain each step and what it gives before it is taken. The first install begins there: Idun asks what they work with and what they want help with, says what Heim gives (agents in Claude that already know them, recurring work taken over, one place to see it all, their yes to everything) and only what it does today, and says what each step gives access to at that step ([first-install](agents/heim/skills/onboarding/references/first-install.md)). It also checks that the template carries the release before a Heim is made from it.

### The agents 0.4.2

**The first install ends only when the agents answer.** The sync is the last step of the foundation and gates Idun's first handover: it is checked that `~/.heimai/me.md` names the person's own Heim and that `/idun` points to it from any folder, and an installation that stopped earlier is picked up where it stopped instead of done again ([first-install](agents/heim/skills/onboarding/references/first-install.md)). PyYAML is installed in the person's own folder also on a Python that calls itself externally managed, and the steps for Mac and Windows name every program with its check.

Also in this release: the post format for social media (two files per post, its record and its numbers over time as CSV, in year and month folders), followed by the readers, the publish workers, social-round, youtube-api and Viska Studio, and checked by rule-check.

### The agents 0.4.1

**Idun finds the Heims you were added to.** The first install now looks for a Heim in every repo the person can reach, also one they were added to as a collaborator without being in its organization, which is how people often join a client's or a team's Heim. The glass is checked by its own Heim menu: a Heim whose organization already has HeimAI Glass shows there and needs nothing more.

### The agents 0.4.0

**The way in is Idun, step by step.** firstrun.heimai.org now gives a text to paste into your AI tool: it makes the agent Idun from this repo pinned to this release, and she takes the foundation one step and one yes at a time with standard commands (the package manager, the GitHub CLI, the template, the sync), saying for each step what it gives, what it runs and why ([first-install](agents/heim/skills/onboarding/references/first-install.md)). No password or key passes through the agent, and no standing permission is written. HeimAI is cloned at the release so every script run is the release, and heim-sync now takes a checkout on a release tag as reviewed content. The installation does the foundation only and ends in Idun's first handover, where every function is presented with its value and what it installs. `npx heimai` stays, as the one-command alternative for those who trust Whiteport.

Also in this release: the chain of a social media action run step by step, SoMe Studio's runtime calls, the issues and Paperclip apps, the logins round (`show-logins`), the Lighthouse's development channel, a lightbox and halftone print for generated images, and image generation that researches the look first. heim-install's npm build reads the names it refuses from a private list instead of carrying them.

### The agents 0.3.0

**Another method taken in through the nine layers.** An import of a whole method now starts with an analysis: the method is read as a whole and proposed in Heim's nine layers, with what is not taken and why and how its rules map onto Heim's, and shown to the person before anything is taken ([source-import](agents/heim/tools/source-import/tool.md#analyse-the-method-first)). The first is BMad 7.2.1 ([the analysis](agents/bmad/analysis.md)). BMad 7 ships its workflows as templates its own installer renders in each project, so source-import can now render them at import (`render:` in a recipe, in Jinja2's sandbox, the source's code never run): the Heim gets plain Markdown and no installer. Mimir builds with four of them: `build-loop` (plan, implement, review and present, from a page's approved spec to "built"), `code-review-panel`, `e2e-tests` and `project-context`. They replace BMad 6's dev-story and document-project. Running an import that renders needs jinja2 on that computer; a Heim needs nothing new.

### The agents 0.2.1

**An imported skill reaches the agents that use it.** `source-import` now gives a source's skills to every agent its recipe names in `used_by:`, adding them to the persona's `skills:` (also on its own: `source_import.py give agents/<source>/import.yaml`), and rule-check finds one that is missing (`import-not-given`). Before, a Heim that woke Freya or Mimir never got Taste, since heim-sync takes only what a persona names. Freya, Mimir and Viska now have Taste's `design-taste-frontend`. See [Get and update your agents](docs/set-up/get-and-update-your-agents.md).

### The agents 0.2.0

**Every agent and everything they use.** `agents/` now carries all of HeimAI's agents, not only Idun and Saga: Freya (UX design), Mimir (implementation), Viska (photo, film and social media), and the ravens Hugin and Munin, who read and answer on the social media on the person's approval. With them come 50 skills, 86 tools and 37 workers (narrow agents any agent can order, each with its own order form and model, such as the Story Selector, the Resolve Editor and the Deep Reviewer), the templates and guardrails they use, the BMad skills Mimir builds with (`agents/bmad/`) and the design taste skills (`agents/taste/`). A Heim takes what it wakes with heim-sync, as before; see [Get and update your agents](docs/set-up/get-and-update-your-agents.md).

Every example uses fictional names. Known gap: heim-install's welcome reads its words from the glass's install pages, which are not in this repo yet, so one of its tests fails here.

### The agents 0.1.0

**A new Heim starts with Idun and Saga.** The new part `agents/` holds HeimAI's own agents, kept by source and then by layer, in `agents/heim/`. This first release carries what a new Heim needs to get going: Idun, who gets you started and builds new agents with you, and Saga, who writes the brief and the impact map. With them come seven skills (`onboarding`, `manage-capabilities`, `brief`, `impact-map`, `project-setup`, `handover`, `soul-files`), the tools, templates and guardrails they use, and their dependencies. The template, heimai-template, carries them already woken. See [Get and update your agents](docs/set-up/get-and-update-your-agents.md).

**A thread as soon as a product takes shape.** The session lines every agent reads say that when an agent sees a product taking shape, it makes the product's thread at once, a process file in the Heim's processes folder with the plan as its points, and sharpens it as the work goes on, also while Saga writes the brief.

**heim-sync updates a Heim's agents from a clone of HeimAI.** It copies only what the Heim has woken (`agents_woken:` and `capabilities:` in the floor plan), writes a `.source` with the version and a fingerprint of every file, writes the pointers Claude Code, Codex and Copilot read, and keeps the Heim's own changes in `customizations/`. It is run by hand for now; the GitHub Action that runs it comes later.

Governance, the storage audit, the skills for keys and recordings, and the agents Freya, Mimir and Viska are not in this release.

### The repo

**A way in for someone new.** The [README](README.md) says what Heim is and walks through starting a Heim in five steps, from Add a Heim at app.heimai.org to seeing everything in the glass, and links the example Heim. The [roadmap](ROADMAP.md) lists honestly what is not there yet, and [CONTRIBUTING.md](CONTRIBUTING.md) explains how to report a problem or suggest a change, and why only released parts land here. The README and the roadmap say what an alpha means here: it works, it is not yet a finished product, and it is shared in person for now. The roadmap adds talking with your agents in the glass.

### The Watchdog 0.2.3

**A process at its own pace.** A process whose script sets nothing, `export default {}`, now counts: it is open while it has open points, with no last day and nothing missed. Before, the runner skipped such a file, so a project worked through at its own pace needed a made-up setting to show. A file with no script is still skipped. Only `heim-run.mjs` changed; see [Set up the Watchdog](docs/set-up/set-up-the-watchdog.md), "Update from 0.2.2", and [Process files](docs/reference/process-files.md).

### The Watchdog 0.2.2

**A template repo is left alone.** The workflow asks GitHub whether the repo is a template, and when it is, it skips every step: a template keeps no timeline and gets no commits twice a day, and a Heim made from it starts clean. Only `watchdog.yml` changed; see [Set up the Watchdog](docs/set-up/set-up-the-watchdog.md), "Update from 0.2.1".

### The Watchdog 0.2.1

**The workflow saves again.** In a Heim whose `.gitignore` ignores the note for the owner, the 0.2.0 workflow stopped at **Save to git** on every run, after the issues were opened but before the timeline was committed. The note is now removed before `git add -A`. Only `watchdog.yml` changed; see [Set up the Watchdog](docs/set-up/set-up-the-watchdog.md), "Update from 0.2.0".

### The Watchdog 0.2.0

**The runner reads the Heim's floor plan.** It finds the processes and writes its timeline where `.heimai/heimai.yaml` says, by default `.heimai/tasks/` and `.heimai/machine/`, and falls back to `tasks/` and `.heim/` for a Heim with only a root `heim.yaml`. The workflow works with both, and saves the Heims inside the Heim too. See [Set up the Watchdog](docs/set-up/set-up-the-watchdog.md), which also says how to update from 0.1.0.

**Heims inside the Heim run on their own.** A folder with its own floor plan and processes folder, such as a project, is run after the outer Heim and gets its own timeline. See [Process files](docs/reference/process-files.md).

**Processes that come back.** A script with `every` lays out its points a year ahead: bills, draws, card charges, credits with their interest and their way to zero, and income, where a month that never came becomes a consequence. Daily routines get a point every day, note values such as mood and energy, and write a missed day as skipped once. The timeline sums what must be on each account the next 45 days. See [Recurring processes](docs/reference/recurring-processes.md).

**Steps run one at a time.** A process with `## Steps` and a `## Log` shows each run of its steps, each done at its time or open.

**A script the runner cannot use is a script error,** with the reason, never a wrong timeline. Scripts may now run for two seconds instead of 200 milliseconds.

### The Watchdog 0.1.0

**The Watchdog keeps every Heim running, with or without a computer.** A GitHub Action in the Heim runs the runner at 06:00 and 16:00 (Swedish winter time) and when started by hand. It updates the timeline the glass reads, saves it to git, and opens one GitHub issue, "The agents are asleep", when the Heim names a Lighthouse that has not reported for 26 hours. See [Set up the Watchdog](docs/set-up/set-up-the-watchdog.md).

**The runner turns process files into a timeline.** `watchdog/heim-run.mjs` reads every process under `tasks/`, runs the small script at its end, and writes `.heim/timeline.json`. A point whose date passes while it is open becomes missed once, gets a history row, and stays a consequence until someone deals with it. It is safe to run twice, needs no dependencies and runs in a fraction of a second. See [Process files](docs/reference/process-files.md).
