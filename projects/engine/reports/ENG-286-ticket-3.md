# ENG-286 ticket report (3)

Re-spec of `tickets/ENG-286-port-locate.md`, folding in spec-gate report 2. Both gaps were `[mechanical]`, so I applied each stated fix plus a pattern search and skipped re-exploration.

- Gap 1: Scope item 2 now says `scripts/locate.py` is a new file. Scope item 3 (the test line and the Q1 grep line) and the `test_python_allow_rules_migration.py` example now say "new" next to each `locate.py` mention, so lint's path check passes.
- Gap 2: Scope item 3 now names `test_code_repo.py` and `test_python_allow_rules_migration.py` as examples, with the reason each breaks when `locate.sh` is deleted. For the second one it says to copy `locate.py` plus whichever `code-repo` form exists at the dependency tip, and to update the docstring that lists the copied files. Criterion 56 now names both files, tagged `(respec 1)`.
- Pattern search: I ran `git grep locate.sh origin/main` outside `commands/` and `migrations/`. It found `scripts/run.sh`, `test_allow.py` (already handles both names), `test_allow_coverage.py`, `test_checkout.py`, `test_code_repo.py`, `test_fixture.py`, `test_locate.py`, `test_python_allow_rules_migration.py` and `test_task_clones_migration.py`. Every one is now named in Scope or the examples. I did not search `commands/`; the ticket already lists its sites.
- I appended `## Re-spec 1`.
- Lint: `ticket-lint.py --graph --spec` prints only `sibling-overlap` warnings (about 40, against ENG-270 through ENG-312). They stand for the reason in spec-gate report 2: the overlaps are one-line call-site edits. `commands/manage.md` is a hubFile, so the rebase agent resolves conflicts there. ENG-283 also edits `test_checkout.py:326`, and no ordering change is needed.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-286-port-locate.md
risk: standard
questions: 0
