# ENG-149: Let `question-bot.sh start --only` serve one named board for a run

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**`); No owner answer is lost (the change restarts a running bot onto a different board set)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (`scripts/question-bot.sh`: option parsing in the `start)` case, board-list selection in `boards_list`, the installed-service refusal in `start`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Let a question-bot run serve only one named question board" (owner via session, 2026-11-22)

## Context

`question-bot.sh start` always serves every board in the registry (`$state/bot-boards`), so an owner who wants a bot for one project for a while has to `forget` the others and re-register them afterwards. `bot/run.py` already serves exactly the board paths it is given as arguments, so the change is in the script only. Without `--only` nothing about start, stop, forget, the service, or the registry changes.

## Scope

Edit `scripts/question-bot.sh` only, plus the docs and tests below.

- `start` accepts `--only` before the board path, in either order with `--respect-manual`. `--only` without a board path is a usage error (the same kind as `--respect-manual` without one). A board path that does not exist fails as it does today.
- With `--only`, the bot is started (or restarted) serving just that board. The registry is left untouched: the board is not added, and registered boards are neither removed nor pruned. `boards_list` still checks the settings file; it takes the served list from the named board instead of the registry.
- The `sig` the script compares and records covers the served set, so a repeated `start --only <same board>` while that bot runs reports running without a restart, a different `--only` board or a plain `start` (every registered board) replaces the bot, and a plain `start` after an `--only` run goes back to every registered board.
- `--respect-manual` keeps its meaning with `--only`: a project whose `PROJECT.md` sets `questionBot: manual` skips, registers and starts nothing.
- When the systemd service unit is installed, `--only` cannot be honored (the unit runs `question-bot.sh run`, which serves the registry). `start --only` then exits 1 with a message that says so and names `uninstall-service`, and starts, restarts, stops, and registers nothing; it does this before the systemd reachability probe, so it does not exit 4.
- Update the header comment (it is the usage text; the `Usage` test compares them) and the `question-bot.sh` passages in `docs/guide.md` ("Answering questions from Discord": the `start`/`stop`/`forget` block and the sentence that one process serves every registered board) to cover `--only`. Add an entry to `## Unreleased` in `CHANGELOG.md`.
- Tests: a new `tests/acceptance/test_question_bot_only.py` built on `BotCase`/`ServiceCase` (as `test_question_bot_service.py` does). Existing tests (`test_question_bot_service.py`, `test_question_bot_stale.py`, `test_question_bot_pid.py`, `test_question_bot_service_edges.py`) call `start` without the option and are unaffected; the `Usage` test keeps passing because it compares the usage output with the header.

**Out of scope:** changing `bot/run.py` or any `bot/` file; making `status` show the served board during an `--only` run (it keeps printing the registry); letting the service serve one board; a persistent per-project binding.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `start --only <board>` starts a bot that serves that board and no other, with other boards registered. A test asserts the board list handed to the bot process is only the named board; it fails if the registry list is used.
- [ ] After `start --only <board>`, the registry file is byte-identical to before: an unregistered board stays unregistered, and registered boards stay registered, including a registered board whose file no longer exists (a test fails if `--only` prunes or adds).
- [ ] A running bot serving every registered board is replaced by `start --only <board>`, and a following plain `start` replaces it again with every registered board. A repeated `start --only <same board>` reports running and keeps the same bot pid.
- [ ] `start --respect-manual --only <board>` for a project with `questionBot: manual` skips, starts nothing, and leaves the registry untouched; the same call for a non-manual project starts. Options work in either order.
- [ ] `start --only` without a board path, and with a missing board file, exit non-zero (the first with a `usage:` line) and start nothing.
- [ ] With the service unit installed (enabled or not, reachable or not), `start --only <board>` exits 1 with a message that names `uninstall-service`, makes no `systemctl` restart or start call, and does not change a running bot or the registry.
- [ ] `start` and `forget` without `--only` behave as before: the existing question-bot acceptance tests keep their assertions and pass.
- [ ] The usage output still equals the header comment, and the header and `docs/guide.md` describe `--only`.
- [ ] `commands.lint` passes (`bash -n`, `shellcheck -S warning` on the script).
- [ ] No INVARIANTS.md regressions

## Open questions

none
