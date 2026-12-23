# Run Claude unattended (overnight)

## When it fits

Only when all five are true:

1. The milestone's features and acceptance criteria are written down.
2. `scripts/check` really tests them (a pass means something).
3. The work doesn't need your taste or decisions mid-way.
4. Everything is committed and pushed, so there's an easy way back.
5. You've done a supervised run of the same kind of work recently.

## Run it

```bash
/playbook:overnight          # in Claude: checks readiness and writes the goal file
scripts/overnight --goal-file .claude/state/overnight-goal.md --dry-run   # see exactly what will run
scripts/overnight --goal-file .claude/state/overnight-goal.md
```

What the launcher does:

- Refuses to start with uncommitted changes.
- Creates a separate worktree and branch (`overnight/<date-time>`), so your checkout is untouched.
- Runs `claude -p` with `.claude/settings.build.json` (SPEC.md locked), auto permission mode,
  the strict sandbox, and caps of $5 and 60 turns (change them in `playbook.json`).
- Keeps the computer awake with `systemd-inhibit`.
- Turns on the Stop gate: Claude can't stop while `scripts/check` fails (it retries up to 3 times).
- Notifies your desktop and phone when it starts and finishes.
- Writes a report to `.claude/state/overnight/<date-time>.md`.

## The morning after

1. Read the report and the progress file it wrote.
2. In the worktree, run `/playbook:review` before trusting anything.
3. If it's good, ship it as a PR (`/playbook:ship`). If not, delete the worktree and branch; nothing touched `main`.

## Practice ladder

Supervised auto mode for an hour, then a 1–2 hour unattended run while you're home, then a full night.
Move up only when the previous step's output needed no rescue.
