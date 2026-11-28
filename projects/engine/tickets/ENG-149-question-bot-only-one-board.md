# ENG-149: Let `question-bot.sh start --only` serve one named board for a run

- **Type**: Feature
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**`, `commands/manage.md`); Rules agree across agents (`commands/manage.md`, `commands/drive.md`, `commands/file.md` describe what `start --respect-manual` does); Plugin paths stay portable (`commands/**`); No owner answer is lost (adjacent: the change restarts a running bot onto a different board set, and leaves boards unserved during an `--only` run)
- **Unverified assumptions**: none
- **LOC estimate**: 75 (`scripts/question-bot.sh`: option parsing in the `start)` case, board-list selection in `boards_list`, the installed-service refusal in `start`, the saved `--only` state and the `--respect-manual` deferral; about 15 lines of prose in `commands/manage.md`, `commands/drive.md`, `commands/file.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Let a question-bot run serve only one named question board" (owner via session, 2026-11-22); owner answer to board Q153 (A: a manager auto-start leaves a running `--only` bot alone)

## Context

`question-bot.sh start` always serves every board in the registry (`$state/bot-boards`), so an owner who wants a bot for one project for a while has to `forget` the others and re-register them afterwards. Every manager mode but `status`, and `drive`/`file`, run `question-bot.sh start --respect-manual <board>`, which today would restart an `--only` bot onto the registry at the next pass (one an answer to the `--only` board can start itself), so the owner decided (Q153) that this auto-start leaves a running `--only` bot alone until the owner ends the run. `bot/run.py` already serves exactly the board paths it is given as arguments, so no `bot/` file changes.

## Scope

Edit `scripts/question-bot.sh`, plus the prompts, docs, and tests below. Without `--only`, and with no `--only` bot running, nothing about start, stop, forget, the service, or the registry changes.

- **Option.** `start` accepts `--only` before the board path, in either order with `--respect-manual`. `--only` without a board path is a usage error (the same kind as `--respect-manual` without one), also when `--respect-manual` is the other option. A board path that does not exist fails as it does today.
- **Serving one board.** With `--only`, the bot is started (or restarted) serving just that board. The registry is left untouched: the board is not added, and registered boards are neither removed nor pruned. `boards_list` still checks the settings file; it takes the served list from the named board instead of the registry. The `sig` the script compares and records covers the served set, so a repeated `start --only <same board>` while that bot runs reports running without a restart, and a different `--only` board replaces the bot.
- **Saved `--only` state (owner answer Q153).** When `start --only` starts a bot, the script records, in a file beside `bot.signature` in the bot state dir (`$state`; the file name is the implementer's), that the running bot was started with `--only` and which board it serves. The record counts only while the bot it describes runs: `stop()` removes it with the pid and signature files, and any start that serves the registry leaves no record behind, including a plain `start` that finds the bot already running with a matching `sig` (possible when the registry holds only the `--only` board). A record left by a bot that died (reboot, kill) is ignored and cleared by the next start. A missing record means no `--only` run, which is every existing install's state, so no migration is needed.
- **The rule for what ends an `--only` run (respec 1).** While an `--only` bot runs:
  - `start --respect-manual <board>` without `--only` (what every manager pass, `drive`, and `file` run) leaves it alone: no stop, no restart, no `systemctl` call, also when the board set or the committed `bot/` code differs. The manual check runs first as today (a `questionBot: manual` project skips, registers nothing). Otherwise the board is registered as today, so the run's end serves it. When the board is the `--only` board, it prints the usual running line and exits 0. When it is another board, it prints a stdout line starting `skipped:` (the prefix `drive.md`, `file.md`, and `manage.md` already read) that names the board the bot serves and says that a plain `start` or `stop` ends the `--only` run, and exits 0.
  - Every other command that starts, restarts, or stops the bot ends the run as it does today: a plain `start` with or without a board (without `--respect-manual`) replaces the bot with every registered board; `start --only` (with or without `--respect-manual`) replaces it with its own board; `forget` runs a plain start (or stops when no board is left); `stop` and `install-service` stop it.
- **Service refusal.** When the systemd service unit is installed, `--only` cannot be honored (the unit runs `question-bot.sh run`, which serves the registry). `start --only` then exits 1 with a message that says so and names `uninstall-service`, and starts, restarts, stops, and registers nothing. It runs before the systemd reachability probe, so it does not exit 4, and after the `--respect-manual` manual check, so `start --respect-manual --only <board>` for a `questionBot: manual` project skips with exit 0 even with the unit installed.
- **Prompts that read `start --respect-manual` output.** Each statement below becomes untrue or incomplete; edit each to cover a `skipped:` line from a running `--only` bot (success, no `issue:`, nothing under Needs you; the board's items post, or its drive request is served, once the owner ends the `--only` run):
  - `commands/manage.md` "Bot" bullet: it says the start starts the bot or leaves it running only when it already serves this board, and that a skip line means `questionBot: manual`.
  - `commands/drive.md` exit-4 bullet and `commands/file.md` exit-4 bullet: each says a `skipped:` line means the project's `questionBot: manual` leaves starting the bot to the owner, and that any other exit 0 means the bot starts the drive.
- **Docs.** In `docs/guide.md` "Answering questions from Discord": the sentence that every mode but `status` starts the bot with `start --respect-manual` (it must say a running `--only` bot is left alone), the sentence that one background process serves every registered board, the `start`/`stop`/`forget` block and the `--only` paragraph (what ends an `--only` run), the parenthetical "`start <board>` without the option" (must not read as `--only`), and the service paragraph's "`question-bot.sh start` from a manager session restarts the service" passage (`--only` is refused while the unit is installed). In the same guide, the drive-request paragraph ("When no bot serves the project yet, the command starts the bot once ... unless `PROJECT.md` sets `questionBot: manual`") must cover a running `--only` bot for another board. The `run.py` table row ("serves every registered board") stays true of `run.py` and needs no change. The script's header comment (it is the usage text; the `Usage` test compares them), including its first line ("one process serves every registered board"), describes `--only` and the rule above. Add an entry to `## Unreleased` in `CHANGELOG.md`.
- **Tests.** A new `tests/acceptance/test_question_bot_only.py` built on `BotCase`/`ServiceCase` (as `test_question_bot_service.py` does), with table rows wrapped in `subTest` as the sibling tests do. A search of the question-bot tests found none that runs `start --respect-manual` while an `--only` bot runs or pins the `skipped:` line beyond the manual case, so existing tests (examples: `test_question_bot_service.py`, `test_question_bot_stale.py`, `test_question_bot_pid.py`, `test_question_bot_service_edges.py`, the `--respect-manual` cases in `test_question_bot_service.py`) keep their assertions; the `Usage` test keeps passing because it compares the usage output with the header. `tests/acceptance/test_allow_coverage.py` and `scripts/allow.sh` (`question-bot.sh start *`) cover the new form unchanged.

**Out of scope:** changing `bot/run.py` or any `bot/` file; making `status` show the served board during an `--only` run (it keeps printing the registry); letting the service serve one board; a persistent per-project binding; resuming an `--only` run after its bot dies.

## Diagrams

```mermaid
stateDiagram-v2
    [*] --> NoBot
    NoBot --> RegistryBot: start [board] / start --respect-manual board
    NoBot --> OnlyBot: start --only B (records B)
    RegistryBot --> OnlyBot: start --only B (records B)
    RegistryBot --> RegistryBot: start --respect-manual board (restarts on a changed board set or bot/ code, as today)
    OnlyBot --> OnlyBot: start --respect-manual X (no restart; registers X; skipped: line when X is not B)
    OnlyBot --> OnlyBot: start --only B again (running) / start --only C (restart, records C)
    OnlyBot --> RegistryBot: plain start [board] / forget with boards left (record cleared)
    OnlyBot --> NoBot: stop / forget of the last board / install-service (record cleared)
    OnlyBot --> NoBot: bot dies (record ignored, cleared by the next start)
    RegistryBot --> NoBot: stop
```

## Acceptance criteria

- [x] `start --only <board>` starts a bot that serves that board and no other, with other boards registered. A test asserts the board list handed to the bot process is only the named board; it fails if the registry list is used.
- [x] After `start --only <board>`, the registry file is byte-identical to before: an unregistered board stays unregistered, and registered boards stay registered, including a registered board whose file no longer exists. The test establishes before the action that the registry holds that entry and its file is missing, and fails if `--only` prunes or adds. (respec 1)
- [x] A running bot serving every registered board is replaced by `start --only <board>`; a repeated `start --only <same board>` reports running and keeps the same bot pid; a different `--only` board replaces the bot; a following plain `start` (without `--respect-manual`) replaces it again with every registered board. Each of these four cases fails on its own assertion under a break of its own in the implementer's mutation record (for example, a `sig` that records only that `--only` was used, not which board, must fail the different-board case). (respec 1)
- [x] While a bot started with `--only <board A>` runs, `start --respect-manual <board B>` (another board) exits 0, prints a stdout line starting `skipped:` that names board A, keeps the bot pid and its served list, makes no `systemctl` call, and registers board B; `start --respect-manual <board A>` exits 0 with no `skipped:` line and keeps the pid. A test fails if the auto-start restarts the bot onto the registry. (respec 1)
- [x] The deferral is bounded: after an `--only` run is ended by a plain `start`, by `stop`, or by its bot dying, a following `start --respect-manual <board>` serves every registered board. A test covers a plain `start` that finds the bot running with a matching `sig` (registry holding only the `--only` board) and fails if the `--only` record outlives it. (respec 1)
- [x] `start --respect-manual --only <board>` for a project with `questionBot: manual` skips, starts nothing, and leaves the registry untouched, also with the service unit installed (exit 0, not the refusal); the same call for a non-manual project starts. Options work in either order. The implementer's mutation record includes the rejected ordering (the refusal moved ahead of the manual check) and the test fails under it. (respec 1)
- [x] `start --only` without a board path, and with a missing board file, exit non-zero (the first with a `usage:` line) and start nothing. Every row that pairs `--only` with `--respect-manual` fails on its `usage:` assertion under a break of its own, or is not in the table. (respec 1)
- [x] With the service unit installed (enabled or not, reachable or not), `start --only <board>` exits 1 with a message that names `uninstall-service`, makes no `systemctl` call, and does not change a running bot or the registry. Each of these assertions fails under a break of its own in the mutation record (for example, the refusal moved after the reachability probe, after `stop`, or after a registry rewrite), or is not asserted. (respec 1)
- [x] `start` and `forget` without `--only`, with no `--only` bot running, behave as before: the existing question-bot acceptance tests keep their assertions and pass.
- [x] The usage output still equals the header comment; the header and `docs/guide.md` describe `--only`, the rule for what ends an `--only` run, and that a manager auto-start leaves an `--only` bot alone; no sentence in `docs/guide.md` or the header says one process always serves every registered board. `commands/manage.md`, `commands/drive.md`, and `commands/file.md` each say what a `skipped:` line from a running `--only` bot means and that it is success. (respec 1)
- [x] `commands.lint` passes (`bash -n`, `shellcheck -S warning` on the script).
- [x] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-25

- Underspecified: Scope said a plain `start` replaces an `--only` bot without noticing that every manager pass, `drive`, and `file` run `start --respect-manual`, so an `--only` run ended at the next pass (review-4 gap 2); the test criteria did not require a break per case; spec-gate-2 notes (manual check before the refusal, more guide passages) were not folded in.
- Changed: owner answer Q153 (A) adds saved `--only` state, the `--respect-manual` deferral with a `skipped:` line, and the rule for what ends a run; the prompts in `commands/manage.md`, `commands/drive.md`, `commands/file.md` and more `docs/guide.md` passages join Scope; criteria 2-8 and 10 are retagged. Type stays Chore: a Feature must name a milestone (template, ticket-lint), and this ticket runs on the standalone pipeline; see the ticket report.
- Branch work that stands: the `--only` parsing, `boards_list` selection, `sig` coverage, service refusal and its placement, the CHANGELOG entry and guide hunks (extended, not replaced), and `tests/acceptance/test_question_bot_only.py` (extended with the deferral cases and the per-case breaks review-4 lists).

## Rework 1 - 2026-11-27 (review)

Bounced by review (reports/ENG-149-review-8.md) at tip `a73ca01ba2d0987d926960c9d51391210e14e40c`. Its spec gap (Type) is settled: owner answer Q156 (A) set `Type: Feature` by hand and accepts the ticket-lint milestone error. Spec-gate last passed the ticket at reports/ENG-149-spec-gate-6.md; scope and criteria are unchanged. No acceptance-test has passed this task yet.

### Findings

Each assertion below has no recorded break that fails it first (criterion 3's per-case rule; common.md Tests). File: `tests/acceptance/test_question_bot_only.py`.

- :59 `served() == [extra]` (`test_an_unregistered_board_is_not_added`): no break names this test.
- :72 and :82 `served()` in subTests "--only replaces" and "a different --only board": the registry break fails :71 first.
- :77 pid kept (subTest "same --only board"): the early-return break fails :76 first.
- :85-86 subTest "plain start": the persist break fails :85 (`started`) first, so :86 is never shown to check anything.
- :117 `assertNotIn("skipped:")`: the same-board break fails :116 first.
- :201 registry unchanged (`test_respect_manual_starts_a_non_manual_project_in_either_order`): no break names it.
- :210 `assertFalse(bot_running())` in the usage rows: :208/:209 fail first.
- :247-248 in `test_a_manual_project_skips_before_the_refusal`: :246 fails first.

### Required fixes

- [x] :59: record the `boards_list` `if false` registry break against this line in the mutation record.
- [x] :72 and :82: record a break that computes `sig` from `only_board` but launches the bot with the registry list (scripts/question-bot.sh, the launch call), which fails :72 and :82 with the pid check passing.
- [x] :77: delete the assertion, or record a break that fails it first.
- [x] :85: replace the `started` check with a returncode check (`self.assertEqual(self.only(self.board).returncode, 0)`) so the persist break fails :86.
- [x] :117: delete the assertion, or record a break that fails it first.
- [x] :201: record the "add board to registry on `--only`" break against this line.
- [x] :210: delete the assertion, or record a break that fails it first.
- [x] :247-248: delete both, or record a break that fails each first.

## Rework 2 - 2026-11-27 (review, text)

Bounced by review (reports/ENG-149-review-10.md) at tip `b06a4333c0180437bde4369d2822f9c751a55363`. Rework 1's fixes all landed. No acceptance-test has passed this task yet.

### Findings

- (text) The added prose says a `stop` that ends an `--only` run gets the skipped board, or its drive request, served. `stop` (scripts/question-bot.sh:56-67) starts nothing; the board is served only from the next start without `--only`. Two guide sentences also overclaim: `status` runs no start, and a `start --only` after the bot dies serves only its board.

### Required fixes

Apply each replacement verbatim (current text in reports/ENG-149-review-10.md, finding 1):

- [x] scripts/question-bot.sh:294: `echo "skipped: the bot serves only $serving (start --only); a plain question-bot.sh start or stop ends the --only run, and $b is served from the next start without --only"`
- [x] commands/drive.md:44-45: `or is served from the next start without \`--only\` once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`; it is success.`
- [x] commands/file.md:49-50: `or is served from the next start without \`--only\` once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`; it is success.`
- [x] commands/manage.md:557-558: `(the board's items post from the next start without \`--only\` once the owner ends the \`--only\` run with a plain \`start\` or \`stop\`)`
- [x] docs/guide.md:414: `the request waits for the bot you run, or is served from the next start without \`--only\` once you end the \`--only\` run.`
- [x] docs/guide.md:363. The `status` mode runs no start (manage.md:550, "every mode but `status`"): `` `start --respect-manual <board>`, which every manager mode but `status`, `drive`, and `file` run, leaves it ``
- [x] docs/guide.md:367. After the bot dies, a `start --only C` serves only C (question-bot.sh:95-96): `bot dying (a reboot, a kill), after which the next start without \`--only\` serves every registered board.`
