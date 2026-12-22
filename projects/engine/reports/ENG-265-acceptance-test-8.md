# ENG-265 acceptance-test report 8

Tip tested: 8b88615810aafc0f310047582821adadfd026097. No tests were added and nothing was committed.

## Tests written

None. The implementer's spec files already cover every criterion that can be observed in this harness, so I did not duplicate them:

- `tests/acceptance/test_plugin.py` covers script_cmd resolution, per-call re-resolution, the symlinked root, and the `exec` form with its exit codes.
- `tests/acceptance/test_plugin_callers.py` covers a `.py`-only callee and a `.py`-beside-`.sh` callee for every caller row, and the printed command words.
- The edits to `test_run_pass.py`, `test_rebases.py`, `test_drive_end.py`, `test_retro_gather.py`, `test_take_request.py`, and `test_drive_end_sweep.py` cover the remaining criteria.

## Run

`bash scripts/test-parallel.sh` through `run.sh` in the task checkout: 96/96 modules passed in 168 s. `commands.acceptanceSetup` is empty. This run includes `test_allow_coverage` and `test_load_budget`, as the ticket's last criterion requires.

## Skipped tests

`bot/tests/test_discord.py` cases skip with "discord.py not installed". This is a permitted, stated condition: REPO.md `## Tooling gaps` names discord.py as unavailable in the sandbox, and CI installs it. So the bot criterion (`plugin_cmd` and `SCRIPTS_DIR`) was not run here and is covered only in CI. I read `bot/run.py`: `plugin_cmd` reads the module global `SCRIPTS_DIR` at each call, and `start_drive` and `lock_sh` use it as the criterion requires.

## Mutation checks

All breaks ran in the `mutate-eng-265` scratch, which I created and removed. Each break was reset with `git checkout --` followed by `git diff --exit-code`.

`tree-record.sh` on the task checkout before and after: the status listing was empty both times and the hash was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so the two records match. No provisioning was needed, since the code is stdlib only.

| break | test it ran against | failing assertion |
|-------|---------------------|-------------------|
| `plugin.py:34` `abspath` replaced by `realpath` | `test_a_symlinked_plugin_root_keeps_the_symlink_path` | path was `.../plugin/scripts/x.sh`, not `.../linked/scripts/x.sh` |
| `plugin.py:40` `isfile` replaced by `exists` | `test_each_file_set_resolves_to_its_argv`, row `dir:x.py` | got python, wanted bash |
| `plugin.py:39` RENAMES dropped | same test, both `run` rows | `run-command.py` row and `run.py` row failed |
| `plugin.py` per-name cache (rejected alternative: resolve once and reuse) | `test_the_answer_follows_the_files_at_each_call` | python answer where bash was expected after the `.py` was removed |
| `plugin.py:53` exec always runs `.sh` under bash (rejected alternative) | `test_exec_runs_the_file_present_at_each_run_in_place_of_itself` | `(5, 'sh ...')` where `(6, 'py ...')` was expected |
| `run-pass.py:249` `what=None` (rejected alternative: name from the resolved file) | `test_a_failed_py_callee_is_named_by_its_sh_name`, rows `graph` and `code-repo` | `python3 exit 3: boom` where `graph.sh exit 3: boom` was expected |
| `gate.py:134` `sys.executable` in place of `python3` | `test_a_printed_command_starts_with_the_word_for_the_file_that_exists`, `gate.py` merge and checks-evidence `py` rows | printed command began with `/usr/bin/python3` |
| `drive-end.py:69` regex narrowed to `next\.sh` | `ClassifyTest`, rows "wait from next.py" and "drained from next.py" | `('none', '-')` where `wait` or `drained` was expected |
| `rebases.py:450` regex narrowed to `rebase\.sh` | `test_a_head_not_recorded_line_of_either_name_records_the_pushed_head`, subtest `rebase.py` | needs-you output where `action: babysit 11` was expected |
| `retro-gather.sh:445` runs `pr-comments.sh` directly (working alternative) | `test_a_pr_comments_py_alone_runs_and_its_output_is_the_source` | errored when the `.sh` was missing |
| `link.py:135` literal `code-repo.sh` | `test_each_caller_runs_its_callee_from_a_py_alone_or_beside_its_sh`, row `link.py`/`code-repo`, both forms | the callee run failed |

I did not break each of the roughly 35 caller rows individually. The caller test is a table over the same mechanism, and one break (`link.py`) confirms the table can fail. The risk is a row that cannot fail because its caller never reaches the stub. The review of the parametrised stubs, which assert their recorded argv, did not show one.

## Failures

None.

## Criteria not expressible

The hook criterion (`hooks/register.ts` wiring through `scriptCmd`) has no TypeScript runner, as the ticket says. Review reads that wiring. The bot criterion is CI-only, as described under Skipped tests.

## Verdict

verdict: PASS
tip: 8b88615810aafc0f310047582821adadfd026097
