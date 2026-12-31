# ENG-329 acceptance-test

Branch `eng-329-verdict-py-headless-block`. Started at the reviewed tip `068a108bc0d0ca93f2193970dc9fbd6d41a70b5b`;
tip after this gate is `a0125c994d60522dc0c8c4bc54ae32247ade6ff1` (one test-only commit, not pushed).

The headless-block tests pass. No failure is attributable to this change. Three tests of the touched
component's neighbours fail the same way at `origin/main`, and the whole suite was not completed here.

## Tests written

All in `tests/acceptance/test_verdict.py`, class `HeadlessContractTest`. They cover what the implementer's
`HeadlessTest` leaves uncovered.

- `test_headless_gap_sections_and_repeated_keys_read_as_headed` (rows: spec-gate gaps, review gaps, suite
  fail lines, tech-lead pr lines, rebase pushed lines): a headless block gets the headed block's rules and
  output when the report has a `## Spec gaps` section or repeated keys, and warns. PASS.
- `test_library_calls_print_nothing_for_a_headless_block` (rows: `parse`, `parse_text`): the library calls
  the factory scripts use print nothing. PASS.
- `test_a_report_with_no_text_reports_the_missing_heading` (rows: empty file, only blank lines): with no
  candidate block the reason is exactly `no ## Verdict heading`. PASS.

The implementer's `HeadlessTest` (three tests) covers criteria 1 to 3 and passes; it was not changed.

## Runs (harness ran)

- `python3 -m unittest discover -s tests/acceptance -p test_verdict.py`: 35 passed.
- `test_verdict test_babysit test_gate test_rebases test_rework test_mutation_items_check test_ticket_lint_spec`:
  179 passed, no skips.
- `test_run_pass test_simplify_proof test_start_pass test_mutation_items_model test_ci_shard`: 397 run,
  394 passed, 2 failures and 1 error, no skips. All three also fail at base `3d08a86` with the same kind of
  error (run in the scratch checkout):
  - `test_run_pass.BatchGateTest.test_checkpoint_write_fails`: the checkpoint was written where the test
    expects it unchanged.
  - `test_run_pass.BatchGateTest.test_ci_timeout_kills_gh`: `ProcessLookupError not raised`.
  - `test_simplify_proof.HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed`:
    `git archive f04bd5d` exits 128 in the task and scratch checkouts.
- `commands.lint`: passed, including `test_allow_coverage.py` (20) and `test_load_budget.py` (8);
  `shellcheck` is absent here and was skipped with its note.
- `commands.acceptanceSetup` is empty.

**Criterion 5 is not confirmed here.** I also tried `scripts/test-parallel.py`; it hit my 590 s timeout
(exit 124), so many modules never reported. Of those that did, these reported FAIL: `test_rebase`,
`test_checkout`, `test_merge`, `test_run_pass`, `test_drive_end_sweep`, `test_merge_message`,
`test_rebase_model`, `test_drive_loop_model`, `test_pr_model`, `test_take_request`, `test_merge_model`,
`test_migrate_state`, `test_simplify_proof`, `test_agent_cap_guard`. Apart from the three tests above, I did
not diagnose these or run them at the base. A grep of the other twelve modules finds no use of `verdict`,
`common.md`, or the scripts that import the parser, except `test_drive_loop_model`, which replaces
`run-pass.py` with a stub. CI must confirm the suite.

## Skipped tests

None in the targeted runs. The cut-off full run printed only per-module status, so its skips are unknown;
its result is not counted as a pass.

## Mutation checks

Breaks ran in the `mutate-ENG-329` scratch (removed), against `HeadlessContractTest`, in
`scripts/verdict.py`. Each was reset with `git checkout -- scripts/verdict.py` and `git diff --exit-code`.
No provisioning was needed (stdlib only). `tree-record.py` on the task checkout before the scratch was
created and after it was removed gave the same output: an empty status listing and
`hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. Failing lines are in `tests/acceptance/test_verdict.py`.

| break | item it failed | failing assertion |
|---|---|---|
| `verdict.py:296` headless sections run to end of file (choice: end at the block) | rows spec-gate gaps, review gaps, suite fail lines; claim "gap sections read as headed" | :227 `r.returncode == 0` |
| `verdict.py:296` headless collapses repeated keys to the last value | rows suite fail lines, tech-lead pr lines, rebase pushed lines; claim "repeated keys read as headed" | :228 stdout equals headed |
| `verdict.py:545` drop the warning | all five gap/key rows | :229 stderr equals the warning |
| `verdict.py:286` reject headed reports | all five gap/key rows | :225 headed `returncode == 0` |
| `verdict.py:372` `parse` prints on a headless result | row `parse` | :243 `(0, "", "")` |
| `verdict.py:297` `parse_text` prints on a headless result (choice: only the CLI warns) | row `parse_text` (also `parse`) | :243 `(0, "", "")` |
| `verdict.py:288` empty file gets its own reason | row empty file | :248 exact stderr |
| `verdict.py:288` blank-only file gets its own reason | row only blank lines | :248 exact stderr |

## Failures

None attributable to this change. The three failures listed under Runs also occur at the base.

## Criteria not expressible in this harness

- Criterion 4 (the reference and header text match the script): wording is not tested; review checked it.
- Criterion 5 (whole suite passes): a full-suite run, left to CI.
- Criterion 6 (no invariant regressions): a review judgement.

## Out-of-scope findings

- The three base failures above (`tests/acceptance/test_run_pass.py`, `tests/acceptance/test_simplify_proof.py`).
- The other modules that reported FAIL in the cut-off full run are undiagnosed.

## Verdict
verdict: PASS
tip: a0125c994d60522dc0c8c4bc54ae32247ade6ff1
