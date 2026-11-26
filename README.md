# HeimAI

**Give your AI a home.**

HeimAI gives your AI agents a home. Each Heim is a git repo where you and your agents work together. It can belong to one person, a team or a whole business. The agents take care of git for you. You see the Open Glass, a web page that shows what is going on, what is coming and what needs you.

HeimAI is free and open source. It builds on the BMad principles for working with AI agents and uses them for every kind of work, not only design and code. It grew out of Whiteport Design Studio (WDS).

> [!NOTE]
> HeimAI is an alpha. It works, and we use it every day in our own projects, but it is not yet a finished product. For now we share it in person, one person at a time, and build it further from what they show us. This repo holds only the parts that are released, and the [changelog](CHANGELOG.md) lists them. What is not built yet is in the [roadmap](ROADMAP.md).

## Start your Heim

You need a GitHub account. It takes five steps:

1. **Start a Heim.** Sign in at [app.heimai.org](https://app.heimai.org) and choose **Add a Heim**. You get a repo of your own, made from the public template [heimai-template](https://github.com/whiteport-collective/heimai-template). It comes with Saga and Idun, the first agents a new Heim needs. Open the new repo in [Claude Code](https://claude.com/claude-code), on your computer or at claude.ai/code.
2. **Say what you want to build.** You talk to the agents in Claude Code, opened on your Heim's repo. Other AI assistants that read `AGENTS.md` work too. Saga asks what you want to build, then writes a brief, which says what you are making and why, and an impact map, which says who it is for and what it must change for them.
3. **Create the production folders.** These are the folders where the work itself lives, one for each project.
4. **Create a new agent in eight steps.** Idun helps you build it one layer at a time: who the agent is, what it does, how it does it, what good work looks like, the apps you run yourself, what runs on its own, what must be installed, and what it may and must not do.
5. **See it all in the glass.** The brief, the impact map, the projects and the agents show in the Open Glass at app.heimai.org. The glass cannot talk with the agents yet. For now it shows what they have made; talking with them from the glass is on the [roadmap](ROADMAP.md).

Want to look around first? The [example Heim](https://app.heimai.org/example) shows what a Heim looks like in the glass, with made-up content.

## What is in this repo

This repo holds the parts every Heim gets, and their documentation. You do not need to clone it to have a Heim. Your Heim is a repo of its own and gets the parts it uses from here.

| Folder | What it holds |
|---|---|
| `watchdog/` | The Watchdog: a GitHub Action that keeps a Heim up to date twice a day, and the runner it starts |
| `agents/` | The agents a new Heim starts with (Idun and Saga), their skills, tools, templates and guardrails, and heim-sync, which copies them into a Heim |
| `docs/` | How to set up and use a Heim |

More parts are added as they are released. Next come the agents and their skills.

## How a Heim works

- **Fields and processes.** Life and work are divided into fields that never end, such as the car, the home, the accounts or a person you deal with. Processes happen inside a field and come to an end, such as an inspection, an invoice or a job application.
- **Everything has one home.** A thing is kept in the field it is mostly about. It also shows in the other fields it matters to.
- **Git to search and show, cloud storage to archive.** The Heim keeps a summary of every mail, meeting and receipt in git. The original is kept in a cloud drive.
- **Two layers keep it running.** The Watchdog runs every Heim twice a day on GitHub. The Lighthouse, a computer where the agents live, does the rest. If the Lighthouse goes down, nothing is lost.

## Take part

Report a problem or suggest a change as described in [CONTRIBUTING.md](CONTRIBUTING.md). Follow along at [heimai.org](https://heimai.org).

## License

[MIT](LICENSE), the same as BMad Method.
