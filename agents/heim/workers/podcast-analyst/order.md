---
lang: en
worker: podcast-analyst
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  version:
    what: "One generated version of the podcast, as the path of its audio file on this computer"
    required: true
  words:
    what: "The version's word times, when it is already transcribed, as the path of its .words.json; empty, and the worker transcribes it"
    required: false
    format: [json]
    source: "transcribe tool.md, Output: --words writes <stem>.words.json, [{start, end, word}] in seconds"
    date: 2026-12-12
  language:
    what: "The language the version is spoken in, for the transcription; empty is auto"
    required: false
    one_of: [sv, en, auto]
    source: "transcribe tool.md, the --lang option"
    date: 2026-12-12
  brief:
    what: "The podcast's brief, as the path of its file: why it exists, what it should lead to, its tone and its form"
    required: true
    format: [md]
    source: "the brief templates, templates/brief/01-brief.md and templates/media-brief.md: a brief is a Markdown file"
    date: 2026-12-12
  script:
    what: "The script NotebookLM was given, as the path of its file, its sections under headings"
    required: true
  steering:
    what: "The steering text given in NotebookLM's customisation with the script, as it was written; empty when none was given"
    required: false
  out:
    what: "The analysis to write, as its path in the delivery folder beside the versions file; a file that does not exist yet"
    required: true
    format: [md]
    source: "notebooklm-podcast SKILL.md, Versions, analysis and merging: the analysis is kept beside the versions in the delivery folder, which are Markdown"
    date: 2026-12-12
---
# Podcast Analyst: the order form

The fields [Podcast Analyst](worker.md) can handle, and nothing else. An agent that orders work from it reads this form and fills it as well as it can: each field's `what` says what goes there, and its limits say what fits. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  version: projects/garden/delivery/podcast/compost-02.m4a
  words: projects/garden/delivery/podcast/compost-02.words.json
  language: en
  brief: projects/garden/delivery/podcast/brief.md
  script: projects/garden/delivery/podcast/script.md
  steering: "Include all four sections. End with the three questions and do not answer them."
  out: projects/garden/delivery/podcast/compost-02-analysis.md
```

Before the worker starts, `worker.py check podcast-analyst <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One version per order.** Several versions are several orders; comparing them and choosing the frame is the skill's, after the analyses are back.
- **The brief must say why** the podcast exists and what it should lead to. A brief with only topics is stopped on: the analysis is against the brief, not against taste (the skill's *The brief comes first*).
- **What comes back:** `out`, with each script section mapped with times, what was added and whether it is in the script, the cut candidates and the passages worth borrowing with exact times and their first and last words, ready for a podcast-merge plan. The ordering agent chooses, merges and logs the person's feedback.
