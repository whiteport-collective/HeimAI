---
app: issues
name: issues
api: 1
entry: index.html
takeover: true       # a full-screen app under the Heim's Apps, run in the glass's frame; it runs no folder
used_by: [idun, mimir, open-glass]
version: 0.1.1
---

# Issues (`issues`)

The Heim repo's open GitHub issues in the glass, where the person works (issue [#113](https://github.com/whiteport-collective/HeimAI-Dev/issues/113); Mårten, 2026-12-20, translated: "Can the issues also be synced, tied to the right repo and presented in the glass?"). [Decision 66](../../../../../../../00-decisions.md) made the issues the development plan; this is where they are seen.

**The page:** the heading with the repo and how many issues are open; a row of chips, one per label (All first), that narrows the list to one product; then the parents (type `Feature`, or any issue with sub-issues) newest first, each with its sub-issues indented under it in GitHub's order, and last the issues with no parent under *Not under a feature*. Each row has the issue's number and title, its labels, a badge with its type (Task, Bug, Feature) and one with its state. A click opens the issue on GitHub in a new tab. While the glass reads, it says so; with no open issue, it says so; when GitHub refuses the glass the repo's issues, it says: *The glass may not read this repo's issues yet: the owner adds Issues to the HeimAI Glass app on GitHub.*

**How:** it asks the glass `issues` (`heim.issues("open")`, the message interface's version 1, open-glass `shared/app-protocol.ts`); the glass reads the repo's issues with the person's own token in one GraphQL query a hundred at a time (`shared/github/issues.ts`): number, title, state, type, labels, address, parent and sub-issues, never a pull request. Read only: nothing is written, and an issue is changed on GitHub or with the [issues tool](../../tools/issues/tool.md).

**Where it shows:** `takeover: true` with `entry:` makes it a full-screen app: the glass lists it under the Heim's Apps and runs it at `#/<heim>/app/issues` in the same sandboxed frame as an app that runs a folder. A Heim has it once its agents folder holds a copy (`agents/heim/apps/issues/` with `_runtime/` beside it); HeimAI-Dev, which holds Heim's source, runs it from the source. A branch is checked before it is merged by choosing it under Branch in the Heim menu: the glass finds the app at the commit it draws.

On the apps' runtime and the kit, no build step: `index.html`, `issues.js` (the grouping, `grouped`, and the page, `IssuesPage`, drawn with the kit's Tabs, List and Card), `lang.js` (Swedish and English). The kit's List gained `badges` and `sub` for it. Tested in open-glass's `test/issues-app.test.ts`.

**Not yet:** closed issues (the message takes `state: "all"`; the app asks for the open ones only), the project board's order and status (Todo, In Progress, Done), and the glass's GitHub App's Issues permission, which the owner adds.
