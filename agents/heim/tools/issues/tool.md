---
tool: issues
used_by: [idun, mimir, saga, freya, viska]
skills: []
tools: [thread]
needs: Python 3.10+, the GitHub CLI (gh) signed in with the repo and project scopes
version: 0.1.1
lang: en
---

# issues

The development plan as GitHub issues ([decision 66](../../../../../../../00-decisions.md)): a piece of work is an issue short enough to read on a phone, a larger whole a parent issue (type `Feature`) with its pieces as sub-issues, the product a label, and every issue on the project board **Heim development** (whiteport-collective, [project 4](https://github.com/orgs/whiteport-collective/projects/4)). It replaces BMad's stories and epics.

```bash
python agents/heim/tools/issues/issues.py board [--owner whiteport-collective] [--title "Heim development"]
python agents/heim/tools/issues/issues.py new --repo <owner/repo> --title "…" --why "…" --done "…" [--done "…"] \
  [--type Task|Bug|Feature] [--label <product>] [--parent <n>] [--link <url>] [--thread <file> --point "<words>"] [--dry-run]
```

In HeimAI-Dev, until the release, the path is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/issues/issues.py`.

- **The agent writes the words, the script makes the issue.** The title is the outcome in plain words (under 90 characters); `--why` is the person's words with their date; each `--done` one short line of a checklist; `--link` what it rests on. Nothing else goes in the issue.
- **`--parent`** puts it under a parent as a sub-issue; **`--type`** sets the issue type; **`--label`** is made when missing.
- **`--thread` and `--point`**: the thread's point becomes this issue; its status cell is set to `issue #<n>` with the link, and the thread gets a dated history row.
- **`board`** prints the board's address, and makes it when it is missing. Every `new` adds the issue to it.
- A pull request says `Closes #<n>`. The board's Status is GitHub's own: Todo, In Progress, Done.

On Git Bash, an argument starting with `/` (a slash command in a title) is turned into a Windows path: run with `MSYS_NO_PATHCONV=1`. An issue the board already holds is not an error.

## Checked

2026-12-20, the first parent: [#10 The social media flow runs for Coastwind](https://github.com/whiteport-collective/HeimAI-Dev/issues/10), with seven sub-issues (#11 to #17), each typed, labelled and on the board.
