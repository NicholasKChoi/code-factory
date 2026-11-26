# ENG-149 implementer (7)

Ticket ENG-149, branch `eng-149-question-bot-only-one-board`, tip `a73ca01ba2d0987d926960c9d51391210e14e40c` (3 commits on the earlier tip `2df0e53`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-149-question-bot-only-one-board`. Corrective pass after Re-spec 1 (Q153 A). Status: **needs_review**.

## Files touched
- `scripts/question-bot.sh`: header (first line, `--only` and the deferral rule); `onlyfile=$state/bot.only` record; `stop()` removes it; `only_run()` (record counts only while the bot runs, else cleared); `start()` writes it after launch, on the matching-sig early return (writes for `--only`, removes otherwise), clears it on the service-restart path; `run_foreground` clears it; `start)` case: after the manual check and registration, `--respect-manual` without `--only` leaves a running `--only` bot alone (`running ...` line for the same board, `skipped:` line naming the served board for another).
- `commands/manage.md`, `commands/drive.md`, `commands/file.md`: the `skipped:` line from a running `--only` bot is success, no `issue:`, nothing under Needs you.
- `docs/guide.md`: auto-start sentence, "one process serves every registered board (or, after `start --only`, one board)", the `--only` paragraph with what ends the run, drive-request paragraph. (The `uninstall-service` passage and the "`start <board>` without `--respect-manual`" fix were already on the branch.)
- `CHANGELOG.md`: Unreleased entry extended with the deferral.
- `tests/acceptance/test_question_bot_only.py`: reworked (see Tests).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_question_bot*.py'`: 44 pass (existing question-bot tests unchanged, none edited). `test_allow_coverage.py`: 19 pass. `commands.unit` (bot/tests): 113 ok, 36 skipped (no discord.py locally).
- New file: 18 tests, `python3 -m unittest discover -s tests/acceptance -p test_question_bot_only.py` passes. Table rows are `subTest`s. Invariants: serves one board only; registry byte-identical (a registered entry with a missing file kept, precondition asserted before); replace / same-board running / different-board / plain-start-back as separate subTests; a manager auto-start leaves the bot alone (`skipped:` names the served board, registers the board, pid kept; same board prints running); no systemctl call from the deferral (unit installed after the `--only` start); the run ends by plain start, plain start without a board, forget, stop, bot dying (SIGKILL), and a plain start that finds the bot running with matching sig; a plain start via the service and a `run` start after a dead `--only` bot are not deferred to; refusal rows; usage rows; manual before refusal.
- Pre-existing tests edited: none.
- Spec-gate note 1 followed (each case its own subTest). Note 2 (usage message naming `--only`) already holds: the message reads `[--respect-manual] [--only] <QUESTIONS.md>`.

## Doc claims
- header: "a running --only bot is left alone ... until a plain start, forget, stop, or install-service ends the --only run, or the bot dies" - `question-bot.sh` case `start)` deferral, `stop()` clearing `$onlyfile`, `only_run`. `forget` with boards left runs `start`, which stops/replaces or, when the served set equals the registry, clears the record in the early return. install-service calls `stop`.
- guide: "A plain `start` (with or without a board), `forget` while boards remain, `stop`, and `install-service` end the run" - same code and tests (`test_the_deferral_ends_with_the_only_run`; install-service is not tested, only by reading `install_service` calling `stop`).
- skipped line text: "the bot serves only <board> (start --only), so <b> is served once a plain question-bot.sh start or stop ends the --only run" - script `start)`.

## Mutation checks
Ran in the `mutate-149` scratch (created with `checkout.sh scratch`, updated with the test file; nothing to provision: no codegen, no installs). `tree-record.sh` on the task checkout before the scratch and after all breaks (clean, committed state): hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, empty listing both times; scratch removed. Each break was reset with `git checkout -- scripts/question-bot.sh` and the runner printed the script diff clean. Runner: `/tmp/mut149/run.py` (outside the checkout).

Break (file `scripts/question-bot.sh`) -> test / own assertion that failed:
- `boards_list` uses registry (`if false`): `test_serves_the_named_board...` `served() == [other]`; replace-test subTests "--only replaces" (`assertNotEqual pid`).
- prune registry in the `--only` branch: byte-identical assertion in `test_serves_the_named_board...` and the 3 `assert_refused` tests (`bot-boards == before`, with the missing-file entry re-added first).
- add board to registry on `--only`: `test_an_unregistered_board_is_not_added` registry assertion.
- skip the early return when `--only` (rejected alternative of "running"): subTest "same --only board reports running" (`assertIn running`).
- sig records only that `--only` was used (not which board): subTest "a different --only board replaces the bot" (`assertNotEqual pid`).
- `--only` persists its board for later starts: subTest "a plain start serves every registered board again" (`assertIn started`), also `test_the_deferral_ends...` rows.
- refusal ahead of the manual check (rejected ordering): `test_a_manual_project_skips_before_the_refusal` returncode 0 != 1.
- refusal drops `uninstall-service`: the 3 refused tests, `assertIn uninstall-service`.
- refusal after the reachability probe: refused tests, `stub_calls == []` (reachable rows) and returncode 4 != 1 (unreachable row). The old `normal-shell:` assertion and the pid/sig assertion were deleted: no break fails either on its own (the probe break trips the exit code first; with a unit file, no path reaches the launch).
- refusal stops the bot first: refused tests, `bot_running()`.
- usage check skips `--only`: row `('--only',)`. Fixed-order parse (respect-manual first): row `('--only','--respect-manual')`. Fixed-order parse (only first): row `('--respect-manual','--only')`. Each fails on its own `usage:` assertion.
- missing-board check removed: `assertNotEqual returncode 0`; check made non-fatal and `start` run: `assertFalse(bot_running())`. The test now uses a nonexistent file in an existing dir (the earlier path failed in `realpath` and shadowed the check).
- manual check ignores `--only`: both order rows of the manual-skip test (`assertIn skipped`); skip without `exit 0`: `assertFalse(bot_running())`; `--only` always treated as manual: both rows of the non-manual start test (`served == [auto]`). The registry assertion in the manual-skip test and no-break assertions were deleted.
- deferral disabled: manager auto-start subTests and `test_the_deferral_makes_no_systemctl_call` (`assertIn skipped:`). Skipped line without the served board: `assertIn(other, skipped[0])`. Same-board branch broken: subTest "the served board reports running". Registration moved behind the deferral: `assertIn(third, registered())`. Skipped but then restarts: `pid` assertion. Deferral calls `service`: `stub_calls == []` in the unit-installed test. No record written: `len(skipped) == 1`.
- `stop()` keeps record: rows "plain start" and "plain start without a board" (`assertNotIn skipped:`). `only_run` ignores whether the bot runs: row "the bot dying". Both together: also row "stop". Early return leaves the record: `test_a_plain_start_that_finds...` and row "forget". Service-restart path keeps record: `test_a_plain_start_through_the_service_ends_the_run`. `run_foreground` keeps record: `test_a_bot_started_by_run...`.
- registry unfiltered: `served()` in every row of the ends-the-run test (stop and dying rows included). Plain start does not register: rows "plain start" and "forget" (`served()`). `--respect-manual` does not register: row "forget" and `test_a_plain_start_that_finds...` (`served()`).
- refusal also applies without `--only`: `test_a_plain_start_still_restarts_the_service`. The two secondary assertions there were deleted.
- Final no-op check: after the last edit to the test file, the affected breaks (respect-no-register, refusal-without-only) were rerun and fail on the named assertion.

## Build, lint, codegen
No `build` or `codegen` configured. `commands.lint`: exit 0 (shellcheck present). Branch diff stat reviewed; only the 7 files above.

## Invariants
- Merging stays gated: no `gh` call added. Plugin paths portable: no absolute path in commands. Rules agree: manage/drive/file describe the `skipped:` line; header and guide match the code. No owner answer lost: `forget`, `stop`, and the bot dying still end the run; the deferral only keeps the bot serving one board while the owner asked for it; the registration still happens so the run's end serves the board.

## Unverified assumptions
None added (the tests fake `bot/run.py` as before).

## Out-of-scope findings
- Stale bot processes from other test suites (pids 2593, 2889, `/tmp/cf-acceptance-*`) remain on the machine from earlier runs; not started by this pass.
- `install-service` ending an `--only` run is covered by reading `install_service` (it calls `stop`), not by a test.
