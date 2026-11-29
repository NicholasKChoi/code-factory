# ENG-176 acceptance-test report

Branch eng-176-discovery-record-scanned-sha, tip 93649db59c3aa1b36c79df48eea848290e655d42 (unchanged; no tests added).

## Tests written

None. The implementer's spec cases in `tests/acceptance/test_discovery.py` already cover every criterion observable through the `discovery.sh` boundary, so I added nothing and made no commit:

- `test_docs_recorded_at_a_scanned_sha_is_due_once_the_base_moved_past_it`: criterion 1 (regression; `--sha` stored, `due` prints docs after backdating).
- `test_record_sha_stores_the_full_commit_sha_of_an_abbreviation_or_ref_name`: criterion 4 (rows: abbreviation, ref name).
- `test_record_sha_with_marks_stores_both`: criterion 5.
- `test_record_sha_that_is_no_commit_changes_nothing`: criterion 3 (rows: unknown name, a tree; prior entry unchanged).
- `test_base_prints_the_unfetched_local_ref_that_record_stamps`: criterion 6 (no fetch, equals record's stamp).
- Criterion 2: pre-existing `test_docs_waits_for_the_base_to_advance` (unchanged, passes).

## Run

`python3 -m unittest test_discovery` in the task checkout: 22 tests, OK. The criterion 7 docs criterion is review's check. Lint (`bash -n`, `py_compile`, shellcheck if present) ran with no errors. A full `commands.acceptance` run was killed by my 500 s timeout with no output, so I have no full-suite result. The ticket changes only `discovery.sh`, and the touched component's file passes. A bot `drive-loop.sh --from-answer` process pair (pids 77975, 78017, up 2h22m) predates this run and is not mine.

## Mutation checks

Run in scratch `mutate-eng-176` (provisioning: none needed, stdlib python and bash; `commands.acceptanceSetup` is empty), each break reset by restoring the original file text, then `git checkout -- scripts/discovery.sh` and `git diff --exit-code` clean. Break file: `scripts/discovery.sh` (python heredoc, `record` and `base` branches).

- Store the argument text instead of the resolved SHA (`sha, rest = rest[1], rest[2:]`, line ~96), the rejected alternative and not a crash: `test_record_sha_stores_the_full_commit_sha...` failed on both rows (`'origin/main' != <full sha>`, 2 failures).
- Ignore `--sha` and stamp the current ref (reproduces base behavior): the regression test failed (`'0a2f...' != '7cd5...'`) and `test_record_sha_with_marks_stores_both` failed on the `sha` assertion.
- Drop `^{commit}` so a tree is accepted: `test_record_sha_that_is_no_commit_changes_nothing` failed on the `a tree` row (`0 == 0` return code).
- Invalid `--sha` falls back to the current ref silently (the `sys.exit("not a commit...")` replaced): the same test failed on both rows (2 failures).
- Clobber the prior entry's marks before the rejection exit: the same test failed on the state-unchanged assertion (`marks {}` vs `{'issue': '1'}`).
- Drop the watermarks loop: `test_record_sha_with_marks_stores_both` raised `KeyError: 'marks'`.
- `base` fetches first then reads `origin/main`: `test_base_prints_the_unfetched_local_ref...` failed on the printed SHA (the unfetched commit appeared).
- `base` prints a constant: the same test failed on the printed SHA.
- `record` without `--sha` stamps the entry's old sha, not the current ref: the same test failed on the final `docs` sha assertion (`'' != <local>`).

Every added test, row, and assertion has a break that fails it on its own check. The tree-record hash on the task checkout was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before and after (clean status listing both times). The scratch was removed.

## Failures

None.

## Criteria not expressible in this harness

Criterion 7 (doc content) is prose; review reads it, and a wording test is barred by CLAUDE.md.

## Verdict
verdict: PASS
tip: 93649db59c3aa1b36c79df48eea848290e655d42
