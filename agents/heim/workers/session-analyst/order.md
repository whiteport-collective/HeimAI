---
lang: en
worker: session-analyst
fields:
  # The shape: tools/worker-scaffold/tool.md, "The order form". Each limit has its source and date.
  recording:
    what: "The session's recording folder in the airlock on this computer, as its path: it holds steps.jsonl, the transcript and frames/"
    required: true
  transcript:
    what: "The transcript, as the path of its file in that folder: final.jsonl after a deep analysis, transcript.jsonl when only the live one exists"
    required: true
    format: [jsonl, txt]
    source: "meeting-live tool.md (transcript.jsonl live, final.jsonl thorough) and record-anything, From a file, step 2 (transcript.txt)"
    date: 2026-12-12
  user:
    what: "The participant as the report names them, `User <n>`, never their name: the key from name to User n stays in the airlock"
    required: true
  pronoun:
    what: The pronoun the participant chose for the report
    required: true
    one_of: [he, she, they, han, hon, hen]
    source: "usertest-anything, Each session, step 1: he, she, they; in Swedish han, hon, hen"
    date: 2026-12-12
  plan:
    what: "The test plan, as the path of its file: the research questions and the tasks as the participant heard them, each with its expected path"
    required: true
  guide:
    what: "The guide for the task, when there is one, as the path of its file: its steps are the expected path; empty when there is none"
    required: false
    format: [md]
    source: "usertest-anything: a guide for the task is the expected path; the guide template, templates/guide.md, is Markdown"
    date: 2026-12-12
---
# Session Analyst: the order form

The fields [Session Analyst](worker.md) can handle, and nothing else. The agent that runs the user test fills them once per recorded session, after the person said yes to a deep analysis. It adds no field of its own.

A filled order is the `order:` map in the front matter of the handover to the worker, one key per field:

```yaml
order:
  recording: ~/Videos/Heim Recordings/2026-12-08_13-00-plantlog-user-2
  transcript: ~/Videos/Heim Recordings/2026-12-08_13-00-plantlog-user-2/final.jsonl
  user: User 2
  pronoun: they
  plan: projects/plantlog/research/usertest-plan.md
  guide: projects/plantlog/guides/first-plant.md
```

Before the worker starts, `worker.py check session-analyst <the filled order>` refuses an order that has a field not in this form, lacks a required field, or has a value beyond a limit.

- **One session per order.** The report across sessions, its synthesis, business impact, priority and recommendations are the ordering agent's, with the person who ran the test.
- **Never the name.** `user` is `User <n>`; the worker stops on anything else, and the transcript's own mentions of the name are replaced by it.
- **Run the tools first.** When `screen-steps struggles` is built, run it before the order, so `struggles.json` lies in the folder; the worker reads it, but runs nothing.
- **What comes back:** `findings.md` in the recording's folder, still inside the airlock. The ordering agent has the person confirm each severity (one rater alone is not reliable), cuts the clips, redacts the frames, and adds the session to the report.
