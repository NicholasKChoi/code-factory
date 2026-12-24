# ENG-283 acceptance-test 7

Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-283-port-checkout, tip 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c, clean tree.

## Tests written

None. The diff already adds or edits the specs for every criterion: `test_checkout.py` (SignalTest for SIGTERM on task and scratch create, clone and fetch, nested name; callee-form test; MoveTest for an empty dir at the target), `test_checkout_model.py` (origin.commit property test), `test_gate.py`, `test_rebase.py`, `test_rebases.py`, `test_run_pass.py`, `test_allow.py`, and `test_task_clones_migration.py`. Writing more would duplicate them (Load item 4).

## Run

`python3 scripts/test-parallel.py -j 6` through `run-command.py` in the task checkout: 154/154 modules passed in 464s. This includes `test_checkout`, `test_checkout_model`, `test_load_budget`, and `test_allow_coverage`. The harness ran. No skipped tests were observed in the tail output I read (the setup is empty).

## Skipped tests

None observed.

## Mutation checks

None. I added no tests, rows, or assertions, and I left pre-existing ones untouched. No `mutate-<id>` scratch was created and the task checkout was not edited. The implementer's mutation record is the review's to check.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 831f116b7c2d35cbfddbe8d79f1ea82eb99ec10c
