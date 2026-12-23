# Suite report: batch ENG-288 (branch eng-288-port-serve)

## Run

- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-288-ENG-288`, created by `checkout.sh scratch` at SHA `a14b5aa23765006b7a2a3c40d22c876e7bc4f44b`, top branch `eng-288-port-serve`.
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `run.sh`. `commands.shellSetup`, `commands.codegen`, and `commands.acceptanceSetup` are all empty, so no setup or codegen step ran.
- Full-command output: `/tmp/cf-scratchpad/suite-ENG-288-ENG-288/unit.log`. A verbose rerun for the skip causes is in `/tmp/cf-scratchpad/suite-ENG-288-ENG-288/unit-verbose.log`.
- Summary line: `Ran 163 tests in 7.706s` / `OK (skipped=66)`, exit 0.
- Tree after the run: `git status --porcelain` empty.

## Environment

- Runtime: Python 3.12.3 (through `run.sh`).
- Declared runtime: none. The repo has no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`, so there is nothing to mismatch.
- `environment: ok`

## Skipped tests (66)

All 66 skip with the message `discord.py not installed`. REPO.md `## Tooling gaps` names this: "discord.py (bot/requirements.txt) is not installed in a fresh sandbox; the discord bot tests skip without it locally (CI installs it)". The skips are therefore permitted and the verdict stays PASS. CI installs discord.py and runs these tests; this run did not exercise them.

Per class in `bot/tests/test_discord.py` (counts add to 66):

- RequestLoopTest (29): a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes; a_failed_lock_read_does_not_hold_the_request_back; a_full_request_landing_during_the_take_of_a_lean_one_is_kept; a_lean_request_starts_a_lean_drive_and_any_other_a_full_one; a_leftover_and_a_newer_request_start_one_full_drive; a_leftover_of_a_dead_bot_starts_its_drive_once; a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone; a_leftover_of_a_running_process_is_left_alone; a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered; a_method_runs_by_dotted_name; a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs; a_request_is_removed_then_started_once; a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken; a_request_that_vanishes_before_the_remove_starts_nothing; a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock; a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable; a_taken_file_not_named_for_a_pid_is_skipped; a_waiting_leftover_survives_until_the_hold_ends; a_write_alive_failure_still_takes_every_request; an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover; an_unreadable_leftover_is_logged_and_the_sweep_goes_on; an_unserved_projects_leftover_is_left_in_place; an_unserved_request_is_left_alone; booted_covers_a_request_on_the_first_sweep_only; concurrent_recoveries_of_one_leftover_start_one_drive; duplicate_and_symlinked_boards_are_served_once; one_failing_project_does_not_stop_the_next; unparseable_content_starts_with_source_unknown; write_alive_lists_resolved_dirs_atomically_and_control_sees_them
- DiscordTest (15): attachment_only_reply_is_saved_and_cited; button_press_records_the_option_text; button_without_a_question_id_answers_the_threads_current_item; delete_removes_the_thread_and_tolerates_missing_permission; deleting_an_item_archives_its_thread; expired_button_press_is_still_recorded; followed_items_button_is_refused_and_the_followups_button_records; followup_of_a_vanished_thread_opens_a_new_one; followup_reopens_the_archived_thread_and_asks_there; missed_returns_owner_messages_after_the_bots_last_one; other_people_and_other_channels_are_ignored; oversize_attachment_is_noted_not_saved; owner_reply_in_thread_records_answer; post_message_goes_to_the_channel_pinging_only_the_owner; post_names_thread_and_adds_a_button_per_option
- SlashTest (6): a_filing_writes_no_backlog_and_starts_no_drive_itself; each_command_defers_runs_control_and_follows_up_publicly; real_control_files_refuses_a_repeat_and_reports_status; refusals_are_ephemeral_before_any_defer_and_run_nothing; reply_is_stdout_else_stderr_cut_to_the_limit; the_six_commands_and_their_options
- ProxyTest (4): client_sends_requests_through_the_proxy; delete_delay_comes_from_the_environment; no_proxy_without_one_set; proxy_comes_from_the_environment
- BootDriveTest (4): a_failing_project_does_not_stop_the_next; each_opted_in_project_starts_once_and_opted_out_never; returns_the_dirs_it_started; the_reason_logged_says_boot
- PluginCmdTest (3): a_launch_that_finds_no_file_raises_a_directory_counting_as_none; lock_sh_returns_the_sh_then_the_py_added_beside_it; start_drive_runs_the_sh_then_the_py_added_beside_it_detached
- StartupTest (2): a_project_dir_served_by_two_boards_gets_its_first_boards_transport; heartbeat_first_boot_drives_before_the_request_loop
- DriveHookTest (2): answer_does_nothing_when_the_project_did_not_opt_in; answer_starts_the_loop_when_the_project_opted_in
- DeferredDriveTest (1): the docstring-named test "The bot half of the bot-to-loop chain, joined to the loop half"

Cause for every skip: `discord.py not installed` (REPO.md Tooling gaps).

## FAIL

None.

## Verdict

verdict: PASS
sha: a14b5aa23765006b7a2a3c40d22c876e7bc4f44b
environment: ok
