# Suite report: ENG-187 (single branch)

Branch: eng-187-deny-background-agent-launches
SHA run: 77db2548778f1e71ff31456f9c8cb40c1fa6e44a (based on origin/main; standalone)
Scratch: suite-ENG-187, created with `checkout.sh scratch` at that SHA (exit 0), removed after this report.

## Command run

`commands.unit`: `python3 -m unittest discover -s bot/tests`, run through `run.sh` from the scratch.
Log: /tmp/cf-scratchpad/suite-ENG-187/unit.log (a `-v` rerun is in unit-verbose.log, used to list skips).

Summary line: `Ran 147 tests in 6.624s` / `OK (skipped=56)`, exit 0.

`commands.codegen` and `commands.acceptanceSetup` are empty in REPO.md, so no setup or codegen step ran.
`commands.acceptance` is not part of this suite's command set and did not run.

## Skipped tests (56)

Every skip is in `bot/tests/test_discord.py`, with the cause `discord.py not installed`. REPO.md
`## Tooling gaps` names `discord.py` (bot/requirements.txt) as not installed in a fresh sandbox and says
the discord bot tests skip without it locally; CI installs it. This is a permitted, stated skip, so the
verdict stays PASS. These tests were not exercised in this run.

- RequestLoopTest: a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes,
  a_failed_lock_read_does_not_hold_the_request_back,
  a_full_request_landing_during_the_take_of_a_lean_one_is_kept,
  a_lean_request_starts_a_lean_drive_and_any_other_a_full_one,
  a_leftover_and_a_newer_request_start_one_full_drive, a_leftover_of_a_dead_bot_starts_its_drive_once,
  a_leftover_of_a_running_process_is_left_alone, a_method_runs_by_dotted_name,
  a_request_is_removed_then_started_once,
  a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken,
  a_request_that_vanishes_before_the_remove_starts_nothing,
  a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock,
  a_taken_file_not_named_for_a_pid_is_skipped, a_waiting_leftover_survives_until_the_hold_ends,
  a_write_alive_failure_still_takes_every_request, an_unreadable_leftover_is_logged_and_the_sweep_goes_on,
  an_unserved_projects_leftover_is_left_in_place, an_unserved_request_is_left_alone,
  booted_covers_a_request_on_the_first_sweep_only, concurrent_recoveries_of_one_leftover_start_one_drive,
  duplicate_and_symlinked_boards_are_served_once, one_failing_project_does_not_stop_the_next,
  the_drive_resumes_once_the_interactive_holder_releases, unparseable_content_starts_with_source_unknown,
  write_alive_lists_resolved_dirs_atomically_and_control_sees_them
- DiscordTest: attachment_only_reply_is_saved_and_cited, button_press_records_the_option_text,
  button_without_a_question_id_answers_the_threads_current_item,
  delete_removes_the_thread_and_tolerates_missing_permission, deleting_an_item_archives_its_thread,
  expired_button_press_is_still_recorded, followed_items_button_is_refused_and_the_followups_button_records,
  followup_of_a_vanished_thread_opens_a_new_one, followup_reopens_the_archived_thread_and_asks_there,
  missed_returns_owner_messages_after_the_bots_last_one, other_people_and_other_channels_are_ignored,
  oversize_attachment_is_noted_not_saved, owner_reply_in_thread_records_answer,
  post_names_thread_and_adds_a_button_per_option
- SlashTest: a_filing_writes_no_backlog_and_starts_no_drive_itself,
  each_command_defers_runs_control_and_follows_up_publicly, real_control_files_refuses_a_repeat_and_reports_status,
  refusals_are_ephemeral_before_any_defer_and_run_nothing, reply_is_stdout_else_stderr_cut_to_the_limit,
  the_five_commands_and_their_options
- ProxyTest: client_sends_requests_through_the_proxy, delete_delay_comes_from_the_environment,
  no_proxy_without_one_set, proxy_comes_from_the_environment
- BootDriveTest: a_failing_project_does_not_stop_the_next, each_opted_in_project_starts_once_and_opted_out_never,
  returns_the_dirs_it_started, the_reason_logged_says_boot
- DriveHookTest: answer_does_nothing_when_the_project_did_not_opt_in,
  answer_starts_the_loop_when_the_project_opted_in
- StartupTest: heartbeat_first_boot_drives_before_the_request_loop
- DeferredDriveTest: the bot half of the bot-to-loop chain, joined to the loop half

## Environment

- No runtime is declared in the repo: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`,
  `.tool-versions`, or `go.mod`. `commands.shellSetup` is empty.
- Installed: Python 3.12.3. Declared: none. No mismatch.

## Working tree

`git status --porcelain` after the run: empty (clean).

## Verdict

verdict: PASS
sha: 77db2548778f1e71ff31456f9c8cb40c1fa6e44a
environment: ok
