# ENG-059 implementer 1

Ticket ENG-059, branch eng-059-bot-start-drive-at-boot, tip 6077767041e6a49eaa2a4688bfeb290776be2ab9, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-059-bot-start-drive-at-boot (base origin/main ba7f9db). Status: needs_review.

## Files
- bot/run.py: module-level `start_boot_drives(boards)` beside `discovery_loop`; dedupes by project dir, skips non-`driveOnAnswer`, per-project try/except with `log.exception`, calls `start_drive(project, "bot boot", "--from-answer")`. `on_ready` calls it once after the board loop (past the `router.syncs` guard), before the `discovery_loop` task. Docstring sentence added.
- bot/tests/test_discord.py: `BootDriveTest` (3 tests) and `from unittest import mock`.
- docs/guide.md: CRON node, discovery paragraph, driveOnAnswer paragraph.
- commands/manage.md: Fresh-session loop sentence.
- CHANGELOG.md: Unreleased entry.

## Tests
`python3 -m unittest discover -s bot/tests`: 74 run, OK, 21 skipped. discord.py is not installed and no pip exists, so BootDriveTest skips in that run. I ran it separately (/tmp/run059.py, stubbing the `discord`, `discord_transport`, `slash`, `intake` modules): 3 of 3 pass.
- starts_once_and_opted_out_never: opted-in projects a and b share a state dir, plus an opted-out project and a duplicate board for a. The stub receives exactly `--from-answer <a>` and `--from-answer <b>`.
- failing_project_does_not_stop_the_next: `run.start_drive` patched to raise on the first call; the second is still called and the helper returns.
- reason_logged_says_boot: drive-loop.log line contains `bot boot: drive-loop --from-answer <project>`.
No pre-existing test edited.

## Doc claims
- run.py docstring: "At startup the bot also starts a drive pass for each project with driveOnAnswer." (`start_boot_drives`)
- guide.md: "The bot also starts a drive at boot (see `driveOnAnswer` below)."; "Each answer, and each bot start, then starts `scripts/drive-loop.sh` (a boot start waits the same one-minute debounce before its first pass),". The debounce is stated in manage.md Fresh-session loop ("waits a minute"); I did not re-read drive-loop.sh.
- guide.md CRON node: "bot: at boot, and hourly when a discovery scanner is due".
- manage.md: "and for each such project when the bot starts."
- CHANGELOG entry.

## Mutation checks (all in bot/run.py `start_boot_drives`, undone by git checkout)
- Dedupe by state dir: both the failing-project test and the starts-once test failed on list-differs assertions.
- Opt-in check replaced with `True`: starts-once test failed (the opted-out project was started).
- Dedupe removed: starts-once test failed (duplicate line).
- Reason changed to "restart": reason test failed on the missing ` bot boot:` text.
- try/except narrowed to KeyError: the failing-project test errored with the OSError.

## Build/lint
No codegen or build. `py_compile` passes on bot/*.py and bot/tests/*.py. I did not run the full `commands.lint` (shellcheck unrelated to the change) or the acceptance suite. The diff is 4 non-test files plus the test file; no tool-made changes.

## Invariants
- Sync path and answer routing are unchanged.
- manage.md and guide.md both state the boot start.
- The `on_ready` call sits after the `router.syncs` guard, so a reconnect starts no second round.

## Unverified assumptions added
None beyond the ticket's. The stub script stands in for `drive-loop.sh`.

## Out-of-scope findings
None.
