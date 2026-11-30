# ENG-199 acceptance-test 9

Branch `eng-199-ticket-stage-file-overlap-depends-on`, reviewed tip `c07131d5`, new tip `168db43b0604bfcd2e8180d671ea8e4a5da87447`.

## Tests written

The implementer's `test_ticket_deps.py`, `test_hub_files_migration.py` and the allow-coverage and pass-driver tests already cover every ticket criterion. I added three tests to `tests/acceptance/test_ticket_deps.py` for what they left out:

- `test_a_second_run_on_the_same_ticket_adds_nothing`: running the script twice adds the row once; the second run prints nothing (idempotency).
- `test_a_row_that_already_depends_on_the_ticket_is_not_added`: a row whose `Depends on` reaches the ticket adds nothing (no cycle).
- `test_a_pr_cell_written_with_a_hash_is_looked_up_by_number`: a graph `pr` cell of `#7` calls `gh pr view 7` and adds the row.

## Run

The harness ran. All pass at `168db43b`:
- `test_ticket_deps.py`: 12 tests, OK.
- `test_hub_files_migration.py`: 6, OK.
- `test_ticket_lint*.py`: 35, OK.
- `test_allow*.py`: 25, OK.
- `test_pass_driver_migration.py`: 5, OK.

## Mutation checks

All ran in the `mutate-ENG-199` scratch (the test file copied in and committed there). I needed no dependency install, since the harness is stdlib Python, and ran no provisioning commands. Each break was reset with `git checkout -- <file>` and `git diff --exit-code` was clean.

- `scripts/ticket-deps.py:111`, dropped `lint.reaches(deps, mine, rid) or` (kept the reverse check only): `test_a_second_run_on_the_same_ticket_adds_nothing` failed at the `(outs[1].returncode, outs[1].stdout)` assertion (the line still printed). `test_a_row_already_reached_is_not_added_again` and the duplicate case of `test_none_is_replaced...` also failed.
- `scripts/ticket-deps.py:111`, dropped `or lint.reaches(deps, rid, mine)`: `test_a_row_that_already_depends_on_the_ticket_is_not_added` failed at `('ENG-1', 'ENG-9 depends on ENG-1...') != ('none', '')`.
- `scripts/ticket-deps.py:114`, dropped `.lstrip("#")` (the PR lookup uses the raw cell): `test_a_pr_cell_written_with_a_hash_is_looked_up_by_number` failed at `('none', []) != ('ENG-1', [...])`.
- I deleted one assertion I first wrote in the second-run test (a count of `ENG-1` in the header). No break could fail it independently of the stdout assertion.

tree-record.sh on the task checkout before the scratch: ` M tests/acceptance/test_ticket_deps.py`, hash `ad9ae7c7...`. After the scratch was removed: the same listing, hash `d9b3e586...`. The hashes differ only because I deleted that one assertion from the test file after the first record. No production file was edited in the task checkout, and the commit holds only the test file.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 168db43b0604bfcd2e8180d671ea8e4a5da87447
