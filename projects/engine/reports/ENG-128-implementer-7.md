# ENG-128 implementer report (7)

- Ticket: ENG-128 (question-bot start: unreachable service exits 4; `questionBot: manual`)
- Branch: eng-128-question-bot-start-unreachable-and-manual
- Tip: fba43cc54cd881d5f43d5b2cf1da6b0fea120352 (one commit on origin/main 9920532)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-128-question-bot-start-unreachable-and-manual
- Checkout call: `checkout.sh task ... origin/main` printed `reused ... 9920532` (warned about uncommitted changes). The checkout had no `origin/<branch>` ref, so the own-commit check was skipped as common.md allows.

## Review of the interrupted pass

The uncommitted work covered `scripts/question-bot.sh`, both templates, migration 010, and a refactor of the test base class. I checked it against Scope 1 to 4 and kept it as it was. I added the rest: `commands/manage.md`, `docs/guide.md`, `CHANGELOG.md`, both new test files, and a `cwd=` parameter on `BotCase.script`.

## Files touched

- scripts/question-bot.sh: `start` checks for a running bot first. Then, when the unit file is present, it probes with `show-environment`: on failure it prints `normal-shell:` and the restart command and exits 4; on success it checks `is-enabled` and either restarts the service or falls through to today's path. Also adds the `--respect-manual` option, the `manual_project` reader, exit codes in the header, and usage output equal to the header comment.
- migrations/010-question-bot-mode.sh: inserts `questionBot: auto` with its comment lines after the maxOpenQuestions block, else after driveOnAnswer, else after questionBoard, else before the closing `---`.
- templates/PROJECT.md: `questionBot: auto` with its comment.
- templates/REPO.md: `stateVersion: 10`.
- commands/manage.md: the Question board Bot step calls `start --respect-manual`. A `normal-shell:` command goes under Needs you and is not logged as an `issue:`. A skip is success.
- docs/guide.md: step 3 now covers `questionBot`, and the systemd paragraph covers exit 4, `normal-shell:`, `forget`, and Needs you or a handoff.
- CHANGELOG.md: one Unreleased entry.
- tests/acceptance/test_question_bot_service.py (new): the script cases, using a `systemctl` stub.
- tests/acceptance/test_question_bot_mode_migration.py (new): migration 010.
- tests/acceptance/test_question_bot_stale.py: shared setup split into `BotCase`; `script()` gains `cwd=`.

## Tests

- `python3 -m unittest test_question_bot_service`: 10 pass.
- `python3 -m unittest test_question_bot_mode_migration`: 4 pass.
- `test_task_clones_migration test_allow_coverage test_upgrade_auto_migration test_question_bot_stale`: 62 pass. This includes the check that stateVersion equals the highest migration, and allow coverage for `question-bot.sh start *`.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK (37 skipped because discord.py is absent, as REPO.md Tooling gaps says).

Each spec file was run alone from `tests/acceptance` with `timeout 300 python3 -m unittest <module>` (no `acceptanceSetup`). I did not run the whole `commands.acceptance` suite; that run belongs to acceptance-test.

Invariants the tests encode:
- Unreachable manager, no bot running: exit 4; a `normal-shell:` line followed by `systemctl --user restart code-factory-bot.service`; the board stays registered; no bot holds the lock; restart is never called.
- Unreachable manager, stale bot running: exit 4; the bot keeps running with the same pid and signature files; both boards stay registered.
- A matching bot running: `running`, exit 0, even when unreachable (the running check comes before the probe).
- `forget` with boards left: the board is removed, exit 4 with the same lines, no bot starts.
- Disabled unit while reachable: own copy, `started (pid`.
- Enabled unit: the stub records `--user restart`, output says `started by systemd`, and no own copy holds the lock.
- `--respect-manual` with `manual` plus a trailing comment, read from the board's directory while the cwd says auto: exit 0, a skip line, the board is not registered, no bot starts.
- One table with four rows (auto; no PROJECT.md; no field; manual without the option), run with a manual PROJECT.md in the cwd: each row starts the bot.
- `--respect-manual` with no board: nonzero exit with `usage:`.
- No arguments: stderr equals the header comment lines exactly, names `--respect-manual`, and has the exit 4 text.
- Migration: four rows for the insertion point (cap, drive, board, bare), each expecting exactly `before[:at] + FIELD + before[at:]`, so no other line changes. FIELD is read from the template. An existing `questionBot: manual` is left as it is; a second run leaves files byte-identical; no projects and an empty `projects/` both exit 0; the headers are within the first five lines.

The stub models an unreachable manager by failing both `show-environment` and `is-enabled`, as a real one does.

## Pre-existing tests edited

- `tests/acceptance/test_question_bot_stale.py`: shared setup moved into a `BotCase` base, which `StaleBotCase` now subclasses, and `script()` gained an optional `cwd=`. No test or assertion changed. Scope 7 allows extending this file or adding a sibling.

## Doc claims (each reread against the code)

- question-bot.sh header: "with --respect-manual, when the PROJECT.md beside the board sets questionBot: manual, register and start nothing". Source: `case start)` checks `manual_project "$(dirname "$b")/PROJECT.md"` before `grep ... >> "$boards"`, then `exit 0`.
- Header: "Exit codes of start, and of forget while boards remain: 0 started, already running, or skipped; 1 failure; 4 the service is installed but this session cannot reach the systemd user manager, so nothing was started or stopped: a normal-shell: line, then the command to run from a shell outside Claude Code." Source: `start()` probe branch (`exit 4`); `forget` calls `start` when `-s $boards`; the other failures are `exit 1`.
- templates/PROJECT.md: "auto: the manager starts the bot; manual: the owner runs the bot and the manager never starts it". Source: manage.md Bot passes `--respect-manual`. drive.md and file.md still start the bot without the option; making them honor `manual` is out of scope per the ticket.
- manage.md Bot: "When `PROJECT.md` sets `questionBot: manual`, it prints a skip line and exits 0: the owner runs the bot, and the skip is success (no `issue:`, nothing under Needs you)." Source: the skip path `echo "skipped: ..."; exit 0`.
- manage.md: "When its output holds a `normal-shell:` line (exit 4: the bot runs as a systemd service this session cannot reach), put the command after that line under Needs you, to run from a shell outside Claude Code (Mode `drive`, Handoffs files it), and log no `issue:`." Source: the `start()` exit 4 branch. Handoffs at manage.md already lists "a `normal-shell:` or cleanup command".
- guide.md step 3: "Every mode but `status` then starts the bot itself with `scripts/question-bot.sh start --respect-manual <board>`, unless `PROJECT.md` sets `questionBot: manual` (default `auto`): then the manager never starts it, and you run the bot yourself (`start <board>` without the option, or the service below)." Source: manage.md Bot plus the script skip. "Every mode" refers to manager modes, as the sentence already did.
- guide.md systemd paragraph: "A sandboxed session that cannot reach the systemd user manager starts nothing and exits 4 with a `normal-shell:` line, then `systemctl --user restart code-factory-bot.service` to run from a shell outside Claude Code (`forget` does the same while other boards remain); the manager puts that command under Needs you, as a handoff item in a drive pass." Source: the `start()` probe branch and the `forget` arm.
- CHANGELOG entry: summarizes the claims above.
- Code comment: "is-enabled fails the same way for a disabled unit and an unreachable manager, so probe first." Source: the `service()` contract and the ticket's Context.

## Pinned outputs

None.

## Mutation checks

All breaks ran in scratch `mutate-ENG-128`, created with `checkout.sh scratch ... mutate-ENG-128 <branch> <branch>` at fba43cc. The task checkout had no uncommitted state, so nothing was copied in and no provisioning was needed (stdlib python, bash, shellcheck). A runner at /tmp/eng128-mut/mutate.py applied one break at a time, ran the test, then ran `git checkout -- <file>` and `git diff --exit-code`. Every reset was clean.

Task checkout state before and after: `git status --porcelain --untracked-files=all` was empty both times, and the tracked-diff hash was e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 both times. They match. The scratch was then removed.

Each break below gives the location, then the assertion that failed. `qb` is scripts/question-bot.sh and `mig` is migrations/010-question-bot-mode.sh.

- **Base behavior** (qb:135, the new block replaced with the old `if service; then restart` block): the no-bot, stale, and forget tests fail in `assert_unreachable` (the returncode check: 0 for the own copy, 1 when stale).
- **Probe skipped** (qb:137, `if false`), no-bot test: `assert_unreachable`, returncode.
- **Exit 1 instead of 4** (qb:139), stale test: `assert_unreachable`, returncode.
- **Command without the `normal-shell:` prefix** (qb:138), no-bot test: `assert_unreachable`, the normal-shell line count.
- **Wrong command** (qb:139, `--user start`), no-bot test: `assert_unreachable`, the next-line equality.
- **Board unregistered on exit 4** (qb:139), no-bot test: `registered() == [board]`.
- **Bot lock held on exit 4** (qb:139, a setsid flock), no-bot test: `assertFalse(bot_running())`.
- **Restart called on exit 4** (qb:139), no-bot test: `assertNotIn(restart, stub_calls())`.
- **`stop` before exit 4** (qb:139), stale test: `assertTrue(bot_running())`.
- **Signature written before exit 4** (qb:139), stale test: the pid and signature equality.
- **Probe moved ahead of the running check** (qb:127, rejected ordering), matching test: `assertIn("running", start())`.
- **forget's grep removes nothing** (qb:277), forget test: `registered() == [other]`.
- **Bot lock held on exit 4** (qb:139), forget test: `assertFalse(bot_running())`.
- **Exit 1** (qb:139), forget test: `assert_unreachable`, returncode.
- **Probe uses `is-enabled`** (qb:137; rejected alternative: conflate disabled with unreachable), disabled test: `start()` returncode (exit 4).
- **Disabled unit treated as enabled** (qb:142), disabled test: `startswith("started (pid")`.
- **Enabled unit takes the own-copy path** (qb:142), enabled test: `startswith("started by systemd")`.
- **`start` instead of `restart`** (qb:143), enabled test: `assertIn(restart, stub_calls())`.
- **Own copy started too, `return` dropped** (qb:145), enabled test: `assertFalse(bot_running())`.
- **Never manual** (qb:256), manual test: `assertIn("skipped")`.
- **Field read from cwd** (qb:256, `manual_project PROJECT.md`; rejected alternative): the manual test (`skipped`) and the not-manual rows auto, no PROJECT.md, and no field (`startswith("started")`).
- **No trailing comment allowed** (qb:107), manual test: `assertIn("skipped")`.
- **Skip exits 1** (qb:257), manual test: returncode.
- **Board registered before the manual check** (qb:256), manual test: `assertNotIn(board, registered())`.
- **Bot lock held on skip** (qb:258), manual test: `assertFalse(bot_running())`.
- **Any `questionBot` value counts as manual** (qb:107): row auto, startswith.
- **Missing PROJECT.md counts as manual** (qb:256): row no PROJECT.md, startswith.
- **Missing field counts as manual** (qb:108): row no field, startswith.
- **Option ignored** (qb:256, the field read without the option; rejected alternative): row manual without the option, startswith.
- **`start; exit 1`** (qb:260): all four rows, returncode.
- **Usage check dropped** (qb:251), usage-error test: `assertIn("usage:")`.
- **Usage check exits 0** (qb:251), usage-error test: returncode.
- **Old `sed -n '2,14p'` range** (qb:282), usage test: equality with the header (cut).
- **`sed -n '2,21p'`** (qb:282, includes the code line), usage test: equality with the header.
- **Header without `--respect-manual`** (qb:4), usage test: `assertIn("--respect-manual")`.
- **Header without exit codes** (qb:15), usage test: `assertRegex(r"\b4 ")`.
- **`*)` exits 0** (qb:282), usage test: returncode.
- **No continuation skip** (mig:33): row cap.
- **No driveOnAnswer anchor** (mig:36): row drive.
- **No questionBoard anchor** (mig:36): row board.
- **Fallback after the opening `---`** (mig:39): row bare.
- **Existing field overwritten** (mig:53): `read(kept) == manual`.
- **Only `questionBot: manual` counts as set** (mig:53; rejected alternative, matching on the value instead of the key): the second-run byte-identical check.
- **No projects exits 1** (mig:43): the first `run_migration`.
- **Empty `projects/` exits 1** (mig:43): the second `run_migration`.
- **`required: yes`** (mig:2): assertIn `required: no`.
- **`unattended: no`** (mig:3): assertIn `unattended: yes`.

I deleted assertions that no break could fail on their own:
- `bot_running` and `registered` in the not-manual rows (both follow from `started`).
- `registered` and `bot_running` in the usage-error test (no board was given).
- `bot_running` in the disabled test (implied by `started (pid`).

I also changed the stub to log in on both `start` and `restart`, so the restart-call assertion can fail on its own.

## Codegen, build, lint

- Codegen and build: not set.
- `commands.lint`: exit 0, with shellcheck present (/usr/bin/shellcheck). `bash -n` and `shellcheck -S warning` were also run directly on the two scripts; both clean.

## Invariant check

- **State upgrades are never skipped**: migration 010 plus `stateVersion` 10; the test_task_clones_migration check passes.
- **Rules agree across agents**: manage.md Bot, manage.md Handoffs (already covers `normal-shell:`), and guide.md agree with exit 4. drive.md and file.md show the script's message on failure; the exit 4 stdout reads sensibly there.
- **No owner answer is lost**: `bot/` is unchanged; exit 4 leaves boards registered; a skip registers nothing.
- **Merging stays gated**: no `gh pr` call was added.
- **Plugin paths stay portable**: manage.md keeps `${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh`.

## Unverified assumptions

None added. The stub fakes exactly the three behaviors the ticket already lists (`show-environment`, `is-enabled`, and `restart` logging in).

## Out-of-scope findings

- When the probe succeeds, the unit is disabled, and a bot is running, `start` keeps today's exit 1 with the message "the bot runs as the systemd service ..., which this session cannot reach" (scripts/question-bot.sh:149-151). With the new probe that path means the manager is reachable and the unit is disabled, so the wording is now inaccurate. The ticket keeps today's behavior there, so I left it.
- `commands/drive.md` and `commands/file.md` still start the bot without `--respect-manual`, as the ticket specifies.

## Process note

Twice I edited files (docs/guide.md, test files) with a `python3 - <<EOF` heredoc instead of the Edit tool, against common.md Shell commands. The results are as intended and are in the diff.

## Status

needs_review
