# Decision records

Each record explains one decision: the problem, the options, what we chose and why.
Format: [MADR 4](https://adr.github.io/madr/). Create one with `scripts/new-adr "Title"`.

Rules: an accepted record is never edited. To change a decision, write a new record
that supersedes it, then set the old one's status to `superseded by NNNN` (nothing else).
`scripts/check` enforces this and keeps the index below current (`scripts/check --fix`).

<!-- index:start -->
| # | Decision | Status |
| --- | --- | --- |
| 0001 | [Use the Claude playbook workflow](0001-use-the-claude-playbook.md) | accepted |
<!-- index:end -->
