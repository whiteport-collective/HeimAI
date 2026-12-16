# BMad, the development workflow Mimir builds with

Mimir builds with BMad's development workflow instead of a method of Heim's own (Mårten, 2026-11-10: "BMad can be dropped straight in"). In the earlier method, BMad's development agents never knew that method's documents and kept getting them wrong; adapted on the way in, they work from what Heim produces: the platform requirements in the brief, the specs and prototypes in 07-design/ and the development process in tasks/. BMad's codebase analysis replaces the old method's tech audit.

- **Source:** https://github.com/bmad-code-org/BMAD-METHOD at `c748f0f6cc4d9c501ef80a07cb663d80d8ebdcc1` (2026-11-19)
- **Licence:** MIT (BMad Code, LLC); LICENSE is kept beside each workflow
- **Used by:** mimir
- **Recipe:** [import.yaml](import.yaml) · **Last run:** [import-report.md](import-report.md)

## Update

```bash
python agents/heim/tools/source-import/source_import.py run agents/bmad/import.yaml --update
```

Read the report: every correction whose anchor is gone, and every question, is the person's to answer before the update is committed.
