# Tech-lead report: batch ENG-254

Decision: no blockers, no untested hotspots. Opened draft PR #341.

PR: https://github.com/NicholasKChoi/code-factory/pull/341 (base main, new, head eb1327be7a03c33d477d34c80efd0c7f208bb4e2)

## Merge risk
**medium** - adds a CLI surface and changes the driver's `Pass.bounce` and the manager's Rework prose; backward-compatible, no criticalPaths symbol, a revert undoes it.

## Review focus
- `scripts/run-pass.py:1012-1050` - a bounce could set the row twice or hand off in a different order than before (a no-fixes report at the cap) - pinned by `tests/acceptance/test_run_pass.py`: test_bounce_sets_row_once, test_no_required_fixes_hands_off_before_the_cap
- `scripts/rework.py:236-300` - a check run after the write leaves a half-applied Rework - pinned by `tests/acceptance/test_rework.py`: test_criterion_past_list_writes_nothing, test_flag_must_agree_with_report

## Reviewed
Commits 984e1e6f..eb1327be (6) vs merge-base with main: commands/manage.md, scripts/rework.py (new, 339), scripts/run-pass.py, tests/acceptance/test_rework.py (new), tests/acceptance/test_run_pass.py; +721/-169. Review (APPROVE), acceptance (PASS), and suite (PASS) reports present.

Main moved to 6c0bbb62: a `git merge-tree` of origin/main with the branch is clean (no conflict). Not rebased.

## Notes
- Invariants: none violated (script opens/merges nothing; prompt uses `${CLAUDE_PLUGIN_ROOT}`; no state format change).
- A lint failure leaves the section written and the row unchanged, as the driver did before.

## Verdict
verdict: OPENED
pr: ENG-254 341 eb1327be7a03c33d477d34c80efd0c7f208bb4e2 new
