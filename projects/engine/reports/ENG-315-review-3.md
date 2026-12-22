# ENG-315 review 3

Tip reviewed: b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5 (base main). Full review (no earlier review report exists for this ticket).

## Blocking findings
None.

## Acceptance criteria
1. Missing `reports/`: exit 0, empty stderr, zero report. Pass. `test_missing_reports_dir_prints_zero_report` (test_drive_cost.py:493) asserts it, and the implementer recorded it failing at the base at line 497.
2. `reports` is a file still exits 1 with one stderr line and empty stdout. Pass. `read_logs` catches only `FileNotFoundError`, and `test_reports_that_is_a_file_exits_1` (line 485) fails under the swallow-all-OSError break (recorded).
3. Other tests keep their assertions. Pass. The diff touches only the split test; the file subcase moved unchanged, and the ticket's Scope allows the split.
4. Header Exits paragraph states a missing `reports` gives the zero report. Pass. The text matches `read_logs` (FileNotFoundError gives `names = []`, other OSError gives Fail(1)).
5. No INVARIANTS regressions. Pass. "Merging stays gated" (scripts/**) is untouched; the change adds no gh calls.
6. Regression test fails at the base and passes with the fix. Pass. The base failure is recorded at line 497, and the test run at the tip is OK (27 tests).

## Invariants
"Merging stays gated" holds.

## Mutation record
`mutation-items.sh check . origin/main <implementer-2 report>` exited 0 with no output. The record has item and claim rows, the file-case break is the rejected alternative, and the base-behavior break is recorded. The hash is current.

## Linter
`py_compile` of the changed files passes. `test_load_budget.py` passes, and the drive-cost suite passes. I did not run the full `commands.lint`; it has no shell changes to check.

## Bot
REPO.md has no `reviewBot` block, so the section was skipped.

## Conventions and correctness
`except FileNotFoundError` before `except OSError` is ordered correctly. The tests follow the file's `Project` and `line_with` helpers. The new test and its shape match the neighbouring tests. No shipped-artifact hygiene issues (no ticket ids in code or comments).

## Non-blocking notes
None.

## Coverage
Reviewed scripts/drive-cost.py and tests/acceptance/test_drive_cost.py. The REPO.md review checklist section was not read in depth; the change touches nothing it targets. No UI.

## Verdict
verdict: APPROVE
tip: b5b82a9d3a02d4d41ea0fe21a7eb3ca2bec24bc5
