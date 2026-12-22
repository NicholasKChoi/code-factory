# Suite report: batch ENG-268-ENG-268 (CI-parity unit gate)

## Run

- Top-of-stack SHA: `73e0a6907ee5c6d3c51246a4614a52dff41321ec` (branch `eng-268-migration-020`)
- Scratch checkout: `suite-ENG-268-ENG-268` (created with `checkout.sh scratch`, exit 0), removed after this report.
- Command: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through `scripts/run.sh` in the scratch checkout.
- `commands.codegen` and `commands.acceptanceSetup` are empty, so the unit command ran alone (no setup or codegen step).
- Log: `/tmp/suite-scratch/suite-ENG-268-ENG-268/unit.log` (outside the checkout and `worktreeRoot`).
- Diagnostic rerun with `-v` to read the skip causes: `/tmp/suite-scratch/suite-ENG-268-ENG-268/unit-v.log`. Same result.
- `commands.build` and `commands.lint` were not run, since `commands.unit` is set.

## Result

Summary line: `Ran 163 tests in 7.153s` / `OK (skipped=66)`, exit 0.

No failures, no errors.

## Skipped tests (66)

All 66 skips have one cause: `discord.py not installed`. The `discord` module is absent in the scratch runtime (`python3 -c 'import discord'` raises `ModuleNotFoundError`). `REPO.md` `## Tooling gaps` names this prerequisite as not installed in a fresh sandbox, and says the discord bot tests skip locally and run in CI (which installs `bot/requirements.txt`). This is a permitted, stated cause, so the verdict stays PASS.

Skipped, by class in `bot/tests/test_discord.py` (count, then the tests):

- `BootDriveTest` (4): test_a_failing_project_does_not_stop_the_next; test_each_opted_in_project_starts_once_and_opted_out_never; test_returns_the_dirs_it_started; test_the_reason_logged_says_boot
- `DiscordTest` (15): test_attachment_only_reply_is_saved_and_cited; test_button_press_records_the_option_text; test_button_without_a_question_id_answers_the_threads_current_item; test_delete_removes_the_thread_and_tolerates_missing_permission; test_deleting_an_item_archives_its_thread; test_expired_button_press_is_still_recorded; test_followed_items_button_is_refused_and_the_followups_button_records; test_followup_of_a_vanished_thread_opens_a_new_one; test_followup_reopens_the_archived_thread_and_asks_there; test_missed_returns_owner_messages_after_the_bots_last_one; test_other_people_and_other_channels_are_ignored; test_oversize_attachment_is_noted_not_saved; test_owner_reply_in_thread_records_answer; test_post_message_goes_to_the_channel_pinging_only_the_owner; test_post_names_thread_and_adds_a_button_per_option
- `DriveHookTest` (2): test_answer_does_nothing_when_the_project_did_not_opt_in; test_answer_starts_the_loop_when_the_project_opted_in
- `PluginCmdTest` (3): test_a_launch_that_finds_no_file_raises_a_directory_counting_as_none; test_lock_sh_returns_the_sh_then_the_py_added_beside_it; test_start_drive_runs_the_sh_then_the_py_added_beside_it_detached
- `ProxyTest` (4): test_client_sends_requests_through_the_proxy; test_delete_delay_comes_from_the_environment; test_no_proxy_without_one_set; test_proxy_comes_from_the_environment
- `RequestLoopTest` (29): the request-sweep tests (recovery of leftovers, lean and full requests, boot coverage, duplicate boards, unparseable content, write_alive, and related cases)
- `SlashTest` (6): test_a_filing_writes_no_backlog_and_starts_no_drive_itself; test_each_command_defers_runs_control_and_follows_up_publicly; test_real_control_files_refuses_a_repeat_and_reports_status; test_refusals_are_ephemeral_before_any_defer_and_run_nothing; test_reply_is_stdout_else_stderr_cut_to_the_limit; test_the_six_commands_and_their_options
- `StartupTest` (2): test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport; test_heartbeat_first_boot_drives_before_the_request_loop
- `DeferredDriveTest` (1): "The bot half of the bot-to-loop chain, joined to the loop half"

Total: 4 + 15 + 2 + 3 + 4 + 29 + 6 + 2 + 1 = 66. The verbose log has 66 `skipped 'discord.py not installed'` lines and no other skip reason.

## Environment

- Declared runtime files: none in the scratch checkout (no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `go.mod`). Nothing to compare.
- Installed: Python 3.12.3 (`python3 --version`). Declared: none.
- Mismatch: no.
- Parity note: CI installs `bot/requirements.txt` (discord.py), so CI runs the 66 discord tests that skip here. This gate did not exercise them. Installing discord.py in a venv (via `commands.shellSetup`) would run them locally; that was not done, since `REPO.md` names the gap.

## Tree state

`git status --porcelain` after the run: empty (clean). No codegen ran.

## Failures

None.

## Verdict

verdict: PASS
sha: 73e0a6907ee5c6d3c51246a4614a52dff41321ec
environment: ok
