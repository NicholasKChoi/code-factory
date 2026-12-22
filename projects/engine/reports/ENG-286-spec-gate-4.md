# ENG-286 spec-gate report (4)

Read at `origin/main`. ENG-264, 265, 266, 267 and 268 are integrated. ENG-269 has no branch. Its ticket changes the `code-repo` call line in `locate.sh`, and the ticket reads that as part of "the base tip".

## Notes

- `ticket-lint.py` reports no errors. Its warnings are all sibling-overlap on one-line call-site edits in `commands/*.md` and `test_allow_coverage.py`. `commands/manage.md` is a hubFile, so the rebase agent resolves those. ENG-283 also edits `test_checkout.py:326`, so expect a mechanical rebase conflict.
- Both gaps from report 2 are closed. `locate.py` is marked new, and `test_python_allow_rules_migration.py` and `test_code_repo.py` are named in Scope and in criterion 56.
- I re-grepped `locate.sh` at `origin/main`, outside the frozen migrations. Every match is in the Scope list: the prompt sites, `scripts/run.sh:18`, and the tests (`test_allow.py:370` already accepts both forms). No doc or other script's output names it. Scope's "no doc has one" holds.
- `LocateInsideStateTest` exists in `tests/acceptance/test_locate.py`, as criterion 51 says. `script_cmd` and `plugin.py` exist at the base.
- Risk `standard` is right. `locate` is not a `criticalPaths` symbol, it opens no PR, and the model plus the stub `code-repo` test cover its behavior.
- The remaining items (open questions, invariants, contracts, size, diagrams, On merge, docs, input validation, rule exceptions, unverified assumptions) raise no gap.

## Verdict

verdict: READY
