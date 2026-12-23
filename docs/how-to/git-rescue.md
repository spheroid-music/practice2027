# Git rescue

Calm first: git almost never loses committed work. Or ask Claude: `/playbook:git-rescue`.
It diagnoses first and asks before running anything destructive.

| Situation | Fix |
| --- | --- |
| Want to throw away uncommitted changes to one file | `git restore <file>` |
| Committed on `main` by mistake (not pushed) | `git switch -c my-branch`, then `git switch main && git reset --keep origin/main` |
| Last commit message is wrong (not pushed) | `git commit --amend -m "Better message"` |
| Undo a commit that's already pushed | `git revert <sha>` (makes a new commit that undoes it) |
| "Lost" a commit after a reset or rebase | `git reflog`, find it, then `git switch -c rescued <sha>` |
| Merge conflict | `git status` shows the files; fix the `<<<<<<<` sections, `git add` them, `git commit` (or `git merge --abort` to back out) |
| Stuck in a rebase | `git rebase --abort` |
| Detached HEAD | `git switch -c keep-this` to keep the work, or `git switch main` |
| Push rejected (remote is ahead) | `git pull --rebase`, fix any conflicts, push again |
| An overnight worktree you don't want | `git worktree remove <path> && git branch -D <branch>` |

Before any risky command, make a safety branch: `git branch backup-$(date +%s)`.
