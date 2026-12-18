# Suite report: batch ENG-228-ENG-228 (suite-ENG-228-ENG-228)

## Summary

- Top-of-stack branch `eng-228-remote-control-docs`, SHA `a030747edbb0f295047b4de34429993879ad1809`, base `main`.
- Scratch checkout created with `checkout.sh scratch` at that SHA (exit 0).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`) ran in full: 160 tests, 97 passed, 63 skipped, 0 failures, 0 errors. Exit 0.
- `commands.codegen` and `commands.acceptanceSetup` are empty; none run.
- `git status --porcelain` in the scratch after the run: clean.

## Environment

- No runtime version declared in the repo (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the SHA). Nothing to check against.
- `commands.shellSetup` is empty. Python in use: 3.12.3 (through `run.sh`).
- Result: `environment: ok`.

## Test run

- Command: `bash /home/choin/git/code-factory/scripts/run.sh <scratch> "python3 -m unittest discover -s bot/tests"`
- Log: `${TMPDIR:-/tmp}/code-factory-scratch/suite-ENG-228-ENG-228/unit.log` (verbose re-run log alongside it, `unit-v.log`).
- Summary line: `Ran 160 tests in 7.687s` / `OK (skipped=63)`.

## Skipped tests

All 63 skips have one cause: `discord.py not installed`. `REPO.md` `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox and states that the discord bot tests skip locally and run in CI, which installs it. This is a permitted, stated skip (common.md, Tests), so the verdict stays PASS. The skipped tests, all in `bot/tests/test_discord.py`:

- BootDriveTest: test_a_failing_project_does_not_stop_the_next; test_each_opted_in_project_starts_once_and_opted_out_never; test_returns_the_dirs_it_started; test_the_reason_logged_says_boot
- DiscordTest: test_attachment_only_reply_is_saved_and_cited; test_button_press_records_the_option_text; test_button_without_a_question_id_answers_the_threads_current_item; test_delete_removes_the_thread_and_tolerates_missing_permission; test_deleting_an_item_archives_its_thread; test_expired_button_press_is_still_recorded; test_followed_items_button_is_refused_and_the_followups_button_records; test_followup_of_a_vanished_thread_opens_a_new_one; test_followup_reopens_the_archived_thread_and_asks_there; test_missed_returns_owner_messages_after_the_bots_last_one; test_other_people_and_other_channels_are_ignored; test_oversize_attachment_is_noted_not_saved; test_owner_reply_in_thread_records_answer; test_post_message_goes_to_the_channel_pinging_only_the_owner; test_post_names_thread_and_adds_a_button_per_option
- DriveHookTest: test_answer_does_nothing_when_the_project_did_not_opt_in; test_answer_starts_the_loop_when_the_project_opted_in
- ProxyTest: test_client_sends_requests_through_the_proxy; test_delete_delay_comes_from_the_environment; test_no_proxy_without_one_set; test_proxy_comes_from_the_environment
- RequestLoopTest (30 tests): test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes; test_a_failed_lock_read_does_not_hold_the_request_back; test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept; test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one; test_a_leftover_and_a_newer_request_start_one_full_drive; test_a_leftover_of_a_dead_bot_starts_its_drive_once; test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone; test_a_leftover_of_a_running_process_is_left_alone; test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered; test_a_method_runs_by_dotted_name; test_a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs; test_a_request_is_removed_then_started_once; test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken; test_a_request_that_vanishes_before_the_remove_starts_nothing; test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock; test_a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable; test_a_taken_file_not_named_for_a_pid_is_skipped; test_a_waiting_leftover_survives_until_the_hold_ends; test_a_write_alive_failure_still_takes_every_request; test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover; test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on; test_an_unserved_projects_leftover_is_left_in_place; test_an_unserved_request_is_left_alone; test_booted_covers_a_request_on_the_first_sweep_only; test_concurrent_recoveries_of_one_leftover_start_one_drive; test_duplicate_and_symlinked_boards_are_served_once; test_one_failing_project_does_not_stop_the_next; test_unparseable_content_starts_with_source_unknown; test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them; and one test whose name is its docstring, "The bot half of the bot-to-loop chain, joined to the loop half (DeferredDriveTest ...)"
- SlashTest: test_a_filing_writes_no_backlog_and_starts_no_drive_itself; test_each_command_defers_runs_control_and_follows_up_publicly; test_real_control_files_refuses_a_repeat_and_reports_status; test_refusals_are_ephemeral_before_any_defer_and_run_nothing; test_reply_is_stdout_else_stderr_cut_to_the_limit; test_the_six_commands_and_their_options
- StartupTest: test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport; test_heartbeat_first_boot_drives_before_the_request_loop

Every skipped test: cause `discord.py not installed` (REPO.md Tooling gaps). The bot test file's remaining 97 tests ran and passed.

## Working tree

`git status --porcelain` in the scratch checkout after the run: empty. No codegen was run, so no generated-file drift is possible.

## Not run

- `commands.acceptance` is not part of this suite's step list; not run.
- `commands.lint` and `commands.build` not run (`commands.unit` is set).

## Verdict

verdict: PASS
sha: a030747edbb0f295047b4de34429993879ad1809
environment: ok
