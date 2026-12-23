# {{FILL: project name}}

{{FILL: one-sentence description}}

## Getting started

```bash
scripts/install-hooks   # once per clone
scripts/check           # should print PASS
claude                  # then: /playbook:blindspots (new project) or read STATE.md
```

See [docs/how-to/setup.md](docs/how-to/setup.md) for full setup, including phone notifications.

## Layout

| Path | What |
| --- | --- |
| `AGENTS.md` | Instructions for AI agents (CLAUDE.md points here) |
| `IDEA.md`, `SPEC.md`, `PLAN.md` | Idea, spec and build plan |
| `features.json`, `STATE.md`, `progress/` | What's done, where we are, session logs |
| `docs/` | How-to, reference, explanation, decisions, design |
| `scripts/` | Repeatable tasks; `scripts/check` is the one gate |

Built with the [Claude playbook](https://github.com/spheroid-music/claude-playbook).
