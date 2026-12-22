# ENG-264 acceptance-test report 8

Branch `eng-264-model-checker`, tip `9c451cb4618902d72862d859212feb205b526182`. No commit made.

## Tests written

None. The diff already adds `tests/acceptance/test_modelcheck.py` (35 tests) and extends `tests/acceptance/test_fixture.py`. Together they cover every ticket criterion through the real boundary: `load_model` rules, stream matching, `ModelCase` generation, the history and live `.sh` resolution, the CI skip and fail, `Scratch.run` and `old_scripts`, the missing-model check, and `ci.yml`. I found no gap, so I wrote nothing that duplicates them.

## Run

The harness ran through `run.sh` from the task checkout. `commands.acceptanceSetup` is empty.

- `test_modelcheck.py`: 35 tests, OK.
- `test_model.py` (the chooser's tests): 11 tests, OK.
- `test_fixture.py`: 24 tests, OK.
- `test_ci_shard.py`: 8 tests, OK.
- Lint parts (`bash -n`, `py_compile`, allow-coverage, load-budget, `migration-check.sh`): OK. shellcheck was not run separately.
- Skipped tests: none seen.

## Mutation checks

No test, row or assertion was added by me, so none needs a break. As an independent spot-check I ran 4 breaks of `modelcheck.py` in the `mutate-eng-264` scratch. No provisioning was needed. Each break was reset with `git checkout -- <file>` plus `git diff --exit-code`.

| break | alternative substituted | failing check |
|---|---|---|
| `modelcheck.py:245` line-count check `!=` became `<` | extra lines allowed | `test_a_stream_that_differs_from_its_patterns_fails_the_transition` [extra line] and `test_lines_pair_with_patterns_in_order` [extra line] |
| `modelcheck.py:244` `re.escape(script)` removed | unescaped script name | `test_lines_pair_with_patterns_in_order` [script name escaped], [script dot is literal] |
| `modelcheck.py:283` the `CI=true` branch disabled | always skip | `test_a_commit_outside_history_skips_and_under_ci_fails` |
| `modelcheck.py:249` `re.search` became `re.match` | match at line start only | `test_lines_pair_with_patterns_in_order` [search not fullmatch] |

`tree-record.sh` of the task checkout before the scratch and after its removal: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so the two match. The status listing was empty both times.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 9c451cb4618902d72862d859212feb205b526182
