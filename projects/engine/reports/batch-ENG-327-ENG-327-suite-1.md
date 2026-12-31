# Suite report: batch ENG-327-ENG-327 (ENG-327, branch eng-327-inline-hubfiles-list)

## Run

- Scratch checkout: `suite-ENG-327-ENG-327` at `02f5d4116404a484c346383338cf8d336e22674b` (top branch `eng-327-inline-hubfiles-list`), created with `checkout.py scratch`.
- Setup: `commands.shellSetup`, `commands.codegen`, and `commands.acceptanceSetup` are all empty, so no setup export or codegen step ran.
- Command: `python3 -m unittest discover -s bot/tests` (`commands.unit`), run through `run-command.py` in the scratch checkout.
- Log: `/tmp/code-factory-scratch/suite-ENG-327-ENG-327/unit.log`.
- Summary line: `Ran 163 tests in 8.541s` / `OK (skipped=67)`, exit 0.
- A second, verbose run (`discover -v`, same command plus `-v`) to list the skips: `/tmp/code-factory-scratch/suite-ENG-327-ENG-327/unit-verbose.log`. It reports the same `OK (skipped=67)`.
- `commands.acceptance` and `commands.lint` were not run. The gate verdict comes from `commands.unit` only, as the instructions state.
- Tree after the run: `git status --porcelain` is empty. No codegen ran, so nothing was dirtied.

## Environment

- The repo declares no runtime: no `engines` in `package.json` (no `package.json`), and no `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`. Nothing to compare.
- Installed: Python 3.13.18 (`python3 --version`). No mismatch to report.
- `environment: ok`.

## Skipped tests (67)

All 67 skips are permitted causes named in `REPO.md` `## Tooling gaps`:

- 66 skip with `discord.py not installed`. `discord.py` (bot/requirements.txt) is not installed in a fresh sandbox; CI installs it and runs these tests.
  - `test_discord.BootDriveTest`: test_a_failing_project_does_not_stop_the_next, test_each_opted_in_project_starts_once_and_opted_out_never, test_returns_the_dirs_it_started, test_the_reason_logged_says_boot
  - `test_discord.DiscordTest`: test_attachment_only_reply_is_saved_and_cited, test_button_press_records_the_option_text, test_button_without_a_question_id_answers_the_threads_current_item, test_delete_removes_the_thread_and_tolerates_missing_permission, test_deleting_an_item_archives_its_thread, test_expired_button_press_is_still_recorded, test_followed_items_button_is_refused_and_the_followups_button_records, test_followup_of_a_vanished_thread_opens_a_new_one, test_followup_reopens_the_archived_thread_and_asks_there, test_missed_returns_owner_messages_after_the_bots_last_one, test_other_people_and_other_channels_are_ignored, test_oversize_attachment_is_noted_not_saved, test_owner_reply_in_thread_records_answer, test_post_message_goes_to_the_channel_pinging_only_the_owner, test_post_names_thread_and_adds_a_button_per_option
  - `test_discord.DriveHookTest`: test_answer_does_nothing_when_the_project_did_not_opt_in, test_answer_starts_the_loop_when_the_project_opted_in
  - `test_discord.PluginCmdTest`: test_a_launch_that_finds_no_file_raises_a_directory_counting_as_none, test_lock_sh_returns_the_sh_then_the_py_added_beside_it, test_start_drive_runs_the_sh_then_the_py_added_beside_it_detached
  - `test_discord.ProxyTest`: test_client_sends_requests_through_the_proxy, test_delete_delay_comes_from_the_environment, test_no_proxy_without_one_set, test_proxy_comes_from_the_environment
  - `test_discord.RequestLoopTest` (30): test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes, test_a_failed_lock_read_does_not_hold_the_request_back, test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept, test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one, test_a_leftover_and_a_newer_request_start_one_full_drive, test_a_leftover_of_a_dead_bot_starts_its_drive_once, test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone, test_a_leftover_of_a_running_process_is_left_alone, test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered, test_a_method_runs_by_dotted_name, test_a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs, test_a_request_is_removed_then_started_once, test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken, test_a_request_that_vanishes_before_the_remove_starts_nothing, test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock, test_a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable, test_a_taken_file_not_named_for_a_pid_is_skipped, test_a_waiting_leftover_survives_until_the_hold_ends, test_a_write_alive_failure_still_takes_every_request, test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover, test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on, test_an_unserved_projects_leftover_is_left_in_place, test_an_unserved_request_is_left_alone, test_booted_covers_a_request_on_the_first_sweep_only, test_concurrent_recoveries_of_one_leftover_start_one_drive, test_duplicate_and_symlinked_boards_are_served_once, test_one_failing_project_does_not_stop_the_next, test_the_drive_resumes_once_the_interactive_holder_releases, test_unparseable_content_starts_with_source_unknown, test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them
    - `test_the_drive_resumes_once_the_interactive_holder_releases`: its result line is interleaved with a docstring line in the verbose log; the skip reason is the same `discord.py not installed`.
  - `test_discord.SlashTest`: test_a_filing_writes_no_backlog_and_starts_no_drive_itself, test_each_command_defers_runs_control_and_follows_up_publicly, test_real_control_files_refuses_a_repeat_and_reports_status, test_refusals_are_ephemeral_before_any_defer_and_run_nothing, test_reply_is_stdout_else_stderr_cut_to_the_limit, test_the_six_commands_and_their_options
  - `test_discord.StartupTest`: test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport, test_heartbeat_first_boot_drives_before_the_request_loop
- 1 skip with `root reads any file`: `test_board.File.test_cli_read_of_unreadable_board_prints_one_line`. Cloud and sandbox sessions run as root; `REPO.md` `## Tooling gaps` names this skip (reason starts with `root `) and says it runs in CI.

No skip was caused by a missing setup export: `commands.acceptanceSetup` and `commands.shellSetup` are empty, and the discord tests need a package the repo's own gap note names. No unstated or unknown skip cause.

## Verdict

verdict: PASS
sha: 02f5d4116404a484c346383338cf8d336e22674b
environment: ok
