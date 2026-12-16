"""Claude Code status line: shows how full the context is, and saves the number for guard.py.

Claude Code pipes a JSON object to this script on stdin and shows the first line it prints.
The field used is context_window.used_percentage (input tokens against the full window).
"""
import json, sys, os, pathlib

STATE = pathlib.Path(os.path.expanduser("~")) / ".claude" / "context-guard"
WARN_AT = 50

def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
    except Exception:
        print("context ?")
        return
    cw = data.get("context_window") or {}
    pct = cw.get("used_percentage")
    pct = float(pct) if isinstance(pct, (int, float)) else 0.0
    sid = data.get("session_id") or "unknown"
    try:
        STATE.mkdir(parents=True, exist_ok=True)
        f = STATE / f"{sid}.json"
        old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        old["pct"], old["source"] = pct, "statusline"
        f.write_text(json.dumps(old), encoding="utf-8")
    except Exception:
        pass
    model = (data.get("model") or {}).get("display_name") or ""
    folder = os.path.basename((data.get("workspace") or {}).get("current_dir") or data.get("cwd") or "")
    flag = "  WRAP" if pct >= WARN_AT else ""
    parts = [p for p in (model, folder, f"context {pct:.0f}%{flag}") if p]
    sys.stdout.reconfigure(encoding="utf-8")
    print(" · ".join(parts))

main()
