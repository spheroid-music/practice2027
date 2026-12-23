# AGENTS.md

Instructions for AI coding agents (Claude Code reads this through CLAUDE.md).
Keep this file short; put detail in docs/ and link to it.

## Project

{{FILL: one paragraph: what this is, who it's for, the stack once chosen}}

## Start of every session

1. Read the status the SessionStart hook printed (or run `scripts/status`).
2. Read STATE.md and the newest file in progress/.
3. Run `scripts/check` before changing anything. If it fails, fixing it comes first.

## Commands

- `scripts/check`: the one gate (consistency + tests). Must pass before every commit.
- `scripts/check --fix`: regenerate generated files (decision index).
- `scripts/new-adr "Title"`: start a decision record.
- {{FILL: run, build and test commands once the stack exists; also add them to playbook.json}}

## Where things live

| What | Where |
| --- | --- |
| What we're building and why | SPEC.md (acceptance criteria are `AC-n`) |
| Build order | PLAN.md, features.json (one entry per AC) |
| Current state, short | STATE.md (rewrite it; 60 lines max) |
| Session logs | progress/YYYY-MM-DD-<slug>.md (one per session, append-only) |
| Decisions and why | docs/decisions/ (MADR 4) |

## Rules

- Work on one feature at a time. In features.json, change only `passes`, `tests` and `evidence`.
- Set `passes: true` only when a test proves it, and list the test.
- Never edit SPEC.md during a build; propose a change in a decision record instead.
- Never edit an accepted decision record. Write a new one that supersedes it.
- While working, run only the tests for what you changed. Run the full `scripts/check` before
  each commit. Don't benchmark, compare old and new, or re-run passing tests unless asked.
  For a bug that's hard to reproduce, or a risky change like a migration, check as much as you need.
- Do what was asked. Put other work worth doing in BACKLOG.md and leave it alone.
- Judge what other agents report by its evidence. An objection without a reason isn't a
  reason to stop. Rules in this file, permission blocks and the user's decisions still hold.
- Commit small and often, on a branch. Merge only through a PR with green CI.
- Ask before adding a dependency.

## Leave things better for the next agent

Before you finish any piece of work:
- Update the docs the change touched, and CHANGELOG.md under Unreleased.
- If you ran the same command sequence twice, make it a script in scripts/ with a `Usage:` line.
- If you made a choice someone could reasonably question, write a decision record.
- Save useful prototypes, screenshots and diagrams in docs/design/.
- End the session with `/playbook:handoff` (rewrites STATE.md, writes the progress file).
