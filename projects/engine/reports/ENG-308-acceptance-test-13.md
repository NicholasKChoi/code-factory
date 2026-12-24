# ENG-308 acceptance-test report

Tip: fa88391e24ad184d22dcd7318393008f8bf8dd91 (no commit from me).

## Tests written

None. The diff already adds `tests/acceptance/test_ci_lint.py`, which covers every observable criterion: no `scripts/*.sh` path, `bash -n` and `shellcheck` over `migrations/*.sh`, each `py_compile` target, both prompt tests, `migration-check.py` run once, and every glob matching a file. I added nothing, so nothing was duplicated.

## Run

The harness ran (`commands.acceptanceSetup` is empty), through `run-command.py`:

- `test_ci_lint.py`: 8 tests, OK.
- `test_ci_shard.py`: 8 tests, OK.
- `test_migration_check.py`: 17 tests, OK.
- `test_allow_coverage.py`: 8 tests, OK.
- `test_load_budget.py`: 20 tests, OK.
- `py_compile` of `test_ci_lint.py`: OK. I did not run the full `commands.lint`.

Skipped tests: none.

## Mutation checks

All checks ran in the `mutate-ENG-308` scratch. The scratch needed no provisioning beyond the checkout, since the tests are stdlib only. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`.

`tree-record.py` on the task checkout, before and after, gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing both times. The two outputs match.

| Break | Item it was run against | Failed assertion |
|---|---|---|
| `ci.yml`: add the step `bash scripts/drive-loop.sh --help` | no command names a `scripts/*.sh` path (whole check job) | `Lists differ: ['bash scripts/drive-loop.sh --help'] != []` |
| `ci.yml:25`: delete the `bash -n` line | `bash -n` over `migrations/*.sh` (subTest) | `[] is not true` |
| `ci.yml:25`: `migrations/*.sh` becomes `migrations/*.md` in the `bash -n` loop | same row, with a working wrong glob substituted | `[] is not true` |
| `ci.yml:26`: delete the `shellcheck` line | `shellcheck` over `migrations/*.sh` (subTest) | `[] is not true` |
| `ci.yml:24`: remove `bot/*.py` | `py_compile` row `bot/*.py` | `[] is not true` |
| `ci.yml:24`: remove `scripts/*.py` | `py_compile` row `scripts/*.py` | `[] is not true` |
| `ci.yml:24`: remove `tests/acceptance/*.py` | `py_compile` row `tests/acceptance/*.py` | `[] is not true` |
| `ci.yml:24`: remove `migrations/*.py` | `py_compile` row `migrations/*.py` | `[] is not true` |
| `ci.yml:27`: delete the `test_allow_coverage.py` line | prompt-test row `test_allow_coverage.py` | `[] is not true` |
| `ci.yml:28`: delete the `test_load_budget.py` line | prompt-test row `test_load_budget.py` | `[] is not true` |
| `ci.yml:27`: run `tests/acceptance/test_allow_coverage.py` directly instead of through `unittest discover -p` | the "through unittest discover" claim | `[] is not true` |
| `ci.yml`: add a second `python3 scripts/migration-check.py` | migration-check runs once | `2 != 1` |
| `ci.yml`: replace `python3 scripts/migration-check.py` with `true` | migration-check runs once | `0 != 1` |
| `ci.yml`: add `ls nothing-here/*.py` to the job | every glob in the job matches a file | `['nothing-here/*.py'] != []` |
| `test_ci_lint.py:19`: `check_job` never stops at the next job | only the check job is read | the `b/*.py` line leaks in |
| `test_ci_lint.py:38`: `unmatched` returns `[]` | a glob with no file is reported | `[] != ['nothing-here/*.py']` |
| `test_ci_lint.py:38`: `path_globs` drops the `nothing-here` glob | same test, first assertion | `['bot/*.py'] != ['bot/*.py', 'nothing-here/*.py']` |

The `migrations/*.py` removal also failed the `assertIn("migrations/*.py", globs)` line in the glob test. Every added test and every table row or claimed case matches a break that failed it on its own check.

## Failures

None.

## Criteria not expressible

The CLAUDE.md bullet wording is prose that no test can run, and review reads it. Criterion 5 (existing tests unchanged) was checked by the runs above. The diff touches no existing test.

## Verdict
verdict: PASS
tip: fa88391e24ad184d22dcd7318393008f8bf8dd91
