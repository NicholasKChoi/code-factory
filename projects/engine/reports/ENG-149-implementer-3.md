# ENG-149 implementer report (3)

Ticket ENG-149, branch `eng-149-question-bot-only-one-board`, tip `2df0e537fee42985d277ffaddbf0ccfd9ed6180d`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-149-question-bot-only-one-board`. Status: **needs_review**.

## Files touched
- `scripts/question-bot.sh`: `--only` parsing (either order with `--respect-manual`, usage error without a board), `only_board` global, `boards_list` takes the served list from it and skips the registry rewrite, service refusal in `start` right after `boards_list` (settings check) and before the already-running return; header/usage updated. A manual project skips in the `start)` case first, so skip wins over the refusal.
- `docs/guide.md`: `--only` in the command block and a paragraph; "without the option" reworded to "without `--respect-manual`"; service paragraph says `--only` is refused while the unit is installed.
- `CHANGELOG.md`: Unreleased entry.
- `tests/acceptance/test_question_bot_only.py`: 12 tests on `ServiceCase`; fake bot records its arguments to `$BOT_ARGS`.

## Tests
- New file: `python3 -m unittest discover -s tests/acceptance -p test_question_bot_only.py`, 12 pass. All `test_question_bot*.py` (38, includes Usage test) pass. `bot/tests` 113 OK (36 skipped, no discord.py).
- Invariants encoded: served list is only the named board; registry byte-identical (no add, prune, or loss of a vanished-file entry); same `--only` keeps pid, different `--only` or plain start replaces the bot; manual project skips in either order and before the refusal; usage error and missing board start nothing; refusal with enabled, disabled, and unreachable unit makes no systemctl call and leaves bot and registry untouched; plain start still restarts the service.
- Pre-existing tests edited: none. Pinned outputs: none.
- Not a Bug ticket; no regression-at-base run.

## Doc claims
- CHANGELOG/guide/header claims: `start --only` serves one board, leaves registry alone (`boards_list` `only_board` branch), combines with `--respect-manual` in either order (parse loop), exits 1 naming `uninstall-service` while the unit is installed (`start`, refusal block).
- guide: "`start --only <board>` replaces a running bot ... a later plain `start` goes back to every registered board" (sig covers the list; test_replaces_a_running_bot...).

## Mutation checks
Ran in `mutate-149` scratch (no provisioning needed: stdlib only), via `/tmp/mut149.py`, each reset and `git diff --exit-code` clean. tree-record on the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both, empty status listing; match.
- `boards_list` use registry (`if false`): 4 tests fail (e.g. named-board-and-byte-identical, at `served()` assertion). Rejected alternative: registry list.
- prune/truncate registry on `--only`: byte-identical test fails.
- register on `--only` (`echo >> $boards`): unregistered-not-added test fails.
- sig ignores the board list (`botTree` only): replace-and-go-back test fails.
- refusal removed: 3 refused-with-unit tests fail.
- refusal applied to plain start too: `test_a_plain_start_still_restarts_the_service` fails.
- usage check skips `--only`: `test_without_a_board_path...` fails.
- `--respect-manual` ignored with `--only`: both manual-skip tests fail.
- parse loop accepts only `--respect-manual`: order tests fail.
- missing board check removed (`realpath -m`): `test_missing_board_file...` fails (bot starts).

## Codegen, build, lint
No codegen or build. `bash -n` and `shellcheck -S warning` on the script clean; py_compile on the new test clean.

## Invariants
Merging stays gated: script change only. No owner answer is lost: `bot/` untouched; plain start path unchanged.

## Unverified assumptions added
none.

## Out-of-scope findings
`status` still prints the registry during an `--only` run (stated out of scope). A `start --only` run leaves a sig that a later plain `start` replaces; a service-managed restart (`run`) after reboot serves the registry, not the `--only` board.
