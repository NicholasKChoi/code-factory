# ENG-315 acceptance-test 4

## Tests written
None. The implementer's spec file `tests/acceptance/test_drive_cost.py` already covers every criterion observable through the CLI:
- `test_missing_reports_dir_prints_zero_report`: no `reports/` gives exit 0, empty stderr, zero report.
- `test_reports_that_is_a_file_exits_1`: a `reports` file gives exit 1, one stderr line, empty stdout.
- Other drive-cost tests are unchanged. The header prose criterion is review-checked.

No commit made. Tip: b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5.

## Run
`python3 -m unittest discover -s tests/acceptance -p test_drive_cost.py` through run.sh in the task checkout: 27 tests, OK, 0 skipped. `commands.acceptanceSetup` is empty. The harness ran.

## Mutation checks
Run in scratch `mutate-ENG-315` (created with checkout.sh scratch, no dependencies to provision; scripts run with system python3).
- `scripts/drive-cost.py:115` (`except FileNotFoundError` clause removed, the base behavior) against `test_missing_reports_dir_prints_zero_report`. It failed on `(1, 'drive-cost.py: cannot list ...') != (0, '')`. The scratch file was reset (`git checkout`, `git diff --exit-code` clean).
- `scripts/drive-cost.py:115` (the rejected alternative: `except OSError: names = []`, swallowing every listing error, written as a working implementation) against `test_reports_that_is_a_file_exits_1`. It failed on `(0, '# Drive cost...') != (1, '')`. The scratch file was reset.
- The stdout assertions (`passes 0, sessions 0, ...` and `total $0.0000`) rest on the report rendering and are covered by the 27-test run; the exit and stderr tuple is the check the breaks failed.

`tree-record.py` on the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). The scratch was removed. `tree-record.py` is the only provisioning-adjacent command run.

## Failures
None.

## Criteria not expressible
None. The header prose criterion is review-checked, not testable.

## Verdict
verdict: PASS
tip: b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5
