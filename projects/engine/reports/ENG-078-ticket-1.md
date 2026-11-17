# ENG-078 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-078-auto-pull-main.md
Lint: clean.

Chore, component scripts, Risk standard, about 90 LOC, no dependencies, Milestone none.
It adds `scripts/pull-main.sh <path> <baseBranch>`. The script resolves the main checkout via `code-repo.sh` and runs `git pull --ff-only` only when HEAD is on the base branch, no tracked changes exist, no operation is in progress, and the update is a fast-forward. Otherwise it prints a skip reason and exits 0.
Other scope:
- `commands/manage.md` step 0.2 attempts the pull instead of filing the handoff. It files the handoff only on a skip or a `bot/` change.
- `scripts/allow.sh` gets an allow rule for the script, and the upgrade permissions check looks it up.
- Acceptance tests in `tests/acceptance/test_pull_main.py`.
- A CHANGELOG entry.

Decision: untracked files do not count as dirty. A fast-forward never touches them, and git itself refuses one that would overwrite an untracked file, which becomes a skip.

On merge: rewrite the REPO.md Conventions bullet. The rule lives there today (REPO.md is state), so the manager prose stays conditional on that convention. No migration is needed because no REPO.md field format changes.

No diagram. Open questions: none. No overlap with open tickets (I did not scan the tickets directory).

Not done: I ran no search, diff, or mutation commands. The criteria are behavior and test cases only.
