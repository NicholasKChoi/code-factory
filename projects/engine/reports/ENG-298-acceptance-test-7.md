# ENG-298 acceptance-test report

Branch eng-298-port-test-parallel, tip ba692edb83ae5fd9e29bbc960575a9daeed7c435.

## Tests written

None. The diff already adds `tests/acceptance/test_test_parallel.py` and `tests/acceptance/test_test_parallel_model.py`. Together they cover every criterion observable through the script boundary:
- bad `-j` values, an unknown option and a missing module (before any module runs)
- default and named module order
- the `-j` concurrency cap in both directions
- the cwd and PYTHONPATH of each module
- failed-log order and the summary line
- removal of the log dir after passing and failing runs
- the model run on both the archived `.sh` and the live `.py`

The last rework changed only the three `-j` message rows, and those rows now assert `test-parallel.py`. I added no tests, so there are no new items to mutation-check and I ran no mutation scratch.

## Run

Command, run through `run.sh` in the task checkout (`acceptanceSetup` is empty):
`PYTHONPATH=tests/acceptance python3 -m unittest -v test_test_parallel test_test_parallel_model`

Result: 73 tests ran, all OK, 0 failures, 0 skipped. The harness ran. No commit was made, because I added no files.

## Skipped tests

None.

## Failures

None.

## Criteria not expressible in this harness

The CLAUDE.md wording, the docstring equality, `py_compile` and the search result are read by review. The lint, allow-coverage and load-budget commands were not run in this gate.

## Verdict
verdict: PASS
tip: ba692edb83ae5fd9e29bbc960575a9daeed7c435
