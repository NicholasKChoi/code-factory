# Tech-lead gate: batch ENG-154-ENG-154

## Decision

No blockers, no untested hotspots. Pushed the branch and opened a draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/242 - base `main` - new - head cc39ba8fb63c7010838ab2dfeabc81bb63c16588

### Merge risk
**high** - a revert does not undo it: the migration writes `passDriver` into each state dir's REPO.md and raises `stateVersion` to 12.

### Review focus
- [`scripts/drive-loop.sh:524-545`](https://github.com/NicholasKChoi/code-factory/pull/242/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R524-R545) - if the routing of a driver result goes wrong, a usage-limit stop is counted as a failure and stops the loop after two, or a handoff runs no session, so the pass's work never happens - check that only exit 10 falls through to `run_claude` and that `reset` stays `-` for every exit except a usage limit - pinned by [`tests/acceptance/test_drive_loop.py`: test_failed_driver_pass_is_retried_once_then_stops](https://github.com/NicholasKChoi/code-factory/pull/242/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR1416-R1440)
- [`scripts/drive-loop.sh:260-263`](https://github.com/NicholasKChoi/code-factory/pull/242/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R260-R263) - a past or missing `limit:` epoch that produced a zero wait would turn a usage limit into a tight retry loop that burns all three waits at once - check that the fallback is an hour from now - pinned by [`tests/acceptance/test_drive_loop.py`: test_usage_limit_waits_for_the_reset_and_redoes_the_pass](https://github.com/NicholasKChoi/code-factory/pull/242/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR1373-R1402)
- [`migrations/012-pass-driver.sh:32-45`](https://github.com/NicholasKChoi/code-factory/pull/242/files#diff-60c324bae820ef258e1de9e932fd734c1be2f895d99dd816f1b8abd679869de9R32-R45) - an insert inside the `upgrade:` block would nest `passDriver` under `upgrade`, so the loop never reads it and every user's REPO.md is left malformed - check that the scan stops at the first line that is not indented - pinned by [`tests/acceptance/test_pass_driver_migration.py`: test_inserts_at_each_anchor](https://github.com/NicholasKChoi/code-factory/pull/242/files#diff-0c3d27a8153dc36bb01dcac70a7ad898c35e54e39ad25d63ffb8441fdce6b7aeR64-R82)

## What I reviewed

- Range: 0793c9f (merge base with origin/main, equal to the origin/main tip)..cc39ba8, one commit.
- Files: scripts/drive-loop.sh, migrations/012-pass-driver.sh, scripts/allow.sh, templates/REPO.md, commands/upgrade.md, commands/init.md, tests/acceptance/test_drive_loop.py, tests/acceptance/test_pass_driver_migration.py, tests/acceptance/test_allow.py.
- LoC: +697/-30 in total. Reviewable (tests excluded): +185/-22.
- Invariants checked:
  - State upgrades: migration 012 ships with `stateVersion: 12`.
  - Merging stays gated: the loop starts a driver and opens nothing itself.
  - Rules agree: the no-flag allow lists in upgrade.md and init.md and the allow.sh header all name run-pass.py, and drive-cost.py's header already handles `agent:` lines and `session=driver`.
  - Portable paths: no absolute paths were added.
- Open questions: none in PROJECT.md. All dependencies (ENG-150, ENG-152, ENG-153) are integrated, so the stack has a single member and the stack check passes.
- Each Review focus entry has a pinning test, and I read its assertions: wait bounds per `limit:` case, the retry-then-stop count with pass lines and rerun marker, and whole-file comparisons for each anchor.

## Non-blocking notes

- The `summarize_driver` usage-limit branch calls `int(limit)` after `str.isdigit()`, which accepts non-ASCII digits. Such a `limit:` value would crash the summary, and the pass would be treated as a failed pass. No producer: run-pass.py prints an ASCII epoch or `unknown`.
- With the default `session`, `limit_reset` now runs on every session pass instead of only on failed ones. Its result is used only when the result is not ok, so behavior is unchanged; it costs one extra grep per pass.
- The PR body omits the issue line because the ticket Source names no `GitHub issue #<n>`. The stack footer lists only #242, since no other PR in its dependency chain is open.

## Verdict
verdict: OPENED
pr: ENG-154 242 cc39ba8fb63c7010838ab2dfeabc81bb63c16588 new
