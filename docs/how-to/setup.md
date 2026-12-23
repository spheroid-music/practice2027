# Set up a new project

Do this once per project. Takes about five minutes.

## 0. Once per computer

Claude Code's sandbox on Linux needs two packages. The template's settings refuse to run
without the sandbox, so install them first:

```bash
sudo pacman -S --needed bubblewrap socat github-cli
gh auth login
```

## 1. Create the repo from the template

```bash
cd ~/documents/code
gh repo create spheroid-music/<name> --template spheroid-music/claude-project-template --public --clone
cd <name>
scripts/install-hooks
```

Use `--private` instead of `--public` if the project shouldn't be public.

## 2. Turn on branch protection (public repos)

So that `main` only changes through a pull request with green CI:

```bash
gh api -X PUT repos/spheroid-music/<name>/branches/main/protection \
  --input - <<'JSON'
{"required_status_checks":{"strict":true,"contexts":["check"]},
 "enforce_admins":false,"required_pull_request_reviews":null,"restrictions":null}
JSON
```

## 3. Open it in Claude Code

```bash
claude
```

The first time, Claude Code asks you to trust the folder and to install the `playbook`
plugin from the `claude-playbook` marketplace. Say yes to both. Then run `/doctor` once to
confirm the settings loaded cleanly.

The sandbox allows GitHub by default. When a command needs another site (a package
registry, say), Claude Code asks; add domains you always allow to
`sandbox.network.allowedDomains` in `.claude/settings.json`.

## 4. Phone notifications (optional, once per computer)

1. Install the ntfy app on your phone and subscribe to a topic with a long random name
   (anyone who knows the name can read it), e.g. `izzy-claude-7f3k2q9x`.
2. Add `export PLAYBOOK_NTFY_TOPIC=izzy-claude-7f3k2q9x` to `~/.bashrc`, then open a new terminal.
3. Test: `scripts/notify "Hello" "from $(basename "$PWD")"`.

## 5. Start

Fill in IDEA.md, then run `/playbook:blindspots`.

## When the stack is chosen

- Add the build and test commands to `playbook.json` (`commands.check`, and quick ones to `commands.fast`).
- Add the stack's setup step to `.github/workflows/ci.yml`.
- Add the package manager to `.github/dependabot.yml`.
- Add build output folders to `.gitignore`.
- Fill the `{{FILL}}` slots in AGENTS.md.
