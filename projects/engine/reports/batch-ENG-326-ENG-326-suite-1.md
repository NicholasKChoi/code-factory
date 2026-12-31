# Suite report: batch ENG-326-ENG-326

Ticket: ENG-326 (Docs, docs/guide.md only). Branch: eng-326-guide-cloud-session-trial-lessons.
Base: origin/main. Tip run: 7545a44514869037e200eb76c6cda72af900a5da.

Scratch checkout: `suite-ENG-326-ENG-326`, created at the tip SHA with the top branch listed.
Status after the run: `git status --porcelain` empty, HEAD unchanged.

## Command run

`commands.unit`: `python3 -m unittest discover -s bot/tests`, run through
`scripts/run-command.py` in the scratch checkout. `commands.codegen`, `commands.acceptanceSetup`,
and `commands.shellSetup` are all empty, so no setup or codegen step ran first.
Output teed to `<scratchpad>/suite-ENG-326-ENG-326/unit.log` (scratchpad unset, so
`/tmp/suite-scratchpad/suite-ENG-326-ENG-326/`).

Summary line: `Ran 163 tests in 8.393s` / `OK (skipped=67)`. Exit 0.

A second, verbose run (`unit-verbose.log` in the same directory) gave the skip reasons below.
Its result matches the first run: 67 skipped.

Note: `commands.unit` covers `bot/tests` only. The ticket's change is `docs/guide.md` prose, so
the lint and acceptance commands in REPO.md were not part of this suite's configured run.

## Skipped tests (67, all permitted causes named in REPO.md `## Tooling gaps`)

66 skipped with `'discord.py not installed'`. `## Tooling gaps` names discord.py as not installed
in a fresh sandbox and says the discord bot tests skip there; CI installs it.

1 skipped with `'root reads any file'`. `## Tooling gaps` says cloud sessions run as root and
tests that skip because root ignores file permissions (reasons starting `root `) skip there.

Per-test list (module.class.test):

- test_board.File
  - test_cli_read_of_unreadable_board_prints_one_line (root reads any file)
- test_discord.RequestLoopTest (30)
  - test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes
  - test_a_failed_lock_read_does_not_hold_the_request_back
  - test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept
  - test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one
  - test_a_leftover_and_a_newer_request_start_one_full_drive
  - test_a_leftover_of_a_dead_bot_starts_its_drive_once
  - test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone
  - test_a_leftover_of_a_running_process_is_left_alone
  - test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered
  - test_a_method_runs_by_dotted_name
  - test_a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs
  - test_a_request_is_removed_then_started_once
  - test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken
  - test_a_request_that_vanishes_before_the_remove_starts_nothing
  - test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock
  - test_a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable
  - test_a_taken_file_not_named_for_a_pid_is_skipped
  - test_a_waiting_leftover_survives_until_the_hold_ends
  - test_a_write_alive_failure_still_takes_every_request
  - test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover
  - test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on
  - test_an_unserved_projects_leftover_is_left_in_place
  - test_an_unserved_request_is_left_alone
  - test_booted_covers_a_request_on_the_first_sweep_only
  - test_concurrent_recoveries_of_one_leftover_start_one_drive
  - test_duplicate_and_symlinked_boards_are_served_once
  - test_one_failing_project_does_not_stop_the_next
  - test_the_drive_resumes_once_the_interactive_holder_releases
  - test_unparseable_content_starts_with_source_unknown
  - test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them
- test_discord.BootDriveTest (4)
  - test_a_failing_project_does_not_stop_the_next
  - test_each_opted_in_project_starts_once_and_opted_out_never
  - test_returns_the_dirs_it_started
  - test_the_reason_logged_says_boot
- test_discord.SlashTest (6)
  - test_a_filing_writes_no_backlog_and_starts_no_drive_itself
  - test_each_command_defers_runs_control_and_follows_up_publicly
  - test_real_control_files_refuses_a_repeat_and_reports_status
  - test_refusals_are_ephemeral_before_any_defer_and_run_nothing
  - test_reply_is_stdout_else_stderr_cut_to_the_limit
  - test_the_six_commands_and_their_options
- test_discord.PluginCmdTest (3)
  - test_a_launch_that_finds_no_file_raises_a_directory_counting_as_none
  - test_lock_sh_returns_the_sh_then_the_py_added_beside_it
  - test_start_drive_runs_the_sh_then_the_py_added_beside_it_detached
- test_discord.StartupTest (2)
  - test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport
  - test_heartbeat_first_boot_drives_before_the_request_loop
- test_discord.DiscordTest (15)
  - test_attachment_only_reply_is_saved_and_cited
  - test_button_press_records_the_option_text
  - test_button_without_a_question_id_answers_the_threads_current_item
  - test_delete_removes_the_thread_and_tolerates_missing_permission
  - test_deleting_an_item_archives_its_thread
  - test_expired_button_press_is_still_recorded
  - test_followed_items_button_is_refused_and_the_followups_button_records
  - test_followup_of_a_vanished_thread_opens_a_new_one
  - test_followup_reopens_the_archived_thread_and_asks_there
  - test_missed_returns_owner_messages_after_the_bots_last_one
  - test_other_people_and_other_channels_are_ignored
  - test_oversize_attachment_is_noted_not_saved
  - test_owner_reply_in_thread_records_answer
  - test_post_message_goes_to_the_channel_pinging_only_the_owner
  - test_post_names_thread_and_adds_a_button_per_option
- test_discord.DriveHookTest (2)
  - test_answer_does_nothing_when_the_project_did_not_opt_in
  - test_answer_starts_the_loop_when_the_project_opted_in
- test_discord.ProxyTest (4)
  - test_client_sends_requests_through_the_proxy
  - test_delete_delay_comes_from_the_environment
  - test_no_proxy_without_one_set
  - test_proxy_comes_from_the_environment

All 66 discord skips: cause `discord.py not installed` (permitted, REPO.md `## Tooling gaps`).
The one root skip: cause `root reads any file` (permitted, REPO.md `## Tooling gaps`).

## Ticket check

This ticket changes only `docs/guide.md`. The unit command does not test prose. The acceptance
criteria (guide wording, `scripts/reconcile.py` and `references/common.md` cross-checks) are for
review, not this suite.

## Environment

- Declared runtime: none. The scratch has no `package.json`, `.nvmrc`, `.node-version`,
  `.python-version`, `.tool-versions`, or `go.mod`.
- Installed: Python 3.13.18 (`python3 --version` via run-command.py).
- Mismatch: none. Install command: not applicable.
- No `.python-version` is declared, so there is nothing to compare against.

## Verdict

verdict: PASS
sha: 7545a44514869037e200eb76c6cda72af900a5da
environment: ok
