# Tech-lead report: batch ENG-308-ENG-308

Decision: no blockers, no untested hotspots. Opened a draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/403, base `main`, new, head fa88391e24ad184d22dcd7318393008f8bf8dd91

## Merge risk
**low** - CI config and a contributor note only; a revert undoes it, no public surface or critical path is touched, and a new test pins the lint commands.

## Review focus
No hotspots: the lint step edit is a handful of lines, and `test_ci_lint.py` fails if a `scripts/*.sh` glob returns, a command is removed, or a glob matches no file.

## Reviewed
Commits 604a2b97..fa88391e on `eng-308-ci-lint-python` against the merge base with origin/main. Files: `.github/workflows/ci.yml` (+6/-4), `CLAUDE.md` (+3/-1), `tests/acceptance/test_ci_lint.py` (+106). All globs in the lint step match tracked files (`migrations/*.py`, `integrations/*/*.py`, `migrations/*.sh`). `test_ci_lint` run from `tests/acceptance` passes (8 tests).

## Notes
- `drive-loop.sh` is the only `scripts/*.sh` left and is no longer linted by CI. The ticket accepts this.

## Verdict
verdict: OPENED
pr: ENG-308 403 fa88391e24ad184d22dcd7318393008f8bf8dd91 new
