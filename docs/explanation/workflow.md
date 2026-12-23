# How the workflow fits together

The full guide is the Claude project playbook (Parts 1–3). This page is the map.

```mermaid
flowchart TD
  A[IDEA.md] --> B["/playbook:blindspots"]
  B --> C["/playbook:interview"]
  C --> D[SPEC.md via /playbook:spec]
  D --> E["/playbook:stress-test"]
  E --> F["/playbook:scaffold<br>PLAN.md + features.json"]
  F --> G[Milestone loop<br>/playbook:milestone]
  G --> H["/playbook:review"]
  H --> I["/playbook:ship"]
  I --> J{More milestones?}
  J -- yes --> G
  J -- no --> K["/playbook:v1-audit + release"]
  K --> L[Maintenance<br>change, scope, refactor, health]
```

## Why files, not chat

Every session starts with an empty memory. The repo is the memory:

- **SPEC.md** says what and why. Locked during builds.
- **features.json** says what's done, and the tests prove it.
- **STATE.md** is the five-minute briefing, rewritten every session.
- **progress/** is the diary, one file per session.
- **docs/decisions/** says why things are the way they are.

`scripts/check` keeps them consistent, and the same script runs everywhere (pre-commit,
CI, the Stop hook), so "it passed" means the same thing to you, to CI and to Claude.
