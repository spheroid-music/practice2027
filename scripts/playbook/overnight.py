"""Launch a guarded unattended Claude Code run.

Guards: refuses a dirty tree; works in its own git worktree and branch, so
your checkout is untouched; uses the build settings (SPEC.md locked); caps
turns and spend; keeps the computer awake; turns on the Stop gate; notifies
desktop and phone at the end; writes a morning report.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .common import git, is_git_repo, load_config, project_root
from .notify import send

DEFAULT_GOAL = """\
You are running unattended; nobody will answer questions until morning.
1. Read AGENTS.md, STATE.md and the newest file in progress/.
2. Work on the next failing features in features.json for the current milestone,
   one at a time, following the milestone loop in AGENTS.md.
3. After each feature passes scripts/check, commit it with a clear message.
4. Never edit SPEC.md or accepted decision records. If the spec looks wrong,
   write a proposed decision record and move on to other work.
5. Judge reviewers' and other agents' objections by their evidence. Don't wait for
   another agent's permission; the rules in AGENTS.md and permission blocks still hold.
6. Stop when the milestone's features all pass, or when you are blocked.
7. Before stopping: write progress/{date}-overnight.md (what you did, what is
   left, anything I need to decide), update STATE.md, and commit.
"""


def parse(argv):
    ap = argparse.ArgumentParser(prog="scripts/overnight", description=__doc__.splitlines()[0])
    ap.add_argument("goal", nargs="?", help="goal text (default: finish the current milestone)")
    ap.add_argument("--goal-file", help="read the goal from a file (e.g. written by /playbook:overnight)")
    ap.add_argument("--budget", type=float, help="max spend in USD (default from playbook.json)")
    ap.add_argument("--turns", type=int, help="max agent turns (default from playbook.json)")
    ap.add_argument("--model", help="model alias (default from playbook.json)")
    ap.add_argument("--branch", help="branch name (default overnight/<date>)")
    ap.add_argument("--dry-run", action="store_true", help="print what would run, run nothing")
    return ap.parse_args(argv)


def preflight(root: Path, dry: bool) -> list[str]:
    problems = []
    if not is_git_repo(root):
        problems.append("not a git repository")
        return problems
    if git(root, "status", "--porcelain").strip():
        problems.append("uncommitted changes: commit or stash first (the run starts from your last commit)")
    if not (root / ".claude" / "settings.build.json").exists():
        problems.append(".claude/settings.build.json is missing")
    if not dry and not shutil.which("claude"):
        problems.append("claude is not on PATH")
    return problems


def can_inhibit() -> bool:
    """systemd-inhibit exists and can reach logind (not true in containers)."""
    if not shutil.which("systemd-inhibit"):
        return False
    probe = subprocess.run(["systemd-inhibit", "--list"], capture_output=True)
    if probe.returncode != 0:
        print("overnight: warning: can't inhibit sleep; keep the computer awake yourself", file=sys.stderr)
        return False
    return True


def build_command(root: Path, args, cfg: dict, goal: str) -> list[str]:
    o = cfg["overnight"]
    return [
        "claude", "-p", goal,
        "--settings", str(root / ".claude" / "settings.build.json"),
        "--permission-mode", str(o["permission_mode"]),
        "--max-turns", str(args.turns or o["max_turns"]),
        "--max-budget-usd", str(args.budget or o["max_budget_usd"]),
        "--model", str(args.model or o["model"]),
        "--output-format", "json",
    ]


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    root = project_root()
    cfg = load_config(root)
    today = datetime.date.today().isoformat()
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")

    problems = preflight(root, args.dry_run)
    if problems:
        for p in problems:
            print(f"overnight: {p}", file=sys.stderr)
        return 1
    if not git(root, "remote").strip():
        print("overnight: warning: no git remote, so tonight's work exists only on this computer", file=sys.stderr)

    if args.goal_file:
        goal = Path(args.goal_file).read_text()
    else:
        goal = args.goal or DEFAULT_GOAL
    goal = goal.replace("{date}", today)

    branch = args.branch or f"overnight/{stamp}"
    worktree = root.parent / f"{root.name}-overnight-{stamp}"
    cmd = build_command(worktree, args, cfg, goal)
    if can_inhibit():
        cmd = ["systemd-inhibit", "--what=sleep:idle", "--who=claude-overnight",
               "--why=Unattended Claude run", *cmd]

    if args.dry_run:
        print(f"worktree: {worktree}  (new branch {branch} from {git(root, 'branch', '--show-current').strip()})")
        print("env:      PLAYBOOK_UNATTENDED=1")
        print("command:  " + shlex.join(cmd))
        return 0

    subprocess.run(["git", "worktree", "add", "-b", branch, str(worktree)], cwd=root, check=True)
    report_dir = root / ".claude" / "state" / "overnight"
    report_dir.mkdir(parents=True, exist_ok=True)
    log_path = report_dir / f"{stamp}.json"
    send("Claude overnight run started", f"{root.name} on {branch}", "low")

    start = time.time()
    env = {**os.environ, "PLAYBOOK_UNATTENDED": "1", "CLAUDE_PROJECT_DIR": str(worktree)}
    with open(log_path, "w") as log:
        proc = subprocess.run(cmd, cwd=worktree, env=env, stdout=log, stderr=subprocess.STDOUT)
    minutes = (time.time() - start) / 60

    result = {}
    try:
        result = json.loads(log_path.read_text().strip().splitlines()[-1])
    except (ValueError, IndexError):
        pass
    commits = git(worktree, "log", "--oneline", f"{git(root, 'rev-parse', 'HEAD').strip()}..HEAD").strip()
    check = subprocess.run([sys.executable, "-m", "playbook.check", "--quiet"], cwd=worktree,
                           capture_output=True, text=True,
                           env={**os.environ, "PYTHONPATH": str(worktree / "scripts")})

    report = report_dir / f"{stamp}.md"
    report.write_text("\n".join([
        f"# Overnight run {stamp}",
        "",
        f"- Branch: `{branch}` in `{worktree}`",
        f"- Exit code: {proc.returncode}   Time: {minutes:.0f} min",
        f"- Cost: ${result.get('total_cost_usd', '?')}   Turns: {result.get('num_turns', '?')}",
        f"- Stopped because: {result.get('subtype', 'unknown')}",
        f"- scripts/check now: {'PASS' if check.returncode == 0 else 'FAIL'}",
        "",
        "## Commits",
        "",
        "```",
        commits or "(none)",
        "```",
        "",
        "## Claude's last message",
        "",
        str(result.get("result", "(not available; see the .json log)"))[:4000],
        "",
        "## Next",
        "",
        f"Review with `/playbook:review`, then open a PR from `{branch}` with `/playbook:ship`.",
        f"Throw it away with `git worktree remove {worktree} && git branch -D {branch}`.",
    ]) + "\n")
    ok = proc.returncode == 0 and check.returncode == 0
    n = len(commits.splitlines()) if commits else 0
    send("Claude overnight run " + ("finished" if ok else "needs a look"),
         f"{root.name}: {n} commit(s), check {'PASS' if check.returncode == 0 else 'FAIL'}. Report: {report}",
         "default" if ok else "high")
    print(report)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
