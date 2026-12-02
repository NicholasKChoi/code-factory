# ENG-210 acceptance-test report

Tip tested: 241dbd6fbf8a917e719af1ba90bd706c89444343 (task checkout, clean status, no commit made).

## Tests written

None. The implementer's spec files already cover every criterion observable through the boundary:
`tests/acceptance/test_init_state.py` (new `.gitignore` content; `git check-ignore` on scratch dirs at root and
under `projects/<slug>/`, and not on scratch-named files) and
`tests/acceptance/test_state_scratch_ignore_migration.py` (owner lines kept, idempotent second run, missing
trailing newline, missing `.gitignore`, non-git dir, tracked scratch untracked but kept on disk, ticket file
stays tracked, state dir nested in another repo, usage exit 2, headers). Criterion 6
(`scripts/migration-check.sh`) was run and exited 0. Criterion 7 (common.md prose) is review-checked.

## Run

One `run.sh` command per group (no `acceptanceSetup` set), harness ran:
- `test_init_state.py`: 6 tests OK.
- `test_state_scratch_ignore_migration.py`: 6 tests OK.
- `test_hub_files_migration.py` (style sibling, existing): 6 tests OK.
- `migration-check.sh`: exit 0.

## Skipped tests

None.

## Mutation checks

No test, row, or assertion was added by this gate, so there is nothing of mine to break. The implementer's
record (reports/ENG-210-implementer-7.md) maps a break to every item at the same content hash
(`at 241dbd6... 7f84e075d8bfa054`), and I judged the specs against their claims by reading them. No scratch
was created and the task checkout was not edited.

## Failures

None.

## Criteria not expressible in this harness

Criterion 7 (common.md prose) is review-checked, as the ticket states.

## Verdict
verdict: PASS
tip: 241dbd6fbf8a917e719af1ba90bd706c89444343
