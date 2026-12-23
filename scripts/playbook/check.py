"""The one gate: consistency checks plus the project's own commands.

Called by the git pre-commit hook (--fast), GitHub Actions CI, and the
unattended Stop hook.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time

from .common import load_config, project_root
from .consistency import run_all


def run_commands(root, commands: list[str], quiet: bool) -> list[str]:
    failed = []
    for cmd in commands:
        start = time.time()
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=quiet, text=True)
        took = time.time() - start
        mark = "ok  " if proc.returncode == 0 else "FAIL"
        print(f"  {mark} {cmd}  ({took:.1f}s)")
        if proc.returncode != 0:
            failed.append(cmd)
            if quiet:
                tail = (proc.stdout + proc.stderr).strip().splitlines()[-20:]
                for line in tail:
                    print(f"       {line}")
    return failed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="scripts/check", description="Run the project's checks.")
    ap.add_argument("--fast", action="store_true", help="consistency + the 'fast' commands only")
    ap.add_argument("--fix", action="store_true", help="regenerate generated files (decision index)")
    ap.add_argument("--quiet", action="store_true", help="only show output of failing commands")
    args = ap.parse_args(argv)

    root = project_root()
    cfg = load_config(root)

    print("Consistency")
    report = run_all(root, fix=args.fix)
    for w in report.warnings:
        print(f"  warn {w}")
    for e in report.errors:
        print(f"  FAIL {e}")
    if not report.errors and not report.warnings:
        print("  ok")

    key = "fast" if args.fast else "check"
    commands = cfg["commands"].get(key) or []
    failed: list[str] = []
    if commands:
        print(f"Project commands ({key})")
        failed = run_commands(root, commands, quiet=args.quiet)
    elif not args.fast:
        print("Project commands: none set yet (add them to playbook.json once the stack is chosen)")

    ok = not report.errors and not failed
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
