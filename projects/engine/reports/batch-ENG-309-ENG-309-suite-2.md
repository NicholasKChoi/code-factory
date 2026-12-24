# Suite report: batch ENG-309 (ENG-309 through ENG-309)

## Run

- Scratch checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-309-ENG-309` at `b3c9e21ddc2cc6d1495711328ad4f59df9e8e3ea` (branch `eng-309-port-drive-loop`, top of stack).
- `commands.shellSetup`, `commands.codegen`, and `commands.acceptanceSetup` are all empty, so the run was `commands.unit` alone.
- Command: `python3 -m unittest discover -s bot/tests`, run through `run-command.py` in the scratch.
- Log: `/tmp/suite-ENG-309-ENG-309/unit.log` (outside the checkout).
- Full-command result: `Ran 163 tests in 7.115s`, `OK (skipped=66)`, exit 0.
- `git status --porcelain` after the run: empty (clean tree).

## Skipped tests

All 66 skips are in `bot/tests/test_discord.py`, each with the cause `discord.py not installed` (`ModuleNotFoundError: No module named 'discord'` in this sandbox). `REPO.md` `## Tooling gaps` names `discord.py` as absent in a fresh sandbox and states that the discord bot tests skip without it locally and run in CI, which installs it (`bot/requirements.txt`). No `commands.shellSetup` or `commands.acceptanceSetup` export provides it, so this is the permitted, stated cause and the verdict stays PASS.

Skipped by class (every name is listed in the run's verbose output; the classes are):

- `BootDriveTest` (4): `test_a_failing_project_does_not_stop_the_next`, `test_each_opted_in_project_starts_once_and_opted_out_never`, `test_returns_the_dirs_it_started`, `test_the_reason_logged_says_boot`
- `DiscordTest` (17): attachment, button, thread, delete, archive, followup, missed-message, owner-reply, and post tests
- `DriveHookTest` (2): `test_answer_does_nothing_when_the_project_did_not_opt_in`, `test_answer_starts_the_loop_when_the_project_opted_in`
- `PluginCmdTest` (3): `test_a_launch_that_finds_no_file_raises_a_directory_counting_as_none`, `test_lock_sh_returns_the_sh_then_the_py_added_beside_it`, `test_start_drive_runs_the_sh_then_the_py_added_beside_it_detached`
- `ProxyTest` (4): `test_client_sends_requests_through_the_proxy`, `test_delete_delay_comes_from_the_environment`, `test_no_proxy_without_one_set`, `test_proxy_comes_from_the_environment`
- `RequestLoopTest` (27): the request-loop, leftover-recovery, lock-hold, and board-serving tests, including `test_unparseable_content_starts_with_source_unknown` and `test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them`
- A `DeferredDriveTest` case (the bot-to-loop chain test; the name is truncated in the runner output): `discord.py not installed`
- `SlashTest` (6): `test_a_filing_writes_no_backlog_and_starts_no_drive_itself`, `test_each_command_defers_runs_control_and_follows_up_publicly`, `test_real_control_files_refuses_a_repeat_and_reports_status`, `test_refusals_are_ephemeral_before_any_defer_and_run_nothing`, `test_reply_is_stdout_else_stderr_cut_to_the_limit`, `test_the_six_commands_and_their_options`
- `StartupTest` (2): `test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport`, `test_heartbeat_first_boot_drives_before_the_request_loop`

Note for the owner: these 66 skips cover the bot's drive-loop request handling and startup, which this batch ports. Locally they did not run. The verdict relies on CI, which installs `discord.py`, running them. This is a coverage gap in this sandbox, not a failure.

## Environment

- The repo declares no runtime version: no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the checkout root, and `commands.shellSetup` is empty.
- Installed: Python 3.12.3 (`python3 --version`). Declared: none. Result: `environment: ok`.
- `discord.py` is not installed in the sandbox (see Skipped tests). Install command, if the owner wants the skipped tests to run locally: `pip install -r bot/requirements.txt` inside a venv (the sandbox lacks `python3-venv`, per `REPO.md` `## Tooling gaps`).

## Result

PASS. No failures. No `## Required fixes` (no stale-test or impl-defect tasks). Only the unit command ran, so `commands.lint` and `commands.acceptance` were not part of this suite gate.

## Verdict
verdict: PASS
sha: b3c9e21ddc2cc6d1495711328ad4f59df9e8e3ea
environment: ok
