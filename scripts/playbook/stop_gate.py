"""Stop hook for unattended runs: don't let Claude stop while checks fail.

Does nothing unless PLAYBOOK_UNATTENDED=1 (set by scripts/overnight), so
interactive sessions are never blocked. Blocks at most MAX_BLOCKS times per
session, then lets Claude stop and says so, so a stuck run can't loop
forever.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

from .common import project_root

MAX_BLOCKS = 3


def counter_file(root, session_id: str):
    folder = root / ".claude" / "state"
    folder.mkdir(parents=True, exist_ok=True)
    safe = "".join(c for c in session_id if c.isalnum() or c in "-_") or "unknown"
    return folder / f"stop-gate-{safe}.count"


def main() -> int:
    if os.environ.get("PLAYBOOK_UNATTENDED") != "1":
        return 0
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    root = project_root()
    path = counter_file(root, str(event.get("session_id", "unknown")))
    count = int(path.read_text() or 0) if path.exists() else 0

    proc = subprocess.run(
        [sys.executable, "-m", "playbook.check", "--quiet"],
        cwd=root, capture_output=True, text=True,
        env={**os.environ, "PYTHONPATH": str(root / "scripts")},
    )
    if proc.returncode == 0:
        path.unlink(missing_ok=True)
        return 0
    if count >= MAX_BLOCKS:
        path.unlink(missing_ok=True)
        print(f"stop-gate: checks still failing after {MAX_BLOCKS} retries; allowing stop", file=sys.stderr)
        return 0
    path.write_text(str(count + 1))
    tail = "\n".join(proc.stdout.strip().splitlines()[-25:])
    reason = (
        f"scripts/check is failing (retry {count + 1} of {MAX_BLOCKS}). Fix the failures below, "
        "or if you are truly blocked, write what blocks you in your progress file and STATE.md, "
        "commit, and stop.\n\n" + tail
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
