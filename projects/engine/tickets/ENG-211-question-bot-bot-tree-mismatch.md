# ENG-211: Tell the owner to enable the bot service when a mismatched bot cannot be restarted

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`commands/manage.md` edited; the Bot step's exit-code handling must stay consistent with `commands/drive.md` and `commands/file.md`, which show the message of a non-zero exit); Merging stays gated (`scripts/**`, no PR step touched); Plugin paths stay portable (`commands/manage.md` edited, no absolute path added)
- **Unverified assumptions**: `systemctl --user enable --now <unit>` enables the installed user unit and starts it in one call (the printed command is shown to the owner, never run by a test)
- **LOC estimate**: 25 (`scripts/question-bot.sh` `start` refusal branch and header; `commands/manage.md` Bot step; tests and docs excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #293; BACKLOG.md line "(standalone bug) Priority: medium. GitHub issue #293"

## Context

`scripts/question-bot.sh` `boards_list` signs the bot with the `HEAD:bot` tree, so every commit to `bot/` makes a running bot a mismatch; that is intended (new bot code must restart the bot). The defect is the refusal that follows when the systemd unit is installed but not enabled: `start` in its `[[ -f $unit_file ]] && running` branch cannot restart the unit, prints "to replace the bot run: systemctl --user restart ..." on stderr and exits 1, which the manager treats as a generic failure (a new `issue:` each pass) and files as a "restart" handoff that the owner answers without ending the loop, since only enabling the unit lets `start` restart it itself. Tests did not catch it because they pin the refusal's exit code 1 and the restart command as the intended behavior.

### Cause

`scripts/question-bot.sh` `start`: the not-enabled refusal shares exit 1 with every other failure and names `restart`, not the one-time `enable` that makes later restarts automatic; `commands/manage.md` Bot step has no case for it, so it falls under "On any other failure, log an `issue:`". The same branch also fires inside the unit's own start (`INVOCATION_ID` set), where enabling is not the fix.

Docs: `docs/guide.md` Answering questions from Discord (the systemd service paragraph), `commands/manage.md` Mode `drive` Bot step

## Scope

- `scripts/question-bot.sh` `start`: when a bot is running that does not match this start, the unit file exists, and the start is not inside the unit (`INVOCATION_ID` unset), the unit is installed but not enabled (the manager is reachable there, since the unreachable case exits 4 earlier). That case prints a stdout line starting `needs-you:` that says to enable the service once so the factory can restart the bot itself, followed by (on the same line or the next, as for `normal-shell:`; the implementer picks and the header states it) the command `systemctl --user enable --now code-factory-bot.service`, changes nothing (the running bot, `bot.pid`, `bot.signature` stay), and exits with a new code distinct from 0, 1, and 4 (the issue suggests 5). The inside-the-unit case keeps exit 1 and its stderr message with the restart command. Update the script's header: the exit-code list for `start` names the new code and the `needs-you:` line.
- `commands/manage.md` Bot step (Mode `drive`, the "Bot" bullet): add the new exit code beside the `normal-shell:` rule: the command after `needs-you:` goes under Needs you, to run from a shell outside Claude Code, and no `issue:` is logged; Handoffs then files it and, as for any Needs you item, skips one `$B list` already shows open for the same action, so later passes add neither a second item nor another `issue:`.
- Docs and comments made untrue: `docs/guide.md` systemd service paragraph, which says only the unreachable-manager case (exit 4) prints a command to run and that `start` restarts the service; it must also state the installed-but-not-enabled case and its exit code and enable command. `commands/drive.md` (exit 4 bullet) and `commands/file.md` (exit 4 bullet) show a non-zero exit's message and stdout, which already covers the new `needs-you:` line: no change. Searched `agents/`, `pipelines/`, `references/`, `README.md`, `scripts/control.py`: no other statement of this refusal.
- Tests: a test that pins the not-enabled, not-inside-the-unit refusal's exit 1 or its restart command gets the new expectation (examples: `test_disabled_unit_with_a_mismatched_bot_running_exits_1_with_the_restart_command` in `tests/acceptance/test_question_bot_service.py`, `test_disabled_unit_with_stale_bot_running_exits_1_and_leaves_it` in `tests/acceptance/test_question_bot_service_edges.py`); the inside-the-unit test keeps exit 1 and the restart command. Any other test keeps its expectation.

**Out of scope:** signing only the files the bot imports instead of the whole `bot/` tree (the issue's optional item; a restart on a `bot/` test or doc commit is harmless once the unit is enabled); enabling the unit from the script; the `start --only` refusal while the unit is installed.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With the unit installed and reachable but not enabled, and a running bot whose board set differs from this start, `question-bot.sh start` prints a `needs-you:` line with the enable command (`systemctl --user enable --now code-factory-bot.service`), exits with the new code (not 0, 1, or 4), and leaves the running bot, `bot.pid`, and `bot.signature` unchanged; a test fails at the base, which exits 1 with no `needs-you:` line.
- [ ] The same refusal when the running bot's `bot/` tree changed (a commit to `bot/` between two starts in a git checkout) exits with the new code and prints the `needs-you:` line, so the issue's trigger is covered, not only a changed board set.
- [ ] Inside the unit's own start (`INVOCATION_ID` set) with a mismatched bot running, `start` still exits 1, prints the restart command on stderr, and prints no `needs-you:` line; a test fails if the new branch also fires there.
- [ ] A not-enabled unit with no mismatched bot running still starts its own copy (exit 0), and an enabled unit still restarts through systemctl; the unreachable-manager case still exits 4 with its `normal-shell:` line and no `needs-you:` line.
- [ ] `commands/manage.md` Bot step tells the manager what to do on the new exit code: put the `needs-you:` command under Needs you, log no `issue:`, and rely on Handoffs to file it once (review-checked prose).
- [ ] `docs/guide.md` states the installed-but-not-enabled case, its exit code, and the enable command (review-checked prose).
- [ ] Existing tests pinning the changed refusal carry the new expectation; no other existing test assertion changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none
