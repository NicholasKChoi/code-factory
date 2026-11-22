# ENG-128 review (8)

- Branch: eng-128-question-bot-start-unreachable-and-manual, tip fba43cc (one commit on origin/main 9920532)
- Mode: full review (no earlier approved tip)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

1. (respec 2) Unreachable start exits 4 with `normal-shell:` and the next line being the command, board stays registered, nothing starts, for no bot and for a stale bot. **Pass.** `scripts/question-bot.sh:135-141` probes before anything is stopped or written. `UnreachableService.test_no_bot_running_exits_4_and_starts_nothing` and `test_stale_bot_running_exits_4_and_leaves_it` use `assert_unreachable`, which checks the return code, that exactly one line starts with `normal-shell:`, and that the next line is the command. At the base, these tests fail on the return code (0 from an own copy, 1 for the stale bot), per the "Base behavior" mutation in the implementer's report.
2. (respec 2) `forget` with boards left exits 4 and starts nothing, and the board is removed. **Pass.** `forget` (`:275-279`) calls `start`. Covered by `test_forget_with_boards_left_exits_4_and_starts_nothing`.
3. (respec 1) Reachable and disabled: own copy, exit 0. **Pass.** `:142` falls through to the own copy. `test_disabled_unit_starts_own_copy` fails if `is-enabled` is used as the probe (recorded mutation).
4. (respec 1) Enabled: restart through systemctl, no own copy. With no unit file, existing cases unchanged. **Pass.** `:142-146`. `test_enabled_unit_restarts_through_systemctl` checks the stub call log and the lock. `test_question_bot_stale.py` assertions are unchanged.
5. Matching running bot reports `running` before the probe. **Pass.** The `running` check at `:129` comes before the probe at `:135`. `test_matching_bot_running_is_reported_before_the_probe` asserts exit 0 through `BotCase.start`, so moving the probe ahead of the check gives exit 4 and fails.
6. (respec 1) `--respect-manual` with `manual` plus a trailing comment skips; auto, no PROJECT.md, no field, and no option each start; the field is read from the board's directory. **Pass.** `:256` reads `$(dirname "$b")/PROJECT.md` after `realpath`. The awk at `:104-109` limits the match to the front matter. The tests put the opposite value in the cwd's PROJECT.md in both directions. The not-manual cases are a four-row `subTest` table.
7. (respec 2) Usage output equals the header comment and names `--respect-manual` and exit 4. **Pass.** `:282` prints the comment lines up to the first non-comment line. `Usage.test_usage_is_the_whole_header_comment` compares the whole output for equality; the `2,14p` and `2,21p` mutations were caught.
8. (respec 1) Migration 010 cases. **Pass.** `test_question_bot_mode_migration.py` covers the four insertion points as table rows, each expecting `before[:at] + FIELD + before[at:]`, which also shows no other line changed. FIELD is read from the template, so the migration's copy cannot drift from it. It also covers the kept `manual` line, a byte-identical second run, no projects and an empty `projects/`, and the headers.
9. (respec 1) Template field, and `stateVersion` 10 equals the highest migration (010). **Pass**, checked by reading. The implementer reports that the `test_task_clones_migration` check passes.
10. (respec 2) manage.md Bot: `--respect-manual`, `normal-shell:` goes under Needs you and is not an `issue:`, a skip is success, no new handoff kind. **Pass.** `commands/manage.md:484-493`. Handoffs (`:1022`) already lists "a `normal-shell:` or cleanup command". No statement in `commands/` or `docs/guide.md` contradicts this: I grepped every `question-bot.sh` and `normal-shell` mention.
11. `bash -n`, shellcheck, lint, unit, acceptance. **Lint: pass** (I ran `commands.lint` with shellcheck present, exit 0). **Unit: pass** (I ran it: 114 tests, OK, 37 skipped because discord.py is absent). **Acceptance: unverified.** Gate rules bar me from running it. The implementer ran the three affected modules plus allow coverage and the migration checks (all pass), not the whole suite. CI runs it.
12. No INVARIANTS.md regressions. **Pass** (below).

## Invariants touched

- **State upgrades are never skipped**: holds. The new `PROJECT.md` field ships with `migrations/010-question-bot-mode.sh` and `stateVersion: 10`. The migration is idempotent, keeps an existing `questionBot` value, and has the same shape as `008-rescan-issues.sh` (headers in the first five lines, usage exit 2, python heredoc, tmp file then `os.replace`).
- **Rules agree across agents**: holds. manage.md Bot, manage.md Handoffs, guide.md step 3 and the systemd paragraph, the script header, and the CHANGELOG all agree. drive.md and file.md show the script's message on failure, and the exit 4 stdout reads sensibly there.
- **No owner answer is lost**: holds. `bot/` is unchanged. Exit 4 leaves boards registered, and a skip registers nothing.
- **Merging stays gated**: holds. No `gh pr` call was added.
- **Plugin paths stay portable**: holds. manage.md keeps `${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh`.

## spec-checklist and REPO.md Review checklist

- Contracts: the `questionBot` field name is the same in the template, the migration, the script, manage.md, and guide.md.
- Scope: `stop`, `status`, `install-service`, `uninstall-service`, `run`, and `bot/` are untouched. `forget` changes only through `start`. There is no systemctl probe outside `start`.
- No open questions; no invented constants.
- Every diff: migration and bump present; CHANGELOG entry present and accurate against the whole diff; plugin paths portable.
- Scripts: the usage header matches the argument parsing (`start [[--respect-manual] QUESTIONS.md]`). The exit codes callers branch on are documented. Nothing new is destructive. The migration's write is decided by its own parse, and no failure is masked.
- `allow.sh` rule `question-bot.sh start *` covers the new form.

## Pre-existing tests edited

`tests/acceptance/test_question_bot_stale.py`: the setup moved into a `BotCase` base, and `script()` gained `cwd=`. No assertion changed, which a Chore allows (structure only) and Scope 7 permits.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

1. **Ticket type.** The ticket is a Chore but changes behavior the owner sees: a new exit code and a new `PROJECT.md` field. Under the Chore rule that is a contract finding or NEEDS_SPEC. Ticket Context states the choice deliberately: a standalone ticket cannot be a Feature. A Bug type would also have fit Context. The tests fail at the base on the bug's assertion (the implementer's "Base behavior" mutation), so the evidence a Bug needs exists. I did not bounce for a type label. Retro should look at the taxonomy gap: a standalone behavior change that is neither a bug fix nor a Chore.
2. `scripts/question-bot.sh:150` is pre-existing text the diff did not edit. After this change it is reached only when the manager is reachable and the unit is disabled, or when `INVOCATION_ID` is set. Its words "which this session cannot reach" are now wrong on both paths. The command it prints still works, because `restart` starts a disabled unit. The ticket keeps today's exit 1 here. Follow-up: reword it, for example to "the bot runs, and $unit is installed but not enabled; ...".
3. `scripts/question-bot.sh:96` is a pre-existing doc comment on `service()`: "True when ... systemctl can reach the user manager". It actually means installed, reachable, and enabled. It is unchanged here, but the new comment at `:136` shows the distinction matters. Follow-up only.
4. The `templates/PROJECT.md` comment says "the manager never starts it". That holds for `manage.md`. `/code-factory:drive` and `/code-factory:file` still start the bot on a manual project, which is out of scope per the ticket. guide.md:400 already says those commands start the bot. A later ticket could make them honor the field.
5. The implementer reports editing two files with a python heredoc instead of Edit (common.md Shell commands). The result is in the diff and reviewed; this is a process note only.

## Coverage

Files reviewed (full diff, `git diff origin/main...HEAD`): `scripts/question-bot.sh` (whole file), `migrations/010-question-bot-mode.sh`, `templates/PROJECT.md`, `templates/REPO.md`, `commands/manage.md` (Bot, Handoffs, Legacy handoff), `docs/guide.md` (steps 3 and 4 and the `/drive` and `/file` paragraph), `CHANGELOG.md`, `tests/acceptance/test_question_bot_service.py`, `tests/acceptance/test_question_bot_mode_migration.py`, and `tests/acceptance/test_question_bot_stale.py`.

Compared against: `migrations/008-rescan-issues.sh`, `tests/acceptance/test_upgrade_auto_migration.py`, `tests/acceptance/fixture.py`, `scripts/migrate-state.sh:18` and `scripts/checkout.sh:997` (the `normal-shell:` shape matches), `commands/drive.md:36-45`, `commands/file.md:42-50`, `scripts/control.py:120-135`, and `commands/upgrade.md` (Writing a migration).

Not run: `commands.acceptance` and the individual acceptance modules (gate rules). I judged test strength by reading the tests and the implementer's per-assertion mutation record. LSP was not available.
