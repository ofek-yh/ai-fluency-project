"""Lock hook: blocks the agent from editing tests, the scorecard and its own settings.
Claude Code sends the planned edit as JSON on stdin; exit code 2 blocks it."""
import json
import sys

PROTECTED = ("/tests/", "/evals/score.py", "/.claude/settings.json", "/.claude/hooks/")

try:
    path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "").replace("\\", "/")
except Exception:
    print("Blocked: could not read the hook input", file=sys.stderr)
    sys.exit(2)

for p in PROTECTED:
    if p in path:
        print(f"Blocked: {path} is protected. Tests and the scorecard are written by Ofek.", file=sys.stderr)
        sys.exit(2)
sys.exit(0)