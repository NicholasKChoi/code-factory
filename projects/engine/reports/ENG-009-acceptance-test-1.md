# ENG-009 acceptance-test 1

Verdict: PASS. Tip tested 33d756d; new tip cd89ba8 (one added row, committed to eng-009-drive-log-cost-totals).

## Run
`python3 -m unittest discover -s tests/acceptance`: 28 tests OK (before and after the added row). Lint OK.

## Coverage of test_drive_loop.py (one test, `test_cost_totals`, table walked with subTest)
- running total sums passes, 0.1+0.2 prints 0.3 (second line = sum)
- sub-cent 0.0123 not shown as 0
- boolean, null, absent, string cost add nothing; loop does not crash
- retried no-result pass keeps the sum; retried failed passes count
- failed-pass stop: exit 1, stop line, total line before `ended`
- pass-cap stop: stop line, total line
- Added by me: "total is rounded to 4 decimal places" (0.123456 then 0.000049 -> 0.1235). The existing rows did not pin the quantize step.

Not covered (per ticket): usage-limit wait path. Doc criteria (usage header, manage.md, guide.md) are not expressible through the script boundary; not tested.

## Mutation checks (all undone, `git diff --exit-code` clean)
- `scripts/drive-loop.sh` add_cost `total += ...` -> `total = ...`: failed on per-pass totals lists (running, retry, failed-stop, cap rows).
- Remove `isinstance(cost, bool)` check: test failed, but via a loop crash (decimal ConversionSyntax; log path empty -> FileNotFoundError in the helper), not the total assertion. Still fails; weaker signal.
- Remove `quantize` (before my row): test still passed, so the rounding was unpinned. After adding the row: fails on `['0.123456', '0.123505'] != ['0.1235', '0.1235']`.
- Delete `total cost:` line: fails in final_total assertion.
- Reset total each pass (`add_cost 0 ...`): fails on per-pass totals.

## Failures
None.

## Notes
Loop control, exit codes, and retry behavior observed unchanged in the failed-pass and cap rows.
