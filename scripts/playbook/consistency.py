"""Consistency checks across the project's state files.

Errors fail `scripts/check`; warnings are printed but don't.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from .common import ac_list, front_matter, git, is_git_repo, load_config, load_features

AC_DEF = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*)?(AC-\d+)\b", re.M)
INDEX_START = "<!-- index:start -->"
INDEX_END = "<!-- index:end -->"
RECORD_NAME = re.compile(r"^(\d{4})-.+\.md$")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


# --- individual checks -------------------------------------------------------


def check_claude_md(root: Path, r: Report) -> None:
    path = root / "CLAUDE.md"
    if not path.exists():
        r.error("CLAUDE.md is missing. It should contain exactly: @AGENTS.md")
        return
    if path.read_text().strip() != "@AGENTS.md":
        r.error("CLAUDE.md must contain only `@AGENTS.md`. Put project instructions in AGENTS.md.")


def spec_acs(root: Path) -> list[str]:
    path = root / "SPEC.md"
    if not path.exists():
        return []
    return sorted(set(AC_DEF.findall(path.read_text())), key=lambda s: int(s[3:]))


def check_features(root: Path, r: Report) -> None:
    try:
        features = load_features(root)
    except ValueError as exc:
        r.error(f"features.json is not valid JSON: {exc}")
        return
    if not features:
        return  # nothing planned yet (before Phase 4)
    defined = set(spec_acs(root))
    seen_ids: set[str] = set()
    covered: set[str] = set()
    for i, feat in enumerate(features):
        fid = feat.get("id") or f"#{i}"
        if fid in seen_ids:
            r.error(f"features.json: duplicate id {fid}")
        seen_ids.add(fid)
        if not isinstance(feat.get("passes"), bool):
            r.error(f"features.json: {fid} needs \"passes\": true or false")
        acs = ac_list(feat.get("ac"))
        if not acs:
            r.error(f"features.json: {fid} has no \"ac\" (acceptance criterion)")
        for ac in acs:
            covered.add(ac)
            if defined and ac not in defined:
                r.error(f"features.json: {fid} references {ac}, which isn't in SPEC.md")
        if feat.get("passes") is True and not (feat.get("tests") or feat.get("evidence")):
            r.warn(f"features.json: {fid} passes but lists no tests or evidence")
        for t in feat.get("tests", []) or []:
            test_file = str(t).split("::")[0]
            if test_file and not (root / test_file).exists():
                r.error(f"features.json: {fid} lists test {test_file}, which doesn't exist")
    for ac in sorted(defined - covered, key=lambda s: int(s[3:])):
        r.error(f"SPEC.md defines {ac} but no feature in features.json covers it")


def decision_records(root: Path) -> list[tuple[str, Path, dict]]:
    folder = root / "docs" / "decisions"
    if not folder.is_dir():
        return []
    out = []
    for p in sorted(folder.iterdir()):
        m = RECORD_NAME.match(p.name)
        if m:
            out.append((m.group(1), p, front_matter(p.read_text())))
    return out


def render_index(records: list[tuple[str, Path, dict]]) -> str:
    if not records:
        return "_No decision records yet._"
    lines = ["| # | Decision | Status |", "| --- | --- | --- |"]
    for num, path, meta in records:
        title = first_heading(path) or path.stem
        status = meta.get("status", "?")
        lines.append(f"| {num} | [{title}]({path.name}) | {status} |")
    return "\n".join(lines)


def first_heading(path: Path) -> str:
    for line in path.read_text().splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def check_decision_index(root: Path, r: Report, fix: bool = False) -> None:
    readme = root / "docs" / "decisions" / "README.md"
    records = decision_records(root)
    if not readme.exists():
        if records:
            r.error("docs/decisions/README.md is missing; run scripts/check --fix")
        return
    text = readme.read_text()
    if INDEX_START not in text or INDEX_END not in text:
        r.warn("docs/decisions/README.md has no index markers; index not checked")
        return
    head, _, rest = text.partition(INDEX_START)
    current, _, tail = rest.partition(INDEX_END)
    wanted = "\n" + render_index(records) + "\n"
    if current != wanted:
        if fix:
            readme.write_text(head + INDEX_START + wanted + INDEX_END + tail)
        else:
            r.error("docs/decisions/README.md index is out of date; run scripts/check --fix")
    for num, path, meta in records:
        status = meta.get("status", "").split()[0].lower() if meta.get("status") else ""
        if status not in {"proposed", "accepted", "rejected", "deprecated", "superseded"}:
            r.error(f"{path.name}: status should be proposed, accepted, rejected, deprecated or superseded")


def body_without_status(text: str) -> str:
    """Record text minus the front-matter lines allowed to change on supersession."""
    return "\n".join(
        line for line in text.splitlines()
        if not re.match(r"^(status|superseded-by|superseded_by)\s*:", line.strip())
    )


def check_accepted_records_unchanged(root: Path, r: Report) -> None:
    """Accepted decision records may only change status (to superseded), never content."""
    base = os.environ.get("PLAYBOOK_BASE", "HEAD")
    if not is_git_repo(root) or not git(root, "rev-parse", "--verify", base).strip():
        return
    changed = git(root, "diff", "--name-only", base, "--", "docs/decisions").split()
    for rel in changed:
        path = root / rel
        if not RECORD_NAME.match(Path(rel).name) or not path.exists():
            continue
        old = git(root, "show", f"{base}:{rel}")
        if front_matter(old).get("status", "").lower().startswith("accepted"):
            if body_without_status(old) != body_without_status(path.read_text()):
                r.error(f"{rel} is accepted; don't edit it. Write a new record that supersedes it.")


def check_scripts_documented(root: Path, r: Report) -> None:
    folder = root / "scripts"
    if not folder.is_dir():
        return
    for p in sorted(folder.iterdir()):
        if p.is_file() and not p.name.startswith((".", "_")) and p.suffix in {"", ".sh", ".py"}:
            head = "\n".join(p.read_text(errors="ignore").splitlines()[:15])
            if "Usage:" not in head:
                r.warn(f"scripts/{p.name} has no 'Usage:' line in its first 15 lines")


def check_sizes(root: Path, r: Report) -> None:
    limits = load_config(root)["limits"]
    for name, key in (("STATE.md", "state_md_lines"), ("AGENTS.md", "agents_md_lines")):
        path = root / name
        if path.exists():
            n = len(path.read_text().splitlines())
            if n > limits[key]:
                r.warn(f"{name} is {n} lines (limit {limits[key]}); move detail into docs/ or progress/")


def run_all(root: Path, fix: bool = False) -> Report:
    r = Report()
    check_claude_md(root, r)
    check_features(root, r)
    check_decision_index(root, r, fix=fix)
    check_accepted_records_unchanged(root, r)
    check_scripts_documented(root, r)
    check_sizes(root, r)
    return r
