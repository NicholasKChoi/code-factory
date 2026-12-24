# ENG-284 acceptance-test report 7

Branch eng-284-port-rebase, tip b822cf6d9026ce26bc83bd337f89e3a289ba60d7. Checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-284-port-rebase`, clean.

## Tests written

None. The diff already adds `tests/acceptance/test_rebase_model.py`, `tests/acceptance/models/rebase.json`, and the edited `tests/acceptance/test_rebase.py`, `tests/acceptance/test_rebases.py`, and `tests/acceptance/test_allow_coverage.py`. Between them they cover every ticket criterion that is observable through the CLI boundary. That includes:

- the docstring comparison against the base header, read from `old_scripts` (`test_rebase.py:896`);
- both `head of <child> not recorded` forms in `test_rebases.py`;
- the signal, callee-name, exception, and unexpected-git-status cases.

I did not add or change any test, row, or assertion, so no mutation checks were required. No commit was made, and the tip is unchanged.

## Run

I ran these through `run-command.py` in the task checkout. `commands.acceptanceSetup` is empty, so no setup was needed.

| Command | Result |
|---|---|
| `python3 -m unittest discover -s tests/acceptance -p 'test_rebase*.py'` | 191 tests, OK (about 101 s) |
| `test_allow_coverage.py` | 20 tests, OK |
| `test_load_budget.py` | 8 tests, OK |
| `python3 -m py_compile scripts/rebase.py` | OK |

The harness ran. The unittest output showed no skipped tests.

I did not run the full suite or `commands.lint`. Both are out of scope for me and left to the suite gate.

## Failures

None.

## Criteria I could not express

None.

## Verdict
verdict: PASS
tip: b822cf6d9026ce26bc83bd337f89e3a289ba60d7
