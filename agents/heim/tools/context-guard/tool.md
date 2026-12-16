---
tool: context-guard
used_by: [all]
skills: [wrap]
needs: Python 3 (standard library only), Claude Code
version: 0.1.0
copied_from: "whiteport-agent-space, tools/dev/context-guard/ (tool.md, statusline.py and guard.py), 2026-11-20, when that repo was archived"
---

# context-guard

Auto-compaction is off in Claude Code. A compaction throws away the nuance a wrap would have saved to the soul files and the handover (Mårten, 2026-11-10). Instead the person sees how full the context is at all times, and at 50% the agent warns and recommends a wrap.

In HeimAI-Dev, until the release, the folder is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/context-guard/`. Claude Code's settings need a full path; on a computer it is that path under the Heim's checkout (`heim_dev:` in `~/.heimai/me.md`), written `<guard>` below.

## Parts

| File | What it does |
|---|---|
| `statusline.py` | Claude Code's status line. Shows model, folder and `context NN%` (with `WRAP` from 50%), and saves the number per session in `~/.claude/context-guard/<session_id>.json`. |
| `guard.py` | A hook on `UserPromptSubmit` and `PostToolUse`. The first time the context passes 50%, 60%, 70% … it gives the agent a note to warn the person and recommend a wrap. |

The agent is not told its own context use by Claude Code, and no hook receives it. The status line does (`context_window.used_percentage`), so it writes the number to a file and the hook reads it. **Where there is no status line**, as in the VS Code extension, the hook works the number out from the session transcript (`transcript_path` in the hook input): the last answer's input, cache-read and cache-creation tokens against the window, `CONTEXT_GUARD_WINDOW` (default 1 000 000). It reads only the end of the file, about 0.2 s a call. The percentage counts input tokens against the full window, so on a 1M model, 50% is 500K.

Verified 2026-11-10 against a real 4.6 MB transcript: 39% at 393K tokens, silent; with a 600K window it warned once at 66% and was silent on the next call.

## Settings

In `~/.claude/settings.json` (keep its source in the person's own cabinet, so a new computer gets it from the setup script):

```json
"autoCompactEnabled": false,
"statusLine": { "type": "command", "command": "python <guard>/statusline.py" },
"hooks": {
  "UserPromptSubmit": [ { "hooks": [ { "type": "command", "command": "python <guard>/guard.py", "timeout": 5 } ] } ],
  "PostToolUse":      [ { "hooks": [ { "type": "command", "command": "python <guard>/guard.py", "timeout": 5 } ] } ]
}
```

`autoCompactEnabled: false` also turns off idle compaction. `/compact` still works by hand.

## Test

```bash
echo '{"session_id":"t1","model":{"display_name":"Opus"},"workspace":{"current_dir":"C:/dev/x"},"context_window":{"used_percentage":55}}' | python statusline.py
echo '{"session_id":"t1","hook_event_name":"UserPromptSubmit"}' | python guard.py
```

The first prints `Opus · x · context 55%  WRAP`; the second prints the note once, and nothing the second time.

## Sources

- https://code.claude.com/docs/en/statusline.md (the JSON fields)
- https://code.claude.com/docs/en/hooks.md (additionalContext)
- https://code.claude.com/docs/en/settings-reference.md (autoCompactEnabled)
