# Suite report: batch ENG-213-ENG-213

Ticket: ENG-213 (standalone, Milestone none). Branch `eng-213-mutation-record-one-break-per-claim`.
Tip run: `4dfa812e65c031cf70876d949215e42acc213759`.
Scratch: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-213-ENG-213` (clean tree after the run).
Log: `/tmp/scratchpad-eng213/suite-ENG-213-ENG-213/unit.log` (verbose re-run: `unit-verbose.log`, same directory).

## Result

PASS. `commands.unit` (`python3 -m unittest discover -s bot/tests`) exits 0.

Summary line: `Ran 155 tests in 7.279s` / `OK (skipped=61)`.

Verbose re-run (`python3 -m unittest discover -v -s bot/tests`) reports the same counts. The 61 skips are all
in `bot/tests/test_discord.py` with the cause `discord.py not installed`. REPO.md `## Tooling gaps` names
`discord.py` as absent in a fresh sandbox and says the discord bot tests skip without it locally (CI installs it).
That is a permitted, stated skip, so the verdict stays PASS.

## Skipped tests (61, all `skipped 'discord.py not installed'`)

- RequestLoopTest (29): a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes, a_failed_lock_read_does_not_hold_the_request_back,
  a_full_request_landing_during_the_take_of_a_lean_one_is_kept, a_lean_request_starts_a_lean_drive_and_any_other_a_full_one,
  a_leftover_and_a_newer_request_start_one_full_drive, a_leftover_of_a_dead_bot_starts_its_drive_once,
  a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone, a_leftover_of_a_running_process_is_left_alone,
  a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered, a_method_runs_by_dotted_name,
  a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs, a_request_is_removed_then_started_once,
  a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken, a_request_that_vanishes_before_the_remove_starts_nothing,
  a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock,
  a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable, a_taken_file_not_named_for_a_pid_is_skipped,
  a_waiting_leftover_survives_until_the_hold_ends, a_write_alive_failure_still_takes_every_request,
  an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover, an_unreadable_leftover_is_logged_and_the_sweep_goes_on,
  an_unserved_projects_leftover_is_left_in_place, an_unserved_request_is_left_alone, booted_covers_a_request_on_the_first_sweep_only,
  concurrent_recoveries_of_one_leftover_start_one_drive, duplicate_and_symlinked_boards_are_served_once,
  one_failing_project_does_not_stop_the_next, unparseable_content_starts_with_source_unknown,
  write_alive_lists_resolved_dirs_atomically_and_control_sees_them
- DiscordTest (14): attachment_only_reply_is_saved_and_cited, button_press_records_the_option_text,
  button_without_a_question_id_answers_the_threads_current_item, delete_removes_the_thread_and_tolerates_missing_permission,
  deleting_an_item_archives_its_thread, expired_button_press_is_still_recorded,
  followed_items_button_is_refused_and_the_followups_button_records, followup_of_a_vanished_thread_opens_a_new_one,
  followup_reopens_the_archived_thread_and_asks_there, missed_returns_owner_messages_after_the_bots_last_one,
  oversize_attachment_is_noted_not_saved, other_people_and_other_channels_are_ignored, owner_reply_in_thread_records_answer,
  post_names_thread_and_adds_a_button_per_option
- SlashTest (6): a_filing_writes_no_backlog_and_starts_no_drive_itself, each_command_defers_runs_control_and_follows_up_publicly,
  real_control_files_refuses_a_repeat_and_reports_status, refusals_are_ephemeral_before_any_defer_and_run_nothing,
  reply_is_stdout_else_stderr_cut_to_the_limit, the_five_commands_and_their_options
- BootDriveTest (4): a_failing_project_does_not_stop_the_next, each_opted_in_project_starts_once_and_opted_out_never,
  returns_the_dirs_it_started, the_reason_logged_says_boot
- ProxyTest (4): client_sends_requests_through_the_proxy, delete_delay_comes_from_the_environment,
  no_proxy_without_one_set, proxy_comes_from_the_environment
- DriveHookTest (2): answer_does_nothing_when_the_project_did_not_opt_in, answer_starts_the_loop_when_the_project_opted_in
- StartupTest (1): heartbeat_first_boot_drives_before_the_request_loop
- DeferredDriveTest (1): a multi-line docstring case (`The bot half of the bot-to-loop chain ...`), skipped with the same
  cause; its name is split across lines in the verbose log.

## Commands not run

- `commands.acceptance` was not part of this suite. I started `python3 -m unittest discover -s tests/acceptance` in the
  scratch by mistake, in place of the `commands.unit` command. The call hit the 600 s `timeout` (exit 124) before finishing.
  That run was not the verdict. Its output was then overwritten by the correct unit run, so I have no record of its
  partial results beyond the first screen. No `FAIL:` or `ERROR:` lines were seen in that output before it was overwritten,
  but nothing was verified. Acceptance is run by acceptance-test, not by suite.
- No codegen (`commands.codegen` empty). No `commands.acceptanceSetup` (empty), so no setup export was needed. No `commands.shellSetup` (empty).
- `commands.build` and `commands.lint` were not run; `commands.unit` is set, so the fallback does not apply.

## Tree after run

`git status --porcelain` in the scratch is empty (exit 0). No codegen ran, so nothing could dirty the tree.

## Environment

- The repo declares no runtime version (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the tip).
  Installed: Python 3.12.3, via `run.sh`. Nothing to compare, so no mismatch is recorded.
- `discord.py` is not installed (REPO.md `## Tooling gaps`). Install command if wanted locally: `pip install discord.py`
  in a venv (`bot/requirements.txt`). The 61 skipped tests run in CI.
- A `ResourceWarning` (unclosed file) appears in the acceptance output (`tests/acceptance/test_checks_evidence.py:56`). It is
  outside this suite's verdict and was not checked further.

## Leftover processes

After the stray acceptance run, I checked for processes under my scratch path and found none. The `run.sh` processes
listed in `ps` belong to another project's review (`WOTR_Combat_Simulator` / `review-SGS-225`), so I did not touch them.

## Verdict
verdict: PASS
sha: 4dfa812e65c031cf70876d949215e42acc213759
environment: ok
