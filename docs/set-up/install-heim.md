---
title: Install Heim on a computer
description: Set up Heim on a new computer with Idun, one step at a time, or with one command
---

This page shows how to get Heim onto a computer: the programs, your GitHub account, your own Heim, and the agents. You need an AI tool that can run commands, such as the Claude app or Claude Code, and about half an hour.

## With Idun, step by step

1. Open [firstrun.heimai.org](https://firstrun.heimai.org) and copy the text in the box.
2. Paste it into a new chat in your AI tool.

The text makes the agent Idun, from this repo at a fixed release, so what it reads cannot change afterwards. Idun asks what to call you and which language to speak, then takes the foundation one step at a time. Before each step she says what it gives you, which commands it runs and why, and waits for your yes:

| Step | What you get |
|---|---|
| The programs | git, the GitHub CLI, Python and Node, through Homebrew on a Mac or winget on Windows |
| GitHub | You sign in yourself in the browser |
| Your Heim | A private repo on your own account, found after the sign-in or made from [heimai-template](https://github.com/whiteport-collective/heimai-template) |
| HeimAI, fixed | This repo cloned at the release, so every script that runs is the release |
| Who you are | `~/.heimai/me.md`, so every agent knows who sits at the computer |
| Bitwarden and the cloud drive | If you want them: passwords outside every file, large files outside git |
| The glass | If you want it: [heim.heimai.org](https://heim.heimai.org), through the GitHub App HeimAI Glass on the repos you choose |
| The agents | Last: `/idun` answers in every chat |

You type the computer's password yourself whenever it is asked for. No password, token or key passes through the agent, and no rule is written into your AI tool's settings that lets it act without asking.

The installation ends with Idun's first handover in your Heim. Open a new chat and write `/idun`: she presents what Heim can do (projects from idea to built, film and social media, recording instead of writing, and more), with what each installs, and you choose.

The steps in full are Idun's own instructions: [first-install](../../agents/heim/skills/onboarding/references/first-install.md).

## With one command

If you trust Whiteport and want it done in one go, install [Node](https://nodejs.org/en/download), then say to your AI tool:

```text
Run npx heimai
```

It sets up the same Heim from the same template.
