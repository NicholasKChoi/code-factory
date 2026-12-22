# ENG-270 acceptance-test 7

Branch eng-270-retire-wrappers, tip reviewed 7112892; tip after my work c45d36e793351bf1ebdd75e3b86e9184a9e393cc.

## Tests written

New file `tests/acceptance/test_retired_wrappers.py` (the implementer's specs already cover the models, drive-loop, merge-message, pr, stale-body, run-pass; these cover the gaps):
- `test_neither_wrapper_file_exists_and_each_py_does`: `scripts/next.sh` and `design-ahead.sh` absent, both `.py` present (criterion 2).
- `test_script_cmd_runs_the_py_of_each`: `script_cmd("next")` and `script_cmd("design-ahead")` resolve to the `.py` path (criterion 2).
- `test_allow_lists_the_py_rule_of_each_and_no_sh_rule`: `allow --print` with all flags lists the `.py` rule for both and no `.sh` rule (criterion 2).

## Results

- New tests: 3/3 pass.
- Full suite in the task checkout (`bash scripts/test-parallel.sh` run from the checkout): 104/104 modules passed (run before I added my file; my file ran alone afterward, 3 tests OK). `test_allow_coverage.py` and `test_load_budget.py` OK. `bash -n`, `py_compile`, and `shellcheck -S warning` on scripts clean.
- The harness ran (unittest on fixture.py scratch repos). No `commands.acceptanceSetup` is set.
- Skipped tests: none reported by the runner as failures; the property tests that need `hypothesis` skip locally by the documented Tooling gaps condition in REPO.md (not provisionable here, runs in CI).

## Mutation checks

All in scratch `mutate-ENG-270` (provisioning: none needed beyond `checkout.sh scratch`; the test file was copied in and committed there). Each break reset with `git checkout -- <file>` / removal and `git diff --exit-code` clean.
- Add empty `scripts/next.sh`: `test_neither_wrapper...[next]` failed "True is not false"; allow test failed on the `.sh` rule list non-empty.
- Add empty `scripts/design-ahead.sh`: the same two tests failed for `[design-ahead]`.
- `scripts/allow.py:110` comment out the `.py` rule append: allow test failed with the `.py` rule not found (both names).
- `scripts/plugin.py:32` `RENAMES` maps `next` to `nextx`: `test_script_cmd_runs_the_py_of_each[next]` errored (script_cmd could not resolve) and the allow test failed on the missing `next.py` rule. Alternative substituted: a renamed target instead of the `.sh` fallback.
- Move `scripts/next.py` away: `test_neither_wrapper...[next]` failed "False is not true" on the `.py` presence check.
- Scratch removed. tree-record on the task checkout before and after: `?? tests/acceptance/test_retired_wrappers.py`, hash 178a86fbb27ac8464eec13c7e0dbdd9a122a8e7d, identical.

## Failures

None.

## Criteria not expressible

Criterion 7 (prompt text with no `next.sh`) is review-checked by design.

## Verdict
verdict: PASS
tip: c45d36e793351bf1ebdd75e3b86e9184a9e393cc
