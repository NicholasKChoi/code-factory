# ENG-300 acceptance-test report

Branch eng-300-port-simplify-proof, tested at bb87e5f, tip after my work 72c6dc6132a5669e8bb2db2a110deb3dc866b934.

## Tests written

- `tests/acceptance/test_simplify_proof.py::test_with_several_missing_members_the_range_starts_at_the_lowest_and_reruns_each_missing`: with a, c missing and b proved, the output is `missing a`, `missing c`, `rerun a`, `rebase b`, `rerun c`, `verdict relaunch`. It pins that the range starts at the lowest missing member and that every missing member is `rerun`. The existing case has one missing member, so a mutation that started the range at the highest one survived it.

The diff's own spec files (`test_simplify_proof.py`, `test_simplify_proof_model.py`) already cover the rest of the criteria. I did not duplicate them.

## Run (harness ran, `commands.acceptance` discover, one module per call)

- test_simplify_proof.py: 17 tests, OK, including my new test.
- test_simplify_proof_model.py: 63 tests, OK.
- test_gate.py: 21 tests, OK.
- test_allow_coverage.py: 20 tests, OK.
- test_load_budget.py: 8 tests, OK.

## Skipped tests

None. Each run reported OK with no skips.

## Mutation checks

All breaks ran in the `mutate-ENG-300` scratch, never in the task checkout. Each file was reset after its break (`git diff --exit-code` clean). The scratch needed no provisioning beyond the checkout, because the tests use only the stdlib. No setup is configured.

| Break (`scripts/simplify-proof.py`) | Failing check |
|---|---|
| `verified` returns True for a `commit` proof without the ancestor check (`return done.returncode == 0` -> `return True`) | `test_sha_on_another_branch_counts_as_missing`, `test_sha_proof_cases` |
| `rerun` and `rebase` swapped | `test_content_free_value_is_no_proof_line` and 13 other cases |
| relaunch `return 4` -> `return 3` | `test_content_free_value_is_no_proof_line` and 11 other cases |
| the `no-change` check for `/simplify` -> `return True` | `test_no_change_without_the_skill_name_is_missing` |
| usage line says `simplify-proof.sh` | `test_bad_arguments_are_error` (5 cases) |
| docstring reworded (`Any verified line` -> `Any line`) | `test_docstring_is_the_archived_sh_header_with_the_name_changed` |
| `print("verdict pass")` dropped | `test_py_all_proved_first` and 3 other model cases |
| `fail()` `sys.exit(2)` -> `sys.exit(1)` | `test_bad_arguments_are_error` (4 cases, for example `[trim mark]` and `[checkout]`) |
| duplicate branch check removed (`or branch in seen`) | `test_bad_arguments_are_error [duplicate branch]` |
| range starts at `missing[-1]` instead of `missing[0]`, the rejected alternative: highest missing member | Survived the pre-existing tests. My new test fails it. |

Each failure is on the item's own assertion, not a setup error. Rework 1's per-transition model mutation rows (`gap-top-relaunch`, `stray-relaunch`, `no-arguments`, and others) are in the implementer's report 5, which I did not re-run.

Tree record of the task checkout, before the scratch and after its removal: both `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with an empty status listing. They match. The record came before my commit, and the tree was clean both times.

## Lint

`python3 -m py_compile` on the edited test passed. `test_allow_coverage.py` and `test_load_budget.py` passed (see Run).

## Criteria not expressible

None.

## Verdict

verdict: PASS
tip: 72c6dc6132a5669e8bb2db2a110deb3dc866b934
