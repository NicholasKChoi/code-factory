# Suite report: batch-ENG-234-ENG-234 (ENG-234, branch eng-234-merge-retry-milestone-prs)

## Run

- Scratch checkout: `suite-ENG-234-ENG-234` at `cd96fba44606fa0e2944340d6214654203639359` (top branch `eng-234-merge-retry-milestone-prs` listed so the SHA resolved).
- `commands.shellSetup`: empty. `commands.codegen`: empty, so no codegen step. `commands.acceptanceSetup`: empty, so no setup step. `commands.acceptance` is not part of this suite.
- `commands.unit` run in full through `run.sh`: `python3 -m unittest discover -s bot/tests`. Output teed to `/tmp/scratchpad/suite-ENG-234-ENG-234/unit.log`, outside the scratch checkout.
- A verbose re-run (same command with `-v`, log at `/tmp/scratchpad/suite-ENG-234-ENG-234/unit-v.log`) named the skipped tests.

## Result

- Summary line: `Ran 158 tests in 7.059s` / `OK (skipped=61)`. Exit 0.
- Tree after the run: `git status --porcelain` is empty.
- Branch files changed against `origin/main`: `commands/manage.md`, `docs/guide.md`, `pipelines/retro.md`, `scripts/merge.sh`, `scripts/next.py`, and four `tests/acceptance/` files. None is under `bot/`, so the skipped tests are outside this diff.

## Skipped tests

All 61 are in `bot/tests/test_discord.py`. Each skip has the same cause: `discord.py not installed`. That cause is the tooling gap REPO.md `## Tooling gaps` states (discord.py is not installed in a fresh sandbox; CI installs it). The skips are permitted and the verdict stays PASS.

- BootDriveTest (4): test_a_failing_project_does_not_stop_the_next, test_each_opted_in_project_starts_once_and_opted_out_never, test_returns_the_dirs_it_started, test_the_reason_logged_says_boot
- DiscordTest (14): test_attachment_only_reply_is_saved_and_cited, test_button_press_records_the_option_text, test_button_without_a_question_id_answers_the_threads_current_item, test_delete_removes_the_thread_and_tolerates_missing_permission, test_deleting_an_item_archives_its_thread, test_expired_button_press_is_still_recorded, test_followed_items_button_is_refused_and_the_followups_button_records, test_followup_of_a_vanished_thread_opens_a_new_one, test_followup_reopens_the_archived_thread_and_asks_there, test_missed_returns_owner_messages_after_the_bots_last_one, test_other_people_and_other_channels_are_ignored, test_oversize_attachment_is_noted_not_saved, test_owner_reply_in_thread_records_answer, test_post_names_thread_and_adds_a_button_per_option
- DriveHookTest (2): test_answer_does_nothing_when_the_project_did_not_opt_in, test_answer_starts_the_loop_when_the_project_opted_in
- ProxyTest (4): test_client_sends_requests_through_the_proxy, test_delete_delay_comes_from_the_environment, test_no_proxy_without_one_set, test_proxy_comes_from_the_environment
- RequestLoopTest (30): test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes, test_a_failed_lock_read_does_not_hold_the_request_back, test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept, test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one, test_a_leftover_and_a_newer_request_start_one_full_drive, test_a_leftover_of_a_dead_bot_starts_its_drive_once, test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone, test_a_leftover_of_a_running_process_is_left_alone, test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered, test_a_method_runs_by_dotted_name, test_a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs, test_a_request_is_removed_then_started_once, test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken, test_a_request_that_vanishes_before_the_remove_starts_nothing, test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock, test_a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable, test_a_taken_file_not_named_for_a_pid_is_skipped, test_a_waiting_leftover_survives_until_the_hold_ends, test_a_write_alive_failure_still_takes_every_request, test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover, test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on, test_an_unserved_projects_leftover_is_left_in_place, test_an_unserved_request_is_left_alone, test_booted_covers_a_request_on_the_first_sweep_only, test_concurrent_recoveries_of_one_leftover_start_one_drive, test_duplicate_and_symlinked_boards_are_served_once, test_one_failing_project_does_not_stop_the_next, test_the_drive_resumes_once_the_interactive_holder_releases (its docstring line is printed in the verbose log, so the name is taken from the source), test_unparseable_content_starts_with_source_unknown, test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them
- SlashTest (6): test_a_filing_writes_no_backlog_and_starts_no_drive_itself, test_each_command_defers_runs_control_and_follows_up_publicly, test_real_control_files_refuses_a_repeat_and_reports_status, test_refusals_are_ephemeral_before_any_defer_and_run_nothing, test_reply_is_stdout_else_stderr_cut_to_the_limit, test_the_six_commands_and_their_options
- StartupTest (1): test_heartbeat_first_boot_drives_before_the_request_loop

Total: 4 + 14 + 2 + 4 + 30 + 6 + 1 = 61.

## Failures

None.

## Environment

- No runtime version is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the scratch root. Nothing to compare, so `environment: ok`.
- Runtime used: `python3` through `run.sh`, with `shellSetup` empty.
- Tooling gap in effect: discord.py is absent, so the 61 bot tests skip. To run them locally: install `bot/requirements.txt` into a venv (the sandbox lacks `python3-venv`), as CI does.

## Notes

- `commands.acceptance` (including the `hypothesis` property tests REPO.md notes as skipped locally) was not part of this run. The verdict comes from `commands.unit` alone, as instructed.
- The branch's changes under `scripts/`, `tests/acceptance/`, and `commands/` are not covered by `commands.unit`. `commands.lint` and `commands.acceptance` are the gates for them.

## Verdict

verdict: PASS
sha: cd96fba44606fa0e2944340d6214654203639359
environment: ok
