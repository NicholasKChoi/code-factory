# ENG-101 acceptance-test 6

Verdict: PASS. Branch eng-101-control-py-status, new tip bdc4aed4f58351354f99d89245c043e08a0a8156 (was 4e83188).

## Coverage review
The existing StatusTest specs already cover the ticket criteria: task order and zero counts, Ready, Manager (none, interactive, drive), Board counts/blocks/cap/100-char cut, Last drive cases, trim counts and 1900 cap, section failures (graph, board, lock.sh status vs drive exit 1), read-only hashes with and without held lock, symlink heading, repeat identity, missing dir, extra argument.

## Test written
- `tests/acceptance/test_control.py` `StatusTest.test_status_rejects_a_file_and_a_dir_without_a_task_graph`: status with a file and with a dir lacking TASK-GRAPH.md exit 2 with `not a project dir: <path>` and no stdout (the remaining gap in the criterion; status was only tested with a missing dir).

## Run
- Harness ran: `python3 -m unittest discover -s tests/acceptance` before my test: 509 tests OK. After: test_control.py 34 tests OK.
- Lint: py_compile on both files OK.

## Mutation checks (control.py:303, each undone with git checkout; git diff --exit-code on scripts/ clean)
- Replaced the TASK-GRAPH.md isfile check with `os.path.isdir(project)`: row "no TASK-GRAPH.md" failed (`0 != 2`).
- Replaced the check with `if False`: both rows "a file" and "no TASK-GRAPH.md" failed (`0 != 2`).
- Assertions on stderr text and empty stdout were not separately broken; they sit on the same path as the exit-code assertion.

## Failures
None.

## Not expressible
None.
