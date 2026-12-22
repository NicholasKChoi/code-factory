# ENG-286 spec-gate report (2)

Read at `origin/main`. ENG-269 (code-repo port) is `needs_spec` and has no branch, so I read nothing from it.

## Notes

- Lint sibling-overlap warnings: ENG-270 to 306 share `commands/manage.md`, `commands/upgrade.md`, `test_allow_coverage.py` and other files with this ticket. These are one-line call-site edits. `commands/manage.md` is a hubFile, so the rebase agent resolves them.
- Closest overlap: ENG-283 edits `test_checkout.py:326`, which this ticket also edits. ENG-283 does not depend on ENG-286. Expect a mechanical rebase conflict; no ordering change is needed.
- Risk `standard` is right. `locate` is not in `criticalPaths`, and the port has a total model plus a tested `code-repo` subprocess call.
- Criterion 48's "before the `.py` is added" describes a PR sequence, not an end state. The end-state half is checkable, so this is not a gap.
- `test_allow.py:370` already handles both `locate.py` and `locate.sh`. `test_allow_coverage.py:196` and `:228` read the rule table, which ENG-267 drives.
- Scope grounding, open questions, invariants, contracts, diagrams, decisions, On merge, docs, input validation and rule exceptions raised no gap. The "search found none" claim for other scripts' output holds at the base.

## Spec gaps

- Scope item 2 and the lint - `scripts/locate.py` is not marked new, so the lint reports "does not exist at origin/main" at Scope lines 29, 33 and 35 - the implementer would build it anyway, but the lint stays red - fix: in Scope item 2, state that `scripts/locate.py` is a new file. [mechanical]
- Scope item 3 "Tests that run or name the script" - two tests that break when `locate.sh` is deleted are not named, so they could be missed - fix: add both to the Scope item 3 examples and to criterion 56's list of edited test files. First, `tests/acceptance/test_python_allow_rules_migration.py:16` has `COPIED = ("plugin.py", "allow.py", "code-repo.sh", "locate.sh")` and copies each from the real `scripts/` dir. It fails with FileNotFoundError once `locate.sh` is deleted. It also copies `code-repo.sh`, which ENG-269 deletes. Copy `locate.py` plus whichever `code-repo` form exists at the dependency tip, and update the docstring at line 43. Second, `tests/acceptance/test_code_repo.py:80` runs `scripts/locate.sh` from outside a repo. It should run `scripts/locate.py` with the same assertions. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
