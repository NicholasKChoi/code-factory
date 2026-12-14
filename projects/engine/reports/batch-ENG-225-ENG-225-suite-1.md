# Suite report: batch ENG-225-ENG-225 (suite-1)

Branch `eng-225-drive-end-classify`, top of stack, tip `5fb56d9b50b562d5c1cac93724787bd26c7c9c8c`, base `main`.
Scratch checkout: `suite-ENG-225-ENG-225` (created at the tip, removed after this report).

## Run

- Command: `python3 -m unittest discover -s bot/tests` (`commands.unit`, run through `scripts/run.sh`).
- Setup: `commands.shellSetup`, `commands.codegen`, and `commands.acceptanceSetup` are all empty, so the unit command ran with no setup or codegen step.
- Log: `/tmp/suite-ENG-225-ENG-225/unit.log`.
- Summary line: `Ran 155 tests in 6.873s` / `OK (skipped=61)`, exit 0.
- Full command was the verdict source. `commands.acceptance` was not part of this batch's run.
- Post-run `git status --porcelain` in the scratch: empty (clean tree).

## Skipped tests (61)

All 61 skips have the cause `discord.py not installed`. REPO.md `## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox, and says the discord bot tests skip without it locally and run in CI. That is a permitted, stated cause, so the verdict stays PASS. The diff does not touch `bot/`; the skipped tests are all in `bot/tests/test_discord.py`.

- test_discord.BootDriveTest.test_a_failing_project_does_not_stop_the_next
- test_discord.BootDriveTest.test_each_opted_in_project_starts_once_and_opted_out_never
- test_discord.BootDriveTest.test_returns_the_dirs_it_started
- test_discord.BootDriveTest.test_the_reason_logged_says_boot
- test_discord.DiscordTest.test_attachment_only_reply_is_saved_and_cited
- test_discord.DiscordTest.test_button_press_records_the_option_text
- test_discord.DiscordTest.test_button_without_a_question_id_answers_the_threads_current_item
- test_discord.DiscordTest.test_delete_removes_the_thread_and_tolerates_missing_permission
- test_discord.DiscordTest.test_deleting_an_item_archives_its_thread
- test_discord.DiscordTest.test_expired_button_press_is_still_recorded
- test_discord.DiscordTest.test_followed_items_button_is_refused_and_the_followups_button_records
- test_discord.DiscordTest.test_followup_of_a_vanished_thread_opens_a_new_one
- test_discord.DiscordTest.test_followup_reopens_the_archived_thread_and_asks_there
- test_discord.DiscordTest.test_missed_returns_owner_messages_after_the_bots_last_one
- test_discord.DiscordTest.test_other_people_and_other_channels_are_ignored
- test_discord.DiscordTest.test_oversize_attachment_is_noted_not_saved
- test_discord.DiscordTest.test_owner_reply_in_thread_records_answer
- test_discord.DiscordTest.test_post_names_thread_and_adds_a_button_per_option
- test_discord.DriveHookTest.test_answer_does_nothing_when_the_project_did_not_opt_in
- test_discord.DriveHookTest.test_answer_starts_the_loop_when_the_project_opted_in
- test_discord.ProxyTest.test_client_sends_requests_through_the_proxy
- test_discord.ProxyTest.test_delete_delay_comes_from_the_environment
- test_discord.ProxyTest.test_no_proxy_without_one_set
- test_discord.ProxyTest.test_proxy_comes_from_the_environment
- test_discord.RequestLoopTest.test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes
- test_discord.RequestLoopTest.test_a_failed_lock_read_does_not_hold_the_request_back
- test_discord.RequestLoopTest.test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept
- test_discord.RequestLoopTest.test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one
- test_discord.RequestLoopTest.test_a_leftover_and_a_newer_request_start_one_full_drive
- test_discord.RequestLoopTest.test_a_leftover_of_a_dead_bot_starts_its_drive_once
- test_discord.RequestLoopTest.test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone
- test_discord.RequestLoopTest.test_a_leftover_of_a_running_process_is_left_alone
- test_discord.RequestLoopTest.test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered
- test_discord.RequestLoopTest.test_a_method_runs_by_dotted_name
- test_discord.RequestLoopTest.test_a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs
- test_discord.RequestLoopTest.test_a_request_is_removed_then_started_once
- test_discord.RequestLoopTest.test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken
- test_discord.RequestLoopTest.test_a_request_that_vanishes_before_the_remove_starts_nothing
- test_discord.RequestLoopTest.test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock
- test_discord.RequestLoopTest.test_a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable
- test_discord.RequestLoopTest.test_a_taken_file_not_named_for_a_pid_is_skipped
- test_discord.RequestLoopTest.test_a_waiting_leftover_survives_until_the_hold_ends
- test_discord.RequestLoopTest.test_a_write_alive_failure_still_takes_every_request
- test_discord.RequestLoopTest.test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover
- test_discord.RequestLoopTest.test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on
- test_discord.RequestLoopTest.test_an_unserved_projects_leftover_is_left_in_place
- test_discord.RequestLoopTest.test_an_unserved_request_is_left_alone
- test_discord.RequestLoopTest.test_booted_covers_a_request_on_the_first_sweep_only
- test_discord.RequestLoopTest.test_concurrent_recoveries_of_one_leftover_start_one_drive
- test_discord.RequestLoopTest.test_duplicate_and_symlinked_boards_are_served_once
- test_discord.RequestLoopTest.test_one_failing_project_does_not_stop_the_next
- test_discord.RequestLoopTest.test_the_drive_resumes_once_the_interactive_holder_releases
- test_discord.RequestLoopTest.test_unparseable_content_starts_with_source_unknown
- test_discord.RequestLoopTest.test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them
- test_discord.SlashTest.test_a_filing_writes_no_backlog_and_starts_no_drive_itself
- test_discord.SlashTest.test_each_command_defers_runs_control_and_follows_up_publicly
- test_discord.SlashTest.test_real_control_files_refuses_a_repeat_and_reports_status
- test_discord.SlashTest.test_refusals_are_ephemeral_before_any_defer_and_run_nothing
- test_discord.SlashTest.test_reply_is_stdout_else_stderr_cut_to_the_limit
- test_discord.SlashTest.test_the_five_commands_and_their_options
- test_discord.StartupTest.test_heartbeat_first_boot_drives_before_the_request_loop

## Environment

- Declared runtime: no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`, or `package.json` in the repo. The CI workflow (`.github/workflows/ci.yml`) pins Python `3.12`.
- Installed (through `run.sh`): Python 3.12.3. Matches the CI pin.
- `environment: ok`.

## Failures

None.

## Verdict

verdict: PASS
sha: 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c
environment: ok
