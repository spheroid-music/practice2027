"""Builds throwaway copies of a project for the script tests."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[2]
SKIP = {".git", ".review", "__pycache__", ".claude/state"}


def copy_template(dest: Path) -> Path:
    def ignore(dirpath, names):
        rel = Path(dirpath).relative_to(TEMPLATE)
        return [n for n in names if n in SKIP or str(rel / n) in SKIP]
    shutil.copytree(TEMPLATE, dest, ignore=ignore)
    return dest


class ProjectCase(unittest.TestCase):
    """Each test gets a fresh git-initialised copy of the template."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = copy_template(Path(self.tmp.name) / "proj")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              capture_output=True, text=True).stdout

    def run_script(self, name, *args, stdin="", env=None):
        e = {k: v for k, v in os.environ.items() if not k.startswith(("PLAYBOOK_", "CLAUDE_"))}
        e["CLAUDE_PROJECT_DIR"] = str(self.root)
        e.update(env or {})
        return subprocess.run([str(self.root / "scripts" / name), *args], cwd=self.root,
                              input=stdin, capture_output=True, text=True, env=e)

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def no_project_commands(self):
        """Stop check from running the test suite recursively."""
        self.write("playbook.json", '{"commands": {"check": [], "fast": []}}')
