# HeimAI

**Where AI feels like home.**

HeimAI is a home for your agents. People and agents work together in git repos shaped around the organization: a private Heim for one person, a Heim for a team or a business, and Heims that inherit parts from each other. The agents hide git; the person sees the Open Glass, a page that shows what is going on, what is coming and what needs them.

HeimAI builds on the BMad principles for agentic development and extends them from design and code to every kind of work. It continues from Whiteport Design Studio (WDS).

> [!NOTE]
> HeimAI is early. This repo holds only what is released; what is released is listed in the [changelog](CHANGELOG.md). Follow along at [heimai.org](https://heimai.org).

## What is in this repo

This repo is the source a Heim inherits from, and its documentation. You do not need to clone it to have a Heim: a Heim is a repo of its own and fetches the parts it uses from here.

| Folder | What it holds |
|---|---|
| `watchdog/` | The Watchdog: the runner and the GitHub Action that keep a Heim running twice a day |
| `docs/` | How to set up and use a Heim |

More parts arrive as they are released: the Open Glass, the agents and their skills, and the Warm Welcome that installs a Heim.

## How a Heim works

- **Fields and processes.** Life and work are divided into fields that never end (the car, the home, the accounts, each person you deal with). Processes grow on them: an inspection, an invoice, a job application.
- **Everything has one home.** A thing lives in the field it is most about, and shows on the other fields it matters to.
- **Git to search and show, cloud storage to archive.** The Heim keeps a summary of every mail, meeting and receipt in git. The original is archived in a cloud drive.
- **Two layers keep it running.** The Watchdog, a GitHub Action, runs every Heim twice a day. The Lighthouse, a computer where the agents live, does the rest. If the Lighthouse goes down, nothing is lost.

## License

[MIT](LICENSE), the same as BMad Method.
