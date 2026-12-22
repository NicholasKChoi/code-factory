# ENG-315 implementer report 2

- Ticket ENG-315, branch eng-315-drive-cost-no-reports-dir, tip b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-315-drive-cost-no-reports-dir (new checkout, so no own-commit check)

## Files touched
- scripts/drive-cost.py: `read_logs` catches `FileNotFoundError` and uses no logs; the header Exits paragraph is updated.
- tests/acceptance/test_drive_cost.py: `test_unlistable_reports_exits_1` is split into `test_reports_that_is_a_file_exits_1` and `test_missing_reports_dir_prints_zero_report`.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_drive_cost.py`: 27 tests, OK.
- `test_allow_coverage.py` and `test_load_budget.py`: OK.
- `commands.unit` (`discover -s bot/tests`): OK (skipped=66, discord.py absent locally).
- Invariants encoded: a missing `reports` dir gives exit 0, empty stderr and the zero report. A `reports` file gives exit 1, one stderr line and empty stdout.

## Pre-existing tests edited
- tests/acceptance/test_drive_cost.py:test_unlistable_reports_exits_1. The "reports missing" subcase now expects the zero report in its own test, and the "reports is a file" subcase moved unchanged to its own test. The ticket's Scope allows both changes.

## Doc claims
- Header, scripts/drive-cost.py: "Exits: 0 report printed, also when transcripts are missing, no log is in the window, or <PROJECT_DIR>/reports does not exist (zero counts); 1 <PROJECT_DIR>/reports exists but cannot be listed or a window log cannot be read". True per `read_logs`: `FileNotFoundError` gives `names = []`, and any other `OSError` raises `Fail(1)`.

## Pinned outputs
None.

## Bug regression
- Test: `test_missing_reports_dir_prints_zero_report`.
- Base: 5defc1afe077eceedabf073c16e802047a716d73, in a `regress-eng-315` scratch (removed afterwards).
- Command: `python3 -m unittest discover -s tests/acceptance -p test_drive_cost.py`.
- Failed at tests/acceptance/test_drive_cost.py:497: `(1, 'drive-cost.py: cannot list ...') != (0, '')`.

## Mutation checks
`mutation-items.sh` output: `at 5defc1afe077eceedabf073c16e802047a716d73 1fe2064e92bc1bbe`

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_drive_cost.py:485 | scripts/drive-cost.py `read_logs`: swallow every OSError (`except OSError: names = []`). This is the rejected alternative. | tests/acceptance/test_drive_cost.py:490 (run returns exit 0 where 1 is expected) |
| claim tests/acceptance/test_drive_cost.py:485 exits 1 with empty stdout and one stderr line | same break; the file case gives exit 0 and empty stderr | tests/acceptance/test_drive_cost.py:490 |
| tests/acceptance/test_drive_cost.py:493 | scripts/drive-cost.py `read_logs`: drop the `FileNotFoundError` branch (base behavior) | tests/acceptance/test_drive_cost.py:497 |
| tests/acceptance/test_drive_cost.py:497 | same break (exit 1, stderr non-empty) | tests/acceptance/test_drive_cost.py:497 |
| tests/acceptance/test_drive_cost.py:498 | scripts/drive-cost.py:334 passes line text changed | tests/acceptance/test_drive_cost.py:498 |
| tests/acceptance/test_drive_cost.py:499 | scripts/drive-cost.py:336 total line text changed | tests/acceptance/test_drive_cost.py:499 |

The breaks ran in the `mutate-eng-315` scratch, built with `checkout.sh scratch`. The Python tests need no install and `codegen` is unset, so no provisioning was run.
`tree-record.py` of the task checkout before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, which match. The scratch's `git diff --exit-code` was clean after the breaks.

## Codegen, build, lint
- Codegen and build are unset.
- Lint: `py_compile` of `scripts/*.py`, `tests/acceptance/*.py` and `bot/*.py` passed. `test_allow_coverage` and `test_load_budget` passed.
- I did not run the other lint parts, the shell `bash -n` loop, shellcheck and `migration-check.sh`. This change touches no shell script or migration.

## Invariant check
"Merging stays gated" is not touched.

## Other
- Unverified assumptions added: none.
- Defects fixed: none beyond the ticket.
- Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5
