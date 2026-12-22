# ENG-269 acceptance-test report 13

Branch eng-269-port-code-repo, tip 958dc13ba5019398ec7c692f33fa6c8d3c256ac6.

## Tests written

None. The diff already adds or edits spec files that cover every criterion observable through the boundary, so I wrote nothing to avoid duplicating them:

- Criteria 1-3 (model, worktree vs main checkout, config wins, empty config falls back, whitespace kept, outside-repo exit 128 with empty stdout): `tests/acceptance/test_code_repo_model.py` with `models/code-repo.json`, and `tests/acceptance/test_code_repo.py`.
- Criterion 4 (`.sh` gone, `.py` exists): `test_code_repo_model.py:82`.
- Criterion 5 (shebang, docstring, no exec bit needed): `test_code_repo.py:78-87`.
- Criterion 6 (seven shell callers): the existing tests listed in the implementer report's "Caller coverage" table (`test_checkout`, `test_discovery`, `test_drive_loop`, `test_lock`, `test_locate`, `test_pull_main`, `test_upgrade_plan`). With the `.sh` absent they exercise each call line.
- Criterion 7 (plugin-updated): `test_drive_loop.PluginUpdateTest` `code-repo.py` row.
- Criterion 8 (reconcile message): `test_code_repo.py:109`.
- Criteria 9 and 10 are review-checked text. Criterion 11 is covered by the suite run below.

## Run

I ran the full acceptance suite with `python3 scripts/test-parallel.py -j 6` through `run.sh` in the task checkout. `commands.acceptanceSetup` is empty. Result: 121/121 modules passed in 288 s. This includes `test_code_repo`, `test_code_repo_model`, `test_allow_coverage`, `test_load_budget`, and the callers' tests.

I re-ran the seven touched components' modules verbosely (`test_code_repo`, `test_code_repo_model`, `test_upgrade_plan`, `test_lock`, `test_locate`, `test_pull_main`, `test_discovery`): 128 tests, OK. I committed nothing, so the tip is unchanged.

## Skipped tests

None in the verbose run. The `skip` lines in its output are test names (`PullMainSkipTest`, `test_skips_*`) that passed. I did not list skips for the other modules in the parallel run, which prints only per-module ok. The implementer's note says the property tests skip locally without `hypothesis`, and the bot tests skip without `discord.py`. REPO.md `acceptance` documents the first. Neither touches this ticket's criteria.

## Mutation checks

I added no tests, rows, or assertions, so there is nothing to break. The implementer's report records breaks for the spec files this diff adds or edits. The `mutate-<id>` scratch was not created. `tree-record.py` on the task checkout: status listing empty, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f. I ran no provisioning commands.

## Failures

None.

## Criteria not expressible in this harness

Criteria 9 and 10 (prompt and doc wording) are review-checked text, and the project rules forbid wording tests.

## Verdict
verdict: PASS
tip: 958dc13ba5019398ec7c692f33fa6c8d3c256ac6
