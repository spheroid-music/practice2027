"""A short project status for the start of every session (30 lines or fewer).

The SessionStart hook prints this, and Claude Code adds it to the context.
"""

from __future__ import annotations

import sys
from pathlib import Path

from .common import git, is_git_repo, load_features, project_root
from .consistency import decision_records

MAX_LINES = 30


def state_excerpt(root: Path, limit: int = 12) -> list[str]:
    path = root / "STATE.md"
    if not path.exists():
        return ["(no STATE.md yet)"]
    lines = [l for l in path.read_text().splitlines() if l.strip() and not l.startswith("<!--")]
    return lines[:limit]


def build(root: Path) -> list[str]:
    out = [f"## Project status: {root.name}"]
    if is_git_repo(root):
        branch = git(root, "branch", "--show-current").strip() or "(detached)"
        dirty = len([l for l in git(root, "status", "--porcelain").splitlines() if l.strip()])
        ahead = git(root, "rev-list", "--count", "@{u}..HEAD").strip()
        bits = [f"branch {branch}"]
        if dirty:
            bits.append(f"{dirty} uncommitted change(s)")
        if ahead and ahead != "0":
            bits.append(f"{ahead} unpushed commit(s)")
        if not git(root, "remote").strip():
            bits.append("NO REMOTE (nothing is backed up)")
        out.append("Git: " + ", ".join(bits))
    else:
        out.append("Git: not a repository yet")

    try:
        feats = load_features(root)
    except ValueError:
        feats = []
        out.append("features.json: invalid JSON")
    if feats:
        done = sum(1 for f in feats if f.get("passes") is True)
        out.append(f"Features: {done}/{len(feats)} passing")
        todo = [f for f in feats if f.get("passes") is not True]
        if todo:
            ms = min((f.get("milestone", 999) for f in todo), default=None)
            nxt = [f.get("id", "?") for f in todo if f.get("milestone", 999) == ms][:6]
            out.append(f"Next milestone ({ms}) still failing: {', '.join(nxt)}")

    proposed = [p.name for _, p, m in decision_records(root) if m.get("status", "").startswith("proposed")]
    if proposed:
        out.append(f"Decision records awaiting your review: {', '.join(proposed[:4])}")

    progress = sorted((root / "progress").glob("*.md")) if (root / "progress").is_dir() else []
    if progress:
        out.append(f"Last session log: progress/{progress[-1].name}")

    out.append("")
    out.append("### STATE.md")
    out.extend(state_excerpt(root))
    out.append("")
    out.append("Read AGENTS.md for the rules. End the session with /playbook:handoff.")
    return out[:MAX_LINES]


def main() -> int:
    print("\n".join(build(project_root())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
