"""PostToolUse hook: ruff-check (and format-check) the edited .py file; exit 2 feeds errors back."""

import json
import subprocess
import sys

path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
if not path.endswith(".py"):
    sys.exit(0)
out = []
for cmd in (["check"], ["format", "--check", "--diff"]):
    r = subprocess.run(
        ["uv", "run", "ruff", *cmd, "--force-exclude", path], capture_output=True, text=True
    )
    if r.returncode:
        out.append(r.stdout + r.stderr)
if out:
    print("\n".join(out), file=sys.stderr)
    sys.exit(2)
