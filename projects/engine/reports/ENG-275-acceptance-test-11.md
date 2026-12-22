# ENG-275 acceptance-test 11

Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-275-port-ci-wait, tip 196bb49fa73c1f2073d4bd3c99bacff43490a79e.

## Tests written

None. The diff's spec files already cover every ticket criterion through the real boundary (the script run as a subprocess against a fake `gh`):

- `test_ci_wait_model.py` with `models/ci-wait.json` pins the transitions on the sh and py impls, including the rework 1 rows for a gh exit of 124 with and without `--bound`.
- `test_ci_wait.py` pins the bucket and matching table, the config exit 5, usage errors, the 124 bound, the resolver-found `required-checks` stubs (`.py` and `.sh`, and none), the gh child gone after the bound, and the SIGTERM and SIGINT group-kill rows.
- `test_checks_evidence.py` pins the stubbed `ci-wait.py` call, both bound-line forms, and the `ci-wait.py exited <code>` line.
- `test_babysit.py` and `test_plugin_callers.py` pin the printed command and the run-pass handoff item.

I added no duplicate tests and changed no spec file, so I made no commit and no mutation breaks. The task checkout was never touched, and I created no scratch, so there is no `tree-record.py` output to compare.

## Run

Harness ran. I ran `commands.acceptance`'s runner from `tests/acceptance` through `run.sh`, over the modules for the touched component and its callers: `test_ci_wait`, `test_ci_wait_model`, `test_checks_evidence`, `test_modelcheck`, `test_babysit`, `test_plugin_callers`, `test_required_checks_end_to_end`, `test_automerge`, and `test_run_pass`. `commands.acceptanceSetup` is empty.

Result: Ran 354 tests in 260.6s, OK. Pass count: 354 of 354. The runner printed no skips, so the skipped list is empty. The only extra output was `ResourceWarning` lines from unclosed files in `test_checks_evidence.py`, which fail nothing.

## Failures

None.

## Criteria not expressible in this harness

The module docstring comparison against the base header is a read-only review item, as the ticket says.

## Verdict
verdict: PASS
tip: 196bb49fa73c1f2073d4bd3c99bacff43490a79e
