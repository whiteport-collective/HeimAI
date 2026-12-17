# BMad, the development workflow Mimir builds with

Mimir builds with BMad's development workflow instead of a method of Heim's own (Mårten, 2026-11-10: "BMad can be dropped straight in"). Taken in through the nine layers (story 5.24, the analysis in analysis.md): BMad's build, code review and end-to-end tests, rendered with Heim's values, and its project context for the agent instructions of a product repo. Its personas stay out, because Heim's agents already hold each of their roles.

- **Source:** https://github.com/bmad-code-org/BMAD-METHOD at `5b9138e610fb5f9d16e302b4be3f5f031f440864` (2026-12-17)
- **Licence:** MIT (BMad Code, LLC); LICENSE is kept beside each skill. "BMad" is a trademark the licence does not cover
- **Used by:** mimir
- **Recipe:** [import.yaml](import.yaml) · **Last run:** [import-report.md](import-report.md)

## Update

```bash
python agents/heim/tools/source-import/source_import.py run agents/bmad/import.yaml --update
```

Read the report: every correction whose anchor is gone, and every question, is the person's to answer before the update is committed.
