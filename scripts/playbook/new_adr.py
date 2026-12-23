"""Create the next numbered decision record (MADR 4) and refresh the index."""

from __future__ import annotations

import argparse
import datetime
import re
import sys

from .common import project_root
from .consistency import Report, check_decision_index, decision_records

FALLBACK = """---
status: proposed
date: {date}
---

# {title}

## Context and problem statement

## Considered options

## Decision outcome

Chosen option: "", because

### Consequences

* Good, because
* Bad, because
"""


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "decision"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="scripts/new-adr", description="Create a decision record.")
    ap.add_argument("title", help='e.g. "Store data in SQLite"')
    ap.add_argument("--supersedes", help="number of the record this replaces, e.g. 0003")
    args = ap.parse_args(argv)

    root = project_root()
    folder = root / "docs" / "decisions"
    folder.mkdir(parents=True, exist_ok=True)
    nums = [int(n) for n, _, _ in decision_records(root)]
    num = f"{(max(nums) + 1) if nums else 1:04d}"
    template = folder / "template.md"
    text = template.read_text() if template.exists() else FALLBACK
    today = datetime.date.today().isoformat()
    text = text.replace("{date}", today).replace("{title}", args.title)
    text = re.sub(r"^date:.*$", f"date: {today}", text, count=1, flags=re.M)
    text = re.sub(r"^# .*$", f"# {args.title}", text, count=1, flags=re.M)
    if args.supersedes:
        old = [p for n, p, _ in decision_records(root) if n == args.supersedes.zfill(4)]
        if not old:
            print(f"No record {args.supersedes} found", file=sys.stderr)
            return 1
        text = text.replace("## Context and problem statement",
                            f"Supersedes [{old[0].stem}]({old[0].name}).\n\n## Context and problem statement", 1)
    path = folder / f"{num}-{slugify(args.title)}.md"
    path.write_text(text)
    check_decision_index(root, Report(), fix=True)
    print(path.relative_to(root))
    if args.supersedes:
        print(f"Now set `status: superseded by {num}` in record {args.supersedes}; change nothing else in it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
