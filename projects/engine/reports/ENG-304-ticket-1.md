# ENG-304 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-304-port-pull-main.md

Summary: "Port pull-main.sh to pull-main.py" (Feature, M7, scripts, ~60 LOC of logic). Depends on ENG-264, ENG-266, ENG-268, ENG-269 as given. Criteria cover the model on both impls, the fast-forward, every skip reason leaving the checkout untouched, `current` for at-tip and ahead, exit 2 cases, git-status passthrough on a guard failure, code-repo resolution from a checkout or state dir, the missing-model check, the shebang and docstring, `test_allow_coverage.py`, prompt text, and unchanged pre-existing assertions. Risk stays standard: `pull-main.sh` is not in `criticalPaths`, and no strongModelTriggers item applies. It runs git on the owner's checkout, but every guard is pinned by a criterion.

Findings:
- Callers: only `commands/manage.md` (Reconcile call line) and `commands/upgrade.md` (allow check list). No shell caller exists. No Python script, migration, bot, or hook names it, so no shell call line needs editing.
- Tests that name it: `test_pull_main.py` (`SCRIPT`) and one prompt-call line in `test_allow_coverage.py`'s base-rules test. That line is parsed against live `allow` output, so it must move to `.py` once the `.sh` is gone. Scope states the rule.
- On merge: REPO.md Conventions names `pull-main.sh`; the item changes it to `pull-main.py`.
- Q1 (owner answer): no parser of a `pull-main.sh:` message found. The implementer repeats the grep and accepts both forms in any reader found.
- Invariants: lint required naming "State upgrades are never skipped" and "No owner answer is lost" (the Scope search rule mentions `templates/` and `bot/`). Both are listed as found-nothing.
- Lint: no errors. Only `sibling-overlap` warnings remain, for `commands/manage.md`, `commands/upgrade.md`, `tests/acceptance/test_allow_coverage.py`, `README.md`, and `scripts/allow.sh`. These are hub files (the plan's "hub conflicts"; REPO.md `hubFiles` lists manage.md), where the rebase agent resolves mechanical conflicts. The ENG-273 `reconcile.py` overlap comes from my evidence mention (no edit to it). Each port edits a different line of upgrade.md's list and of the coverage test.
- Fetch timeout: the 60 s bound with `--kill-after=5` cannot be waited out by a test. It is listed under Unverified assumptions, not as a criterion.

Diagrams: none (single-component).
Open questions: none.
Overlap with existing tickets: none that need a merge or ordering edge.
Checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-304-port-pull-main.md
risk: standard
questions: 0
