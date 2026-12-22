# Tech-lead report: batch ENG-311-ENG-311

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/355 (base main), new, head e69e4a6b09775aff62b39d105bdc72ec47407aec

## Merge risk
**medium** - changes the exit code and stdout of a script that `lock.sh`, `drive-loop.sh`, `checkout.sh`, `discovery.sh`, and `link.py` call, for the outside-a-repo case only; a revert undoes it.

## Review focus
- `scripts/code-repo.sh:11-13` - a caller that runs this under `set -e` on a state dir that is not a git repo now aborts where it used to carry on with `.` - check that every caller treats a failure as "no code repo" - pinned by `tests/acceptance/test_code_repo.py`: test_a_path_outside_any_repo_or_missing_prints_nothing_and_fails_with_gits_error

## Reviewed
Commits 7394354..e69e4a6 (2 commits), 6 files, +111/-1. Production change is +3/-1 in `scripts/code-repo.sh`; the rest is tests and fixtures. Callers read: `lock.sh`, `drive-loop.sh`, `discovery.sh`, `link.py`, `hooks/register.ts`. Each fails loudly or skips on a non-zero exit, which is the intended outcome. The test fixtures that depended on the `.` fallback now `git init` their state dirs.

## Notes
- The stack check is trivial: one member, with no base-only branch.
- No invariant is touched, and no `criticalPaths` symbol changed.
- I did not run the test suite. The suite and acceptance-test gates ran earlier.

## Verdict
verdict: OPENED
pr: ENG-311 355 e69e4a6b09775aff62b39d105bdc72ec47407aec new
