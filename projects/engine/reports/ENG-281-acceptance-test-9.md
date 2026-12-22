# ENG-281 acceptance-test report

Branch eng-281-port-push, tip 2b2e8c5 (task checkout, rework 1 end state).

## Tests written

None. The spec files the diff adds or edits already cover every criterion through the real boundary (`python3 scripts/push.py` run as a subprocess with `timeout` and `git` shims on PATH):

- `tests/acceptance/test_push_model.py` with `models/push.json`: 28 transitions, each run on the archived `push.sh` (`sh`) and on `push.py` (`py`). It covers exits 0, 1, 2, 124, 128 and 137, the retry and no-retry worlds, the hang and kill statuses, and the bad-argument inputs.
- `tests/acceptance/test_push.py`:
  - One push, no retry, and the rejection path.
  - The retry options and the unchanged origin URL.
  - The HTTPS-form tables, both accepted and rejected URLs.
  - The default and overridden timeout as the `timeout` shim logs it.
  - Bad timeout values, including the trailing newline, with no git call at all.
  - A missing checkout and no arguments.
  - The 137 hard kill and the hanging transport.
- `test_rebase.py`, which pushes through the real `rebase.sh` call line, passes unchanged.

Adding more would duplicate these.

## Run

I ran everything in one `run.sh` command (`commands.acceptanceSetup` is empty) in the task checkout.

| Spec file | Result |
|---|---|
| `test_push*.py` | 68 tests, OK |
| `test_rebase.py` | 38 tests, OK |
| `test_allow_coverage.py` | 20 tests, OK |
| `test_load_budget.py` | 8 tests, OK |
| `test_plugin_callers.py` | 3 tests, OK |

The harness ran. No test was skipped.

`grep push\.sh` over agents, commands, pipelines, references, docs, README.md, templates, scripts, bot, hooks, tests and CLAUDE.md finds only the model's `origin.path`. That is the archived-origin pointer, so the match is expected.

## Mutation checks

None were needed: I added no test, row, or assertion, and I changed no pre-existing one. I created no `mutate-<id>` scratch, so no `tree-record.sh` comparison applies. The implementer's rework mutation checks are in the review reports.

## Commit

I committed nothing. `commands.lint` was not run because I wrote no file. The tip is unchanged at 2b2e8c5.

## Failures

None.

## Criteria not expressible in this harness

None.

## Verdict
verdict: PASS
tip: 2b2e8c5
