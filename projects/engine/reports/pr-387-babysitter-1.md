# PR #387 babysitter tick 1 (ENG-304, port pull-main.sh to pull-main.py)

Head: f27bb3e352168b48c27902a85d3556e09ec5a933 (unchanged). PR is OPEN and still a draft.

## Failure

- Job: acceptance (4), run 51243207520, job 158284403886. `check` and acceptance (1, 2, 3, 5, 6) passed.
- Test: `test_stale_body_port.ShippedScriptTest.test_script_cmd_resolves_stale_body_to_the_python_script`
  (`tests/acceptance/test_stale_body_port.py`, line 17).
- Error: `FileNotFoundError: stale-body`, raised at `/tmp/cf-acceptance-8krh3ujv/plugin/scripts/plugin.py`
  line 49 in `script_cmd`. The test got a `plugin` module from another test's scratch copy, not the
  repo's `scripts/plugin.py`.
- Run totals: 668 tests, 1 error, 0 failures.

## Comparison with #388

Same signature and mechanism. Test `test_stale_body_port` resolves `plugin` from a scratch copy that an
earlier module in the same shard left in `sys.modules`. The modules that load `plugin` from a scratch copy
include `test_agent_phase.py`, `test_drive_end.py` (which pops `sys.modules["plugin"]` before its own copy,
but not for every path) and others.

Why it shows up on this PR: `scripts/ci-shard.py` assigns shards by sorted position in
`tests/acceptance/test_*.py`. This PR adds `test_pull_main.py` and `test_pull_main_model.py`, which shifts
the modules in shard 4 (index 3 of 6). On `origin/main`, shard 4 has no `test_stale_body_port`. On the PR head
it has `test_stale_body_port`, `test_push`, `test_question_bot_service`, `test_rebases`,
`test_required_checks_model`, `test_runlog`, `test_take_request`, `test_ticket_lint_invariants`, and
`test_upgrade_plan`, in sorted order. The order is fixed, so the same module sequence runs on every CI attempt.

The PR's own changes (`scripts/pull-main.py`, `scripts/pull-main.sh`, `commands/manage.md`,
`commands/upgrade.md`, `tests/acceptance/test_pull_main*.py`, `tests/acceptance/models/pull-main.json`,
`tests/acceptance/test_allow_coverage.py`) do not touch `plugin`, `sys.modules`, or `test_stale_body_port`.

## Classification

- Not caused by the diff: the failure is test isolation in a pre-existing test, exposed by the shard
  reshuffle that the new test files cause.
- Not a flake: the module order is fixed, so a rerun reproduces the same failure. Rerunning would not help.
- Mechanical fix: no. The fix means editing test code, for example clearing `sys.modules["plugin"]` before the
  import in `test_stale_body_port.py`, or in the module that leaves the stale copy. That is a logic change, so
  it is an escalation.

No rerun, no commit, no push. Tally unchanged at `{}`. No scratch checkout was made.

## Suggested follow-up

Make `test_stale_body_port.py` (and any module that imports the repo `plugin` by name) pop
`sys.modules["plugin"]` before importing and restore it afterward, the way `test_drive_end.py` line 145 does.
Once that is on `main`, rebase or rerun #387 and #388. The same fix clears both PRs.

## Verdict
verdict: ESCALATE
head: f27bb3e352168b48c27902a85d3556e09ec5a933
tally: {}
scope: unscoped
reason: acceptance (4) FileNotFoundError from test_stale_body_port picking up a scratch-copy `plugin` module cached in sys.modules by an earlier module in the shard; same as #388, exposed by shard reshuffle from the new test_pull_main files, not caused by the pull-main diff; the fix is a test-isolation edit, so it is not mechanical and a rerun would hit the same fixed order.
