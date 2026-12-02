# ENG-211: Tell the owner to enable the bot service when a mismatched bot cannot be restarted

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`commands/manage.md` edited; the Bot step's exit-code handling must stay consistent with `commands/drive.md` and `commands/file.md`, which show the message of a non-zero exit); Merging stays gated (`scripts/**`, no PR step touched); Plugin paths stay portable (`commands/manage.md` edited, no absolute path added)
- **Unverified assumptions**: `systemctl --user enable --now <unit>` enables the installed user unit and starts it in one call (the printed command is shown to the owner, never run by a test); the systemd user manager reports the unit's main process as the PID `run_foreground` writes to `bot.pid` (the unit's `ExecStart` runs `/bin/bash` directly and `run_foreground` keeps its PID through `exec`), and reports no main process (or a different one) while the unit is stopped or failing on `bot.lock`; tests replace `systemctl` with a stub
- **LOC estimate**: 40 (`scripts/question-bot.sh` `start` not-enabled branch, the unit-runs-the-bot check, and header; `commands/manage.md` Bot step; tests and docs excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #293; BACKLOG.md line "(standalone bug) Priority: medium. GitHub issue #293"

## Context

`scripts/question-bot.sh` `boards_list` signs the bot with the `HEAD:bot` tree, so every commit to `bot/` makes a running bot a mismatch; that is intended (new bot code must restart the bot). The defect is the refusal that follows when the systemd unit is installed but not enabled: `start` in its `[[ -f $unit_file ]] && running` branch prints "to replace the bot run: systemctl --user restart ..." on stderr and exits 1, which the manager treats as a generic failure (a new `issue:` each pass) and files as a "restart" handoff that the owner answers without ending the loop. Two kinds of running bot reach that branch and need different fixes: the unit's own process (only enabling the unit lets later starts restart it), and the script's own `setsid` copy, which `start` can replace itself and which no `systemctl` command can replace, because the unit's `run_foreground` fails on `bot.lock` while the own copy holds it. Tests did not catch it because they pin the refusal's exit code 1 and the restart command as the intended behavior, and every mismatch test reaches it from an own copy.

### Cause

`scripts/question-bot.sh` `start`: the not-enabled branch refuses whatever runs, sharing exit 1 with every other failure and naming `restart`. For an own copy the refusal is wrong outright (a disabled unit with no bot running already gets an own copy from `start`, so a mismatched own copy can be replaced the same way); for the unit's process it names `restart`, not the one-time `enable` that makes later restarts automatic. `commands/manage.md` Bot step has no case for it, so it falls under "On any other failure, log an `issue:`". The same branch also fires inside the unit's own start (`INVOCATION_ID` set), where neither fix applies.

Docs: `docs/guide.md` Answering questions from Discord (the systemd service paragraph), `commands/manage.md` Mode `drive` Bot step

## Scope

- `scripts/question-bot.sh` `start`, the branch for a running bot that does not match this start while the unit file exists, the start is not inside the unit (`INVOCATION_ID` unset), and the unit is not enabled (the manager is reachable there, since the unreachable case exits 4 earlier):
  - It first decides whether the running bot is the unit's process: true only when the systemd user manager reports the unit's main process as the bot's recorded PID (`bot.pid`, which `run_foreground` writes as its own PID). A unit that is stopped, or active or restarting while another process holds `bot.lock` (for example a disabled unit started by hand that fails on the lock every `RestartSec`), does not count. The header states the check.
  - The unit's process: print a stdout line starting `needs-you:` that says to enable the service once so later starts restart the bot themselves, followed by (on the same line or the next, as for `normal-shell:`; the header states which) the command `systemctl --user enable --now code-factory-bot.service`; change nothing (the running bot, `bot.pid`, `bot.signature` stay); exit with a new code distinct from 0, 1, and 4 (the issue suggests 5).
  - The script's own copy: replace it the way `start` does without the unit (the existing `stop`, then a new own copy with the new signature), with the same output and exit codes as that path, and no `systemctl` restart or enable call.
  - When the query of the unit's main process itself fails, stop nothing and exit 1 with a message naming the failed query: the decision guards a kill, so it fails closed (LESSONS.md, destructive steps).
  - The inside-the-unit case keeps exit 1 and its stderr message with the restart command.
- `scripts/question-bot.sh` header: the exit-code list for `start` names the new code and the `needs-you:` line, and says it fires only when the unit's process runs the bot. The header line "With the service installed, start restarts it through systemctl instead of starting its own copy." becomes untrue for a disabled unit (which gets, or has replaced, an own copy); correct it.
- `commands/manage.md` Bot step (Mode `drive`, the "Bot" bullet): add the new exit code beside the `normal-shell:` rule: the command after `needs-you:` goes under Needs you, to run from a shell outside Claude Code, and no `issue:` is logged; Handoffs then files it and, as for any Needs you item, skips one `$B list` already shows open for the same action, so later passes add neither a second item nor another `issue:`.
- Docs and comments made untrue: `docs/guide.md` systemd service paragraph says `start` restarts the service when the board set or the committed bot code changes instead of starting a second copy (true only for an enabled unit) and names only the unreachable-manager case (exit 4) as printing a command to run; it must state that with the unit installed but not enabled a mismatched own copy is replaced by `start`, and that a mismatched bot the unit runs gets the new exit code and the enable command. Any claim that once enabled later starts restart the bot must hold, which it does because the new code fires only when the unit's process runs the bot. `commands/drive.md` (exit 4 bullet) and `commands/file.md` (exit 4 bullet) show a non-zero exit's message and stdout, which already covers the new `needs-you:` line: no change. Searched `agents/`, `pipelines/`, `references/`, `README.md`, `scripts/control.py`, and the bot's Python sources: no other statement of this refusal or of `start` with a disabled unit.
- Tests (`tests/acceptance/test_question_bot_service.py`, `tests/acceptance/test_question_bot_service_edges.py`; the `systemctl` stub `STUB` in the former answers only `show-environment`, `is-enabled`, `start`, and `restart`, so the unit-runs-the-bot check needs the stub to report a main process the test controls, and a failing query): a test that pins the not-enabled, not-inside-the-unit refusal reached from an own copy gets the own-copy expectation (replaced, exit 0); examples are `test_disabled_unit_with_a_mismatched_bot_running_exits_1_with_the_restart_command` and `test_disabled_unit_with_stale_bot_running_exits_1_and_leaves_it`. The inside-the-unit test keeps exit 1 and the restart command. Any other test keeps its expectation (searched: `test_question_bot_only.py` `OnlyWithService` and the deferral tests return before this branch or use an enabled unit; `test_the_deferral_makes_no_systemctl_call` must keep its empty call list).

**Out of scope:** signing only the files the bot imports instead of the whole bot tree (the issue's optional item; a restart on a commit that changes only bot tests or docs is harmless once the unit is enabled); enabling the unit from the script; the `start --only` refusal while the unit is installed; an enabled unit whose `systemctl restart` fails because an own copy holds `bot.lock` (no path here leaves one: `install-service` stops the own copy first, and exit 5 fires only while the unit holds the lock); an own copy started in another session's PID namespace, which `stop` already refuses with exit 1.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) With the unit installed and reachable but not enabled, and a running bot that is the unit's process (systemd reports the unit's main process as the bot's recorded PID) whose board set differs from this start, `question-bot.sh start` prints a `needs-you:` line with the enable command (`systemctl --user enable --now code-factory-bot.service`), exits with the new code (not 0, 1, or 4), makes no `systemctl` restart call, and leaves the running bot, `bot.pid`, and `bot.signature` unchanged; a test fails at the base, which exits 1 with no `needs-you:` line.
- [ ] (respec 1) The same refusal when the unit's running bot has a changed `bot/` tree (a commit to `bot/` between two starts in a git checkout) exits with the new code and prints the `needs-you:` line, so the issue's trigger is covered, not only a changed board set.
- [ ] (respec 1) With the unit installed and reachable but not enabled, and a mismatched running bot that is the script's own copy, `start` stops it and starts a new own copy: exit 0, the `started (pid` output, a new `bot.signature`, a bot running, no `needs-you:` line, and no `systemctl` restart or enable call. A test covers both a unit with no main process and a unit systemd reports active whose main process is not the bot's recorded PID; it fails at the base (exit 1), and fails if the unit being active alone makes `start` exit with the new code.
- [ ] (respec 1) When the query for the unit's main process fails in that branch, `start` exits 1, prints no `needs-you:` line, and the running bot, `bot.pid`, and `bot.signature` stay; a test fails if a failed query lets `start` stop the bot.
- [ ] Inside the unit's own start (`INVOCATION_ID` set) with a mismatched bot running, `start` still exits 1, prints the restart command on stderr, and prints no `needs-you:` line; a test fails if the new branch also fires there.
- [ ] A not-enabled unit with no bot running still starts its own copy (exit 0), and an enabled unit still restarts through systemctl; the unreachable-manager case still exits 4 with its `normal-shell:` line and no `needs-you:` line.
- [ ] `commands/manage.md` Bot step tells the manager what to do on the new exit code: put the `needs-you:` command under Needs you, log no `issue:`, and rely on Handoffs to file it once (review-checked prose).
- [ ] (respec 1) `docs/guide.md` and the script header state both not-enabled cases (an own copy is replaced by `start`; a bot the unit runs gets the new exit code and the enable command), and no statement there says a disabled unit is restarted through systemctl or that enabling fixes an own copy (review-checked prose).
- [ ] (respec 1) Existing tests pinning the changed refusal carry the new expectation for the kind of bot they set up (an own copy: replaced, exit 0); no other existing test assertion changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-01

- Underspecified: the ticket assumed every mismatched bot in the not-enabled branch is the unit's process, so the enable command would end the loop; for the script's own copy (the case every test set up) the enabled unit fails on `bot.lock` and the loop goes on (review 4).
- Changed: took review option (a), which needs no owner action for the own copy: `start` tells the two apart by the unit's main process, replaces an own copy itself, keeps exit 5 and the enable command for a bot the unit runs, and fails closed when the query fails; criteria 1-4, 8, 9 and the guide/header Scope line changed to match.
- Still stands on the branch: the exit-5 `needs-you:` output and its header text, the inside-the-unit message and test, the `commands/manage.md` Bot step paragraph, and the guide's exit-5 sentence (its own-copy claim must change); the mismatch tests must be split into a unit-process setup (exit 5) and an own-copy setup (replaced).

## Rework 1 - 2026-12-01 (review, text)

Source: reports/ENG-211-review-8.md; text-only, no code change.

### Required fixes

- [x] scripts/question-bot.sh:29 - (text) replace `so start cannot restart it: nothing was changed, and` with `so start cannot restart it: the running bot, bot.pid, and bot.signature are left as they are (the board registry keeps this call's change), and`
- [x] docs/guide.md:419 - (text) replace `restart it: it changes nothing, exits 5, and prints a ` with `restart it: it leaves the running bot, \`bot.pid\`, and \`bot.signature\` as they are (the board registry keeps this call's change), exits 5, and prints a `
