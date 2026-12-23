# Git basics for this workflow

Just enough git to work safely. Claude runs most of these for you, but you should
recognise them.

## The mental model

- A **commit** is a saved snapshot. Commit small and often: every commit is a point you can return to.
- A **branch** is a line of commits. `main` is the stable one. Work happens on other branches.
- The **remote** (`origin`, on GitHub) is the backup and the place CI runs.
- A **pull request (PR)** asks to merge a branch into `main`. CI runs `scripts/check` on it.

## Everyday commands

| You want to | Command |
| --- | --- |
| See what changed | `git status`, then `git diff` |
| Start new work | `git switch -c m3-search` (new branch from where you are) |
| Save a snapshot | `git add -A && git commit -m "Add search box"` |
| Back it up | `git push -u origin HEAD` |
| Open a PR | `gh pr create --fill` |
| Merge when CI is green | `gh pr merge --squash --delete-branch` (or `/playbook:ship`) |
| Get back to main | `git switch main && git pull` |
| See history | `git log --oneline --graph -20` |

## Habits

- Never work directly on `main`.
- Commit before you ask Claude for anything big, so there's an easy way back.
- Push at the end of every session. Unpushed work exists only on this computer.
- If something looks wrong, stop and read [git-rescue.md](git-rescue.md) before typing more commands.
