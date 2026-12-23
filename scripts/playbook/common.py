"""Shared helpers for the playbook scripts. Python 3 standard library only."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

DEFAULT_CONFIG = {
    "commands": {"check": [], "fast": []},
    "overnight": {
        "max_budget_usd": 5,
        "max_turns": 60,
        "permission_mode": "auto",
        "model": "sonnet",
    },
    "notify": {"ntfy_server": "https://ntfy.sh", "ntfy_topic_env": "PLAYBOOK_NTFY_TOPIC"},
    "limits": {"state_md_lines": 60, "agents_md_lines": 80},
}


def project_root() -> Path:
    """The project root: $CLAUDE_PROJECT_DIR, else the git toplevel, else the parent of scripts/."""
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env and Path(env).is_dir():
        return Path(env).resolve()
    here = Path(__file__).resolve().parent.parent.parent
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=here, capture_output=True, text=True, check=True,
        ).stdout.strip()
        if out:
            return Path(out)
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    return here


def load_config(root: Path) -> dict:
    """playbook.json merged over the defaults (one level deep)."""
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    path = root / "playbook.json"
    if path.exists():
        user = json.loads(path.read_text())
        for key, value in user.items():
            if isinstance(value, dict) and isinstance(cfg.get(key), dict):
                cfg[key].update(value)
            else:
                cfg[key] = value
    return cfg


def git(root: Path, *args: str) -> str:
    """Run git and return stdout, or '' if git fails or isn't a repo."""
    try:
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def is_git_repo(root: Path) -> bool:
    return git(root, "rev-parse", "--is-inside-work-tree").strip() == "true"


FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n?", re.S)


def front_matter(text: str) -> dict:
    """Parse simple `key: value` YAML front matter (no nesting)."""
    m = FRONT_MATTER.match(text)
    if not m:
        return {}
    data = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip().strip("\"'")
    return data


def load_features(root: Path) -> list[dict]:
    path = root / "features.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text() or "[]")
    if isinstance(data, dict):
        data = data.get("features", [])
    return data


def ac_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    return [str(v) for v in value]
