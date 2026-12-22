# ENG-311 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-311-code-repo-fails-outside-git-repo.md

Summary: Bug, scripts, Priority low, Risk standard, about 5 LOC. Cause: in `scripts/code-repo.sh` the fallback `dirname "$(git ... rev-parse --git-common-dir)"` runs the failing git inside a nested substitution that is an argument of `dirname`, so `set -e` never sees it and `dirname ""` prints `.`. The fix assigns the rev-parse result on its own so the script prints nothing to stdout, passes git's `fatal:` through, and exits non-zero. A non-empty `code-factory.repo` config still wins. Scope also covers a grep for the same `dirname "$(` pattern and a rule that every caller treats a non-zero exit as "no code repo". The hook and the Python callers already check the exit code, and `pull-main` already tolerates failure. The other callers run under `set -e`. Criteria: failure case with a regression test that fails at the base; config precedence; main checkout and worktree still resolve; the header documents the exit code; per-caller behavior; lint and shellcheck. No test of the script exists today; the new one is `tests/acceptance/test_code_repo.py`. Docs: none, so the proposal is below.

Diagrams: none (single component).
Open questions: none.

## Ordering with ENG-269 (manager must act)
The fix belongs BEFORE the port. I set ENG-311 `Depends on: none`. ENG-269's model currently records the `.` quirk, so ENG-269 needs a re-spec with `Depends on` ENG-311. Its Scope item 1 bullet on "a path that is not in a git repo" becomes "prints nothing, fatal on stderr, exits with the code the header documents", its `exits` row holds that code, and its criterion 3 and the Out of scope "fixing the `.` fallback" are dropped. Its `origin.commit` then falls after this fix. This keeps the design rule "ports never fix behavior": the model records fixed `.sh` behavior and the port copies it. Because the port deletes `code-repo.sh`, none of this fix is thrown away.

Lint: no errors. Warnings left are `sibling-overlap` with ENG-266, ENG-269, ENG-283 and ENG-295, all on `scripts/code-repo.sh`. These are the ports and edits that touch or delete the file after the fix. Setting `Depends on` ENG-311 in their rows resolves them; ENG-266 is the only one that may run first (it edits the drive-loop plugin-updated list, not code-repo.sh behavior; the manager decides the order).

## Proposed docs item
Title: `(docs) Document code-repo's resolution rules and failure exit`. Code: `scripts/code-repo.sh` (later `code-repo.py`) resolution order, namely `code-factory.repo` from the clone's git config, else the parent of `git rev-parse --git-common-dir`. The claim to add: the script prints the code repo's main checkout, and exits non-zero with git's message for a path outside a git repo or a nonexistent path. No file in `docs/` or `README.md` names the script today.

Scratch checkout: none made (read via `git show origin/main`). Unverified: the new `Unverified assumptions` entry (git failure output and exit code) was not run in a clean sandbox.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-311-code-repo-fails-outside-git-repo.md
risk: standard
questions: 0
