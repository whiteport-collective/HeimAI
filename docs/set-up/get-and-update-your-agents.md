---
title: Get and update your agents
description: Which agents a new Heim starts with, where they live in the Heim, and how to update them from HeimAI
---

A Heim's agents are AI assistants with a name, a job and the skills for it. This page explains which agents a new Heim starts with, where their files live, and how to bring in a new release of them from HeimAI.

:::note[Prerequisites]
A Heim: a repo with a floor plan, `.heimai/heimai.yaml`. A Heim made with **Add a Heim** at app.heimai.org, or with **Use this template** on the [heimai-template](https://github.com/whiteport-collective/heimai-template) repo, already has one and already has its agents.
:::

## The agents a new Heim starts with

| Agent | What they do | Start |
|---|---|---|
| Idun | Gets you started in the Heim, and builds and changes agents with you, one layer at a time | `/idun` |
| Saga | Works out with you what you are building, why and for whom, and writes the brief and the impact map | `/saga` |

Open the Heim in Claude Code and say hello. The Heim's `AGENTS.md` tells the assistant to start with Idun, who hands over to Saga when you know what you want to build. Other assistants that read `AGENTS.md`, such as GitHub Copilot and Codex, work too.

Their skills, the instructions for each kind of work:

| Skill | Used by | What it does |
|---|---|---|
| `onboarding` | Idun | Your first session: who you are, the Heim's name, then over to Saga |
| `manage-capabilities` | Idun | Builds a new agent in eight layers: who it is, what it does, how, what good work looks like, apps, automations, what it needs installed, and its rules with tests |
| `brief` | Saga | Writes the brief: why it exists, for whom, and what success is |
| `impact-map` | Saga | Builds the impact map: the goals, the people they depend on, and what drives those people |
| `project-setup` | Saga | Creates a project folder for the work, with its card and intake |
| `handover` | Both | Starts each session where the last one stopped, and ends it with a handover, `/wrap` or `/handoff` |
| `soul-files` | Both | How the agents get to know you and remember what you prefer |

As soon as a product starts to take shape, the agent makes a thread for it: a process file in `.heimai/tasks/<field>/`, with the plan as its points. It keeps the thread up to date as the work goes on. See [Process files](../reference/process-files.md).

## Where they live

Everything comes from HeimAI's `agents/heim/` folder. A Heim holds only the agents it has woken and what they use.

| In the Heim | What it is |
|---|---|
| `.heimai/agents/heim/` | The copy of the agents and their layers: `agents/`, `skills/`, `tools/`, `templates/`, `guardrails/`, `dependencies/` |
| `.heimai/agents/heim/.source` | Where the copy came from: the repo, the commit, the version and a fingerprint of every file |
| `.claude/`, `.agents/`, `.github/agents/`, `.github/prompts/` | Short pointers that let Claude Code, Codex and Copilot find each agent and skill |
| The session lines in `AGENTS.md` | What every agent does at the start, during and at the end of a session |

The floor plan says which agents are woken:

```yaml
agents_woken: [idun, saga]   # the agents in this Heim
capabilities: []             # skills woken without an agent, by name
```

:::caution[Never edit the copy]
The next update replaces `.heimai/agents/heim/` and stops if a file in it was changed. To change how an agent works in your Heim, see [Change an agent for your Heim only](#change-an-agent-for-your-heim-only).
:::

## Update your agents

The update is done by heim-sync, a script in `agents/heim/tools/heim-sync/`. It copies what the Heim has woken and writes the pointers. It needs Python 3.10 or later with PyYAML (`python -m pip install pyyaml`), and git.

1. Get the newest HeimAI. The first time, clone it next to your Heim:

   ```bash
   git clone https://github.com/whiteport-collective/HeimAI.git
   ```

   Later, run `git pull` in that folder.
2. From your Heim's folder, see what would change. Nothing is written:

   ```bash
   python ../HeimAI/agents/heim/tools/heim-sync/sync.py --from ../HeimAI/agents
   ```

3. Read the plan. It lists what is added, replaced and removed, and anything that would stop the run.
4. Run it:

   ```bash
   python ../HeimAI/agents/heim/tools/heim-sync/sync.py run --yes --from ../HeimAI/agents
   ```

5. Commit the changes in your Heim. New agents and skills show up in the next session.

Or ask Idun: "update the agents". She shows you the plan first and runs it only after your yes.

To wake another agent or skill when one is released, add its name to `agents_woken:` or `capabilities:` in the floor plan, then update.

:::note[Coming later]
A GitHub Action that runs the update in your Heim's repo and opens a pull request, so you only approve it. Until then the update is run by hand as above.
:::

## Change an agent for your Heim only

Put the change in `.heimai/agents/heim/customizations/`, at the same path as the file it changes. The update never touches this folder.

| You want to | Write |
|---|---|
| Add to how an agent or skill works | `customizations/agents/saga/additions.md` or `customizations/skills/brief/additions.md`. It is read right after the original and wins where they differ |
| Replace a template | `customizations/templates/<name>.md` |
| Add a rule | `customizations/guardrails/<name>.md`. A rule can only be added to, never replaced |

An agent or skill only your Heim has goes in `.heimai/agents/local/`, with the same layers. Idun builds it with you (`manage-capabilities`). A change that would help every Heim belongs in HeimAI: suggest it in an [issue](https://github.com/whiteport-collective/HeimAI/issues).

## What a run checks

| heim-sync stops when | What to do |
|---|---|
| A file in the copy was changed | Move the change into `customizations/`, or pass `--discard-edits` to drop it |
| Something an agent names is missing from HeimAI | Check that HeimAI is up to date. `--allow-missing` copies the rest |
| The HeimAI clone is neither on its default branch nor on a release tag, or has changes not committed | Switch to `main` and pull, or check out a release (`git checkout agents-v0.4.0`). `--allow-unreleased` is for trying a branch on a scratch Heim |
| A file in `customizations/` matches nothing in HeimAI | Fix the path, or move it to `agents/local/` |

The full reference, with every option, is the tool's own page, `agents/heim/tools/heim-sync/tool.md`.
