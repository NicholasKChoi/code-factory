# Suite report: batch ENG-252-ENG-252 (suite-2)

Branch `eng-252-merge-qualify-open-automerge-py`, tip `724780bb3f8a1505700704f7641df6bd69747954`, base `main`.
Scratch checkout `suite-ENG-252-ENG-252` created at the tip SHA (`checkout.sh scratch`, exit 0), removed after the run.

## Commands

- `commands.shellSetup`: empty. No setup needed.
- `commands.codegen`: empty. Not run.
- `commands.acceptanceSetup`: empty. Not run.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), run through `${CLAUDE_PLUGIN_ROOT}/scripts/run.sh` in the scratch. Output in `/tmp/scratchpad.TTLrCE/suite-ENG-252-ENG-252/unit.log`. A second verbose run of the same command (`discover -v`) is in `unit-verbose.log` in the same directory, used only to list the skips.
- The unit run was prefixed with `python3 --version &&` in the same `run.sh` call to record the runtime. The unit command itself ran unchanged.

## Result

`Ran 160 tests in 7.052s`, `OK (skipped=63)`, exit 0.

## Skipped tests

All 63 skips are in `bot/tests/test_discord.py` and carry the same cause: `discord.py not installed`. The cause is a permitted, stated one: `REPO.md` `## Tooling gaps` names `discord.py` as absent in a fresh sandbox, and says the discord bot tests skip locally and run in CI, which installs it. Listed by class:

- `BootDriveTest` (4): test_a_failing_project_does_not_stop_the_next, test_each_opted_in_project_starts_once_and_opted_out_never, test_returns_the_dirs_it_started, test_the_reason_logged_says_boot
- `DiscordTest` (15): test_attachment_only_reply_is_saved_and_cited, test_button_press_records_the_option_text, test_button_without_a_question_id_answers_the_threads_current_item, test_delete_removes_the_thread_and_tolerates_missing_permission, test_deleting_an_item_archives_its_thread, test_expired_button_press_is_still_recorded, test_followed_items_button_is_refused_and_the_followups_button_records, test_followup_of_a_vanished_thread_opens_a_new_one, test_followup_reopens_the_archived_thread_and_asks_there, test_missed_returns_owner_messages_after_the_bots_last_one, test_other_people_and_other_channels_are_ignored, test_oversize_attachment_is_noted_not_saved, test_owner_reply_in_thread_records_answer, test_post_message_goes_to_the_channel_pinging_only_the_owner, test_post_names_thread_and_adds_a_button_per_option
- `DeferredDriveTest` (1): the bot half of the bot-to-loop chain, joined to the loop half (test id as printed in the verbose log, truncated by its docstring)
- `DriveHookTest` (2): test_answer_does_nothing_when_the_project_did_not_opt_in, test_answer_starts_the_loop_when_the_project_opted_in
- `ProxyTest` (4): test_client_sends_requests_through_the_proxy, test_delete_delay_comes_from_the_environment, test_no_proxy_without_one_set, test_proxy_comes_from_the_environment
- `RequestLoopTest` (29): every test of the class in `bot/tests/test_discord.py`, covering leftover recovery, lean and full drives, lock waits, duplicate boards, and write-alive (the verbose log's `test_discord.RequestLoopTest.*` rows)
- `SlashTest` (6): test_a_filing_writes_no_backlog_and_starts_no_drive_itself, test_each_command_defers_runs_control_and_follows_up_publicly, test_real_control_files_refuses_a_repeat_and_reports_status, test_refusals_are_ephemeral_before_any_defer_and_run_nothing, test_reply_is_stdout_else_stderr_cut_to_the_limit, test_the_six_commands_and_their_options
- `StartupTest` (2): test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport, test_heartbeat_first_boot_drives_before_the_request_loop

These tests did not run in this sandbox. CI installs `discord.py` and runs them there; this suite does not verify them.

## Codegen and tree state

No codegen configured. `git status --porcelain` after the run: empty, so the tree is clean.

## Environment

- Declared runtime: none. The repo has no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod`, and `commands.shellSetup` is empty.
- Installed: Python 3.12.3 (`python3 --version`, via run.sh).
- Result: `environment: ok`. No install command needed.
- Note: `discord.py` is not installed, which causes the 63 skips above. This is the documented tooling gap, not a runtime mismatch.

## Failures

None.

## Verdict

verdict: PASS
sha: 724780bb3f8a1505700704f7641df6bd69747954
environment: ok
