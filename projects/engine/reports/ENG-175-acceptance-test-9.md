# ENG-175 acceptance-test 9

Branch `eng-175-board-decided-so-far`, tip `42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf`. No tests added and nothing committed: the diff's `tests/acceptance/test_decided.py` already covers every criterion that runs through the `decided.sh` boundary.

## Tests written

None. I judged the existing spec file against the criteria:
- Criteria 1 and 2: `test_all_three_sources_for_a_task`, `test_archive_row_resolves_milestone`, `test_milestone_id_directly`, `test_no_design_for_none_unknown_or_missing_file`.
- Criterion 3: `test_blocks_matches_whole_first_token`.
- Criterion 4: `test_ids_reaching_same_entries_print_once`.
- Criterion 5: `test_usage_errors_exit_2`, `test_missing_project_md_exits_1_naming_it`, `test_no_entries_exits_0_with_empty_stdout`.
- Criterion 6: `test_allow_coverage.py`.
- Criteria 7 and 8 are prose with no runnable test.

## Run (harness ran, all seen)

- `test_decided.py`: 9 tests, OK.
- `test_allow*.py`: 24 tests, OK.
- `bot/tests` (board unit tests, criterion 9): 113 tests, OK (36 skipped, no discord.py).
- Lint: `bash -n` on the scripts and `py_compile` of the test file pass. Shellcheck was not run by me.

## Mutation checks

They ran in the `mutate-ENG-175` scratch, a checkout of the branch at `42ce9bb`. Each break was applied to `scripts/decided.sh` and the test file rerun; the file was reset after every one (`git checkout --`, `git diff --exit-code` clean). No provisioning was needed (stdlib only). `tree-record.sh` on the task checkout before and after: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, matching. The scratch was removed.

Each break failed on its own check:
- `decided.sh:42`, dedupe off: `test_ids_reaching_same_entries_print_once` fails at 117.
- `decided.sh:115`, blocks substring match (the rejected alternative): `test_blocks_matches_whole_first_token` fails at 127.
- `decided.sh:114`, raw glossed comma part instead of the first token: same test, fails at 127.
- `decided.sh:88`, ARCHIVE.md not read: `test_archive_row_resolves_milestone` fails at 104.
- `decided.sh:107`, `none` not skipped: the row `ENG-2` fails at 113, and the no-entries test fails at 148.
- `decided.sh:100`, a miss falls through to the last row's milestone: rows `ENG-99` and `backlog` fail at 113.
- `decided.sh:82`, continuation lines not joined: `test_all_three_sources_for_a_task` fails at 94.
- `decided.sh:103`, project lines not emitted: same test, fails at 94.
- `decided.sh:22`, usage exit 1 instead of 2: the rows `()` and `(project,)` fail at 136.
- `decided.sh:24`, an empty argument allowed: the rows `(project, "")` and `("", ENG-1)` fail at 136.
- `decided.sh:28`, the stderr message without the path: `test_missing_project_md_exits_1_naming_it` fails at 143.
- `decided.sh:28`, exit 3: the same test, fails at 142.
- `decided.sh:109`, `## Owner decisions` also printed: the sources test fails at 94, and the archive and milestone tests fail at 105 and 108.
- `decided.sh:115`, the unanswered item printed (guarded `next`, so the failure is the assertion, not a crash): fails at 94.
- `decided.sh:117`, the whole answer instead of its first line: fails at 94.
- `decided.sh:100`, a milestone id not resolved directly: `test_milestone_id_directly` fails at 108.

Not mutated: the `ENG-3` row (missing design file). The review record shows its break fails at 113 through 83, and I did not rerun it.

## Criteria not expressible

Criteria 7 and 8 (prose in `agents/research.md`, `templates/QUESTIONS.md`, `docs/guide.md`) are text no test can run, and review already read them. Criterion 6's list-of-names part is likewise review-read.

## Failures

None.

## Verdict
verdict: PASS
tip: 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf
