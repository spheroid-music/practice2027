# Scripts

All scripts are Bash entry points over Python 3 standard-library modules in `scripts/playbook/`.
Every script has a `Usage:` line (checked by `scripts/check`).

| Script | Does | Used by |
| --- | --- | --- |
| `scripts/check [--fast] [--fix] [--quiet]` | Consistency checks, then `playbook.json` commands | pre-commit (`--fast`), pre-push, CI, Stop gate, you |
| `scripts/status` | ≤30-line status: git, features, records awaiting review, STATE.md | SessionStart hook |
| `scripts/new-adr "Title" [--supersedes NNNN]` | Next numbered MADR record, index refreshed | you, Claude |
| `scripts/notify TITLE MSG` / `--hook` | notify-send + ntfy | Notification hook, overnight |
| `scripts/stop-gate` | Blocks stopping while checks fail (unattended only, 3 retries) | Stop hook |
| `scripts/overnight [...]` | Guarded unattended run | you |
| `scripts/install-hooks` | Enables `.githooks/` | once per clone |

## What `scripts/check` checks

Errors (fail):

- `CLAUDE.md` is exactly `@AGENTS.md`.
- `features.json` is valid; every feature has `id`, `ac` and boolean `passes`; no duplicate ids.
- Every `AC-n` in SPEC.md is covered by a feature, and every feature's ACs exist in SPEC.md.
- Tests listed by a feature exist.
- The decision index in `docs/decisions/README.md` is current; statuses are valid.
- Accepted decision records weren't edited (only `status` may change).

Warnings:

- A passing feature lists no tests or evidence.
- A script has no `Usage:` line.
- STATE.md or AGENTS.md is over its line limit.

## `features.json` entry

```json
{
  "id": "F-3",
  "milestone": 2,
  "ac": ["AC-4"],
  "title": "Search by title",
  "passes": false,
  "tests": ["tests/test_search.py::test_title_match"],
  "evidence": "docs/design/2026-12-20-search.png"
}
```

## `playbook.json`

| Key | Default | Meaning |
| --- | --- | --- |
| `commands.check` | template's own tests | Shell commands `scripts/check` runs |
| `commands.fast` | none | Quick subset for the pre-commit hook |
| `overnight.max_budget_usd` | 5 | `--max-budget-usd` |
| `overnight.max_turns` | 60 | `--max-turns` |
| `overnight.permission_mode` | auto | `--permission-mode` |
| `overnight.model` | sonnet | `--model` |
| `notify.ntfy_server` | https://ntfy.sh | ntfy server |
| `notify.ntfy_topic_env` | PLAYBOOK_NTFY_TOPIC | env var holding the topic |
| `limits.*` | 60 / 80 | line limits for STATE.md / AGENTS.md |
