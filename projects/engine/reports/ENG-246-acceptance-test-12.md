# ENG-246 acceptance-test report

Branch eng-246-state-py-shared-state-reader, base tip fe039ca, new tip 2633aa09a09f8bd47e93a848b1b9939a4793fb34.

## Tests written

New file `tests/acceptance/test_next_state_reads.py` (criterion 7, which no existing test covered through `next.sh`):
- `test_a_missing_or_malformed_json_checkpoint_reads_as_empty`: a missing, malformed, empty, or truncated checkpoint gives the same output as the no-checkpoint baseline, exit 0.
- `test_a_checkpoint_that_is_json_but_not_an_object_fails`: rows `[]`, `3`, `null`, `"x"` exit 1 with empty stdout and `checkpoint.json is not a JSON object`.
- `test_a_graph_with_a_malformed_row_fails_naming_the_file`: a graph row with the wrong cell count exits 1 with `has 2 cells` and the full graph path.

The implementer's `test_state.py` (criteria 1-6), the `test_allow.py` additions (criteria 9, 10), and the `test_merge.py` refresh cases (criteria 8, 11) already cover the rest, so I wrote nothing for them.

## Run

The run was `commands.acceptanceSetup` (empty) and then, in one `run.sh` command in the task checkout, `python3 -m unittest test_state test_allow test_next test_merge test_allow_coverage` from `tests/acceptance`. 140 tests ran and passed with no skips. The 3 new tests also passed. `test_load_budget` and `test_allow_coverage` passed, and the lint pieces (`bash -n`, `py_compile`) passed. The harness ran.

Skipped tests: none.

## Mutation checks

The checks ran in scratch `mutate-eng-246`. No provisioning commands were needed (stdlib only; `commands.codegen` is empty). The scratch held the new test file as a commit. `tree-record.sh` on the task checkout gave `?? tests/acceptance/test_next_state_reads.py` with hash `575efcc347118d90de8fa3b382352b94cfc7f99b` before the scratch and the same output after it. The two match. The scratch is removed.

- `scripts/next.py:316` (`except statefile.StateError`): changed to raise `Failure`. The "malformed", "empty file", and "truncated" rows each failed on `(1, '') != (0, ...)`. Reset, `git diff --exit-code` clean.
- `scripts/state.py:77` (the `FileNotFoundError` branch of `checkpoint`): changed to raise `NotAnObject`. The missing-file baseline `pick` assertion failed (the "missing" claim). Reset.
- `scripts/state.py:80`: the check `not isinstance(data, dict)` changed to `isinstance(data, list)`. The `3`, `null`, and `"x"` rows each failed. Reset.
- `scripts/state.py:80`: changed to `not isinstance(data, (dict, list))`. The `[]` row failed. Reset.
- `scripts/state.py:63` (`where=path`): changed to the bare name `TASK-GRAPH.md`. The `assertIn(graph, stderr)` check failed. Reset.
- `scripts/state.py:63`: a working alternative that swallows `TableError` and returns no rows. The `(1, '')` assertion failed. Reset.

Every added test and row matches a break that failed it on its own check. No choice-naming test is among them, so no rejected-alternative break was needed.

## Failures

None.

## Criteria not expressible

None. Atomicity under a crash is not observable (the ticket's stated assumption).

## Verdict
verdict: PASS
tip: 2633aa09a09f8bd47e93a848b1b9939a4793fb34
