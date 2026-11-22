# ENG-131 implementer 7 (Rework 1)

- Ticket: ENG-131, Rework 1 (review-6 finding: usage-error tests could not tell rejection order from env/stream read).
- Branch: eng-131-pass-context-check
- Tip: 64cd9ef79f82baa3a62bffc4066c562e7779ecdd (one commit on 7010149)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-131-pass-context-check
- Checkout sync: `checkout.sh task ... origin/main` printed `reused ... 7010149`; the checkout has no `origin/eng-131-pass-context-check` ref, so the own-commit check was skipped per common.md, and the tip did not change.

## Files touched
- `tests/acceptance/test_pass_context.py`: new helper `PassContextCase.assert_usage_under_every_env(*args)`. It runs one argument set under four env setups: over-cap stream with cap 120000 (the existing setup), both vars unset, cap `0` with an over-cap stream, and cap `120000` with a stream path that does not exist. Each setup expects exit 2, empty stdout, and `usage` on stderr. It also checks that the existing marker is unchanged. `test_argument_errors_exit_2_before_reading_env_or_stream` (4 arg forms) and `test_a_name_not_in_the_table_exits_2_and_never_reaches_the_cap_check` (14 rejected names) now call it.
- Ticket: ticked both Rework 1 boxes.

No production code changed (`git diff --stat 7010149` shows only the test file).

## Tests
- `python3 -m unittest test_pass_context test_allow_coverage` (from tests/acceptance): 31 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 tests, OK (37 skipped, discord.py not installed locally).
- What the tests encode: an argument error or a unit missing from the table exits 2 before the env or the stream is read, and leaves the marker unchanged.
- Acceptance spec run: `cd tests/acceptance && timeout 300 python3 -m unittest test_pass_context` passed.

## Pre-existing tests edited
- `test_pass_context.py:UsageTest.test_argument_errors_exit_2_before_reading_env_or_stream` and `test_a_name_not_in_the_table_exits_2_and_never_reaches_the_cap_check`: added the three env setups. Rework 1 Required fixes allowed this. Both tests are from this branch and are not on base.

## Mutation checks (scratch `mutate-ENG-131`)
Pre and post record of the task checkout: empty status, diff hash `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` both times (match). The scratch was created with `checkout.sh scratch ... mutate-ENG-131 eng-131-pass-context-check eng-131-pass-context-check` at 64cd9ef. Nothing was uncommitted, so nothing needed copying. No provisioning was needed: stdlib python, no codegen, no acceptanceSetup. Every break was reset with `git checkout -- scripts/pass-context.sh` followed by a passing `git diff --exit-code`. The scratch was removed (exit 0).

1. Moved the unit `case` block (`scripts/pass-context.sh:42-45`) below the `off` block (the review's mutation). Rejected-unit rows failed under `env unset` and `cap 0, over-cap stream`, 28 subtests, each with `(0, 'off\n') != (2, '')`.
2. Stream read before the unit check: added a readability check of `$CODE_FACTORY_DRIVE_STREAM` that exits 1, between line 41 and the `case`. Rejected-unit rows failed under `missing stream`, 14 subtests, each with `(1, '') != (2, '')`.
3. Moved the argument check (line 41) and the `case` below the `off` block. Argument-error rows failed under `env unset` and `cap 0`, 8 subtests, each with `(0, 'off\n') != (2, '')`.
4. Same stream-read check as break 2, placed before line 41. Argument-error rows failed under `missing stream`, 4 subtests, each with `(1, '') != (2, '')`.
5. Wrote `1 1` to `<stream>.cap` before line 41. The marker assertion failed in both tests (`'1 1\n' != 'old marker\n'`).

## Lint / build / codegen
- Lint (`bash -n`, `py_compile`, `shellcheck -S warning`): clean.
- Build and codegen: not set.

## Doc claims
None added or changed.

## Invariant check
- No prompt, script, or allow-rule change, so the "Rules agree across agents", "Merging stays gated", and "Plugin paths stay portable" invariants are unaffected.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Status
needs_review
