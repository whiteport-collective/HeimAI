"""Claude Code hook: tells the agent when the context passes 50%, 60%, 70% ... so it recommends a wrap.

Runs on UserPromptSubmit and PostToolUse. The percentage comes from the status line (statusline.py
saves it per session) when there is one. Where there is no status line, as in the VS Code extension,
it is worked out from the session transcript: the last answer's input, cache-read and cache-creation
tokens, against the window (CONTEXT_GUARD_WINDOW, default 1 000 000 tokens).
The first time each 10% step from 50% is passed, it returns additionalContext to the agent.
Auto-compaction is off (autoCompactEnabled: false), so the wrap is what saves the session.
"""
import json, sys, os, pathlib

STATE = pathlib.Path(os.path.expanduser("~")) / ".claude" / "context-guard"
WARN_AT = 50
WINDOW = int(os.environ.get("CONTEXT_GUARD_WINDOW") or 1_000_000)

def from_transcript(path):
    """Context size of the last assistant turn, read from the end of the transcript."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - 400_000))
            tail = fh.read().decode("utf-8", "ignore").splitlines()
    except Exception:
        return None
    for line in reversed(tail):
        if '"usage"' not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        u = (o.get("message") or {}).get("usage") if o.get("type") == "assistant" else None
        if u:
            tokens = (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
            return 100.0 * tokens / WINDOW
    return None

def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
    except Exception:
        return
    sid = data.get("session_id") or "unknown"
    event = data.get("hook_event_name") or "UserPromptSubmit"
    STATE.mkdir(parents=True, exist_ok=True)
    f = STATE / f"{sid}.json"
    try:
        state = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        state = {}
    pct = state.get("pct") if state.get("source") == "statusline" else None
    if pct is None and data.get("transcript_path"):
        pct = from_transcript(data["transcript_path"])
        if pct is not None:
            state["pct"], state["source"] = pct, "transcript"
    if pct is None:
        return
    pct = float(pct)
    if pct >= WARN_AT:
        step = int(pct // 10 * 10)
        if step > int(state.get("warned") or 0):
            state["warned"] = step
            msg = (f"Context guard: this session has used about {pct:.0f}% of its context window. "
                   "Auto-compaction is off by the user's choice, because a compaction loses the nuance a wrap saves. "
                   "Tell the user in one short line how full the context is and recommend running the wrap now "
                   "(the wrap in agents/heim/skills/handover/SKILL.md), then continue with what they asked.")
            sys.stdout.reconfigure(encoding="utf-8")
            print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": msg}}))
    f.write_text(json.dumps(state), encoding="utf-8")

main()
