---
status: accepted
date: 2026-12-12
---

# Use the Claude playbook workflow

## Context and problem statement

This project is built mostly by Claude Code agents across many sessions. Each session starts
with no memory, so the project itself has to hold the plan, the state and the reasons.

## Considered options

* Ad-hoc prompting, with state kept in chat history
* The Claude playbook: spec-first, milestone loop, review panel, files as memory

## Decision outcome

Chosen option: "The Claude playbook", because it keeps everything an agent needs in the repo
(SPEC.md, features.json, STATE.md, progress/, decision records) and checks it with one gate.

### Consequences

* Good, because any new session can pick up from the files alone.
* Good, because `scripts/check` catches drift between the spec, the features and the records.
* Bad, because keeping the files current takes a few minutes per session (`/playbook:handoff`).

## More information

Plugin: https://github.com/spheroid-music/claude-playbook
