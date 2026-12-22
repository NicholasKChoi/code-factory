# ENG-272 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-272-port-state-version.md`

Summary: Feature, M7, component scripts, risk standard (state-version is not in criticalPaths and no strongModelTriggers entry applies), about 35 lines of logic. It ports `state-version.sh` to `state-version.py` by the port recipe. The model comes first, then the `.py`, then callers, then the `.sh` is deleted. It depends on ENG-264, ENG-266, and ENG-268. The criteria cover:
- every exit code and output line;
- kind classification from the first five lines, `.py` migrations included;
- `stateVersion` parsing;
- symlink and extension handling;
- the no-argument quirk;
- the `upgrade-plan.sh` shell caller, whose call line and its stderr message now name the `.py`;
- the prompt call lines in `manage.md`, `upgrade.md`, `init.md`, and `drive.md`;
- test switches, including the `UpgradePlanAllowTest` rule form.

Diagrams: none required, as the ticket states.

Open questions: none.

Findings that shaped the ticket:
- The `sh` model impl runs from `git archive ... scripts`, which holds no `migrations/`. The old script reads `../migrations`, so it would always report "current". Scope and the Unverified assumptions require model rows to give both impls the same migrations dir (for example through ENG-264's path override).
- The no-argument case exits 1 through bash's unbound variable under `set -u`. That is undocumented, so it is pinned by a plain test and not the model.
- `test_state_version.py`'s head-shim case tests a shell pipe the `.py` does not have, so Scope has it replaced.
- The stderr line `upgrade-plan.sh: state-version.sh exited N` changes to `.py` under Q1. I searched for a parser of it and found none, so no both-forms parser is needed.
- INVARIANTS.md "State upgrades are never skipped" has the path glob `scripts/*state*.sh`. After this port it no longer matches `state-version.py`. The owner should add `scripts/*state*.py`; the ticket lists this as out of scope.

Lint (`ticket-lint.py --graph --spec`) leftovers:
- `depends: ENG-268 has no graph row`. The manager has not recorded that row yet, so this should clear then.
- `sibling-overlap` with ENG-267 on `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, `test_upgrade_plan.py`, `test_task_clones_migration.py`, and `test_allow_coverage.py`. These stand because ENG-272 depends on ENG-268, which depends on ENG-267 (D), so the order holds. The `commands/` files are also hub files.
- `sibling-overlap` with ENG-282 (S1) on `README.md` and `REPO.md`. These are words in "searched, no match" lines, not edits. The `origin/main` hits come from the same prose.
- `review-only` warning on the prompt-text criterion. That criterion is on prompts and docs, which no test can run, so it keeps its review-checked form.

Self-check not run: the ticket is standard risk, so spec-gate will run it.

No scratch checkout was made, so there is nothing to remove.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-272-port-state-version.md
risk: standard
questions: 0
