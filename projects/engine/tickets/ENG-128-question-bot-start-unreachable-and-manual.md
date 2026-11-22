# ENG-128: question-bot start reports an unreachable service once, and honors questionBot: manual

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: State upgrades are never skipped (`templates/PROJECT.md` gains a field, so a migration and a `stateVersion` bump ship with it); Rules agree across agents (`commands/manage.md` Question board, Bot and Mode `drive`, Handoffs must agree with the script's new exit code and with `docs/guide.md`); No owner answer is lost (`bot/` is unchanged, but exit 4 leaves the board registered for the owner's restart and a skipped start registers nothing, so no board loses its bot through this change); Merging stays gated (`scripts/question-bot.sh` and `commands/manage.md` gain no `gh pr` call); Plugin paths stay portable (the `commands/manage.md` Bot call keeps `${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh`)
- **Unverified assumptions**: `systemctl --user show-environment` exits nonzero when the session cannot reach the systemd user manager (a sandboxed Claude Code session) and exits 0 from a normal login shell; with the manager reachable, `systemctl --user is-enabled -q code-factory-bot.service` exits nonzero for an installed but disabled unit and 0 for an enabled one; `systemctl --user restart` on an enabled unit starts the bot, which then logs `logged in as` (the tests replace `systemctl` with a stub on `PATH` that answers by subcommand)
- **LOC estimate**: 115 (`scripts/question-bot.sh` `start`, its `case` arm, the reachability probe, the `questionBot` reader, and the usage header about 45; `migrations/010-question-bot-mode.sh` about 40; `commands/manage.md` about 15; `templates/PROJECT.md` and `templates/REPO.md` 5; `docs/guide.md` about 10; tests and CHANGELOG excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #177; discovery standalone 2026-11-21 (code-factory retro 2026-11-21, engine project)

## Context

Every manager mode runs `question-bot.sh start`; from a sandboxed session with the systemd service installed, `start` cannot reach the user manager, so each pass logs another `issue:` line (ten across ten passes in the engine project), or, when the unit file exists but no bot runs, falls through and starts a second, session-bound copy, because `service()` (`systemctl --user is-enabled`) fails the same way for an unreachable manager and a disabled unit. An owner who keeps the bot off has no setting the manager reads, so one pass started the bot against the owner's choice. The type stays Chore because a standalone ticket cannot be a Feature, though the change alters a CLI exit code and adds an owner-set `PROJECT.md` field.

## Scope

1. `scripts/question-bot.sh`, the `start` function: add a reachability probe for the systemd user manager: reachable means `systemctl` is on `PATH` and `systemctl --user show-environment` exits 0 (the probe `install_service` already uses). The `running`-with-matching-signature check stays first: a bot that serves the same board set and `bot/` tree prints `running` and returns 0 before any systemd check. After it, with `INVOCATION_ID` unset and the unit file present:
   - probe fails: exit 4 with a message saying the service is unreachable from this session, which carries a `normal-shell:` line followed by the command `systemctl --user restart code-factory-bot.service`, in the shape `scripts/checkout.sh` (`convert`) and `scripts/migrate-state.sh` already print (the existing script-to-manager convention for a command the owner runs from a shell outside Claude Code). This holds whether no bot runs or a bot runs with a stale signature, and replaces both today's exit 1 for that case and the fall-through that starts an own copy. Nothing is started or stopped. A board the `start` arm registered in `bot-boards` stays registered, so the owner's restart serves it.
   - probe succeeds and the unit is enabled: restart through systemctl, as today.
   - probe succeeds and the unit is disabled: today's behavior (an own copy when no bot runs; the existing exit 1 when one runs).
   With `INVOCATION_ID` set, or no unit file, `start` behaves as today. `service()`'s result for `stop` and `forget` does not change. The `forget` arm calls the `start` function when boards remain, so `forget <board>` inherits this: with the unit file present and the probe failing it removes the board from `bot-boards`, then exits 4 with the same `normal-shell:` message and starts nothing. Its no-boards-left path (`service()`, then `systemctl --user stop` or `stop`) is unchanged.
2. `scripts/question-bot.sh` `start` arm of the `case`: a new option `--respect-manual`, given before the board path (`start --respect-manual <QUESTIONS.md>`), which the manager uses. With it, when the `PROJECT.md` in the board's directory (the directory of the resolved board path, not the working directory) has `questionBot: manual` in its front matter (a trailing `#` comment allowed), `start` registers nothing, starts and stops nothing, prints one line saying the start was skipped because the project runs the bot manually, and exits 0. A missing `PROJECT.md`, a missing field, or any other value (`auto`) starts normally. `--respect-manual` without a board path is a usage error (nonzero exit, nothing registered). Without the option `start` ignores the field, so an owner running `start <board>` from a normal shell on a manual project still starts the bot. The option is covered by the existing `allow.sh` rule `question-bot.sh start *`; `tests/acceptance/test_allow_coverage.py` keeps its assertions.
3. `scripts/question-bot.sh` header comment: list the `--respect-manual` option and the exit codes of `start` and of `forget` with boards remaining (0 started, running, or skipped; 1 failure; 4 service unreachable from this session, with a `normal-shell:` line). The `*)` usage arm prints the header with `sed -n '2,14p'`, which today already includes the first non-comment line (`set -euo pipefail`); the printed usage must be exactly the header comment after this change, never cut and with no code line (deriving the range from the header, stopping at the first non-comment line, satisfies both).
4. `templates/PROJECT.md`: add `questionBot: auto` after the `maxOpenQuestions` block, with a comment stating `auto` (the manager starts the bot) and `manual` (the owner runs the bot; the manager never starts it). `templates/REPO.md`: `stateVersion` to 10. New `migrations/010-question-bot-mode.sh`, a script taking the state dir as `$1` in the shape of `migrations/008-rescan-issues.sh` (`required: no` and `unattended: yes` in its first five lines, usage exit 2 on a wrong argument count): for each `projects/*/PROJECT.md` that lacks a `questionBot` line, insert `questionBot: auto` with the template's comment lines right after the `maxOpenQuestions` block (after its last continuation comment line); when that block is missing, after the `driveOnAnswer` line; when that is missing too, after the `questionBoard` line; when none of them exists, before the front matter's closing `---`. Leave an existing `questionBot` line as it is, change no other line, print one line per project saying what it did, and exit 0 when there are no projects.
5. `commands/manage.md` Question board, Bot: call `start --respect-manual $PROJECT_DIR/QUESTIONS.md`. When its output holds a `normal-shell:` line, the command after it goes under Needs you, to run from a shell outside Claude Code, and is not an `issue:`. Mode `drive`, Handoffs already files a `normal-shell:` command as a `kind=handoff` item at Final summary step 4, skipping one `$B list` already shows open, so later passes do not re-file it; it needs no new kind, and only its wording is checked so it covers this source. A skipped start (`questionBot: manual`) exits 0 and is not a failure: no `issue:`, no Needs you line. Every other nonzero exit keeps today's handling (log an `issue:` and keep filing).
6. Docs made untrue or incomplete: `docs/guide.md` Answering questions from Discord: the step 3 sentence that every mode but `status` starts the bot (now unless `questionBot` is `manual`), and the systemd paragraph's statement that a sandboxed session that cannot reach systemd prints the `systemctl` command (it now exits 4 with a `normal-shell:` line, also from `forget` when boards remain, and the manager puts the command under Needs you, a handoff in a drive pass); document `questionBot`. `README.md` mentions `questionBoard` and `driveOnAnswer` but no statement there becomes untrue, so it needs no edit. `commands/drive.md` and `commands/file.md` call `start` without the option and show the script's message on failure; they need no edit, but check that the exit 4 message reads sensibly there.
7. Tests (on `tests/acceptance/fixture.py`): extend `tests/acceptance/test_question_bot_stale.py` or add a sibling for the script cases, with a `systemctl` stub on `PATH` that answers `show-environment`, `is-enabled`, and `restart` separately; add a test file for migration 010. No existing test pins the old exit 1 or its message; any that does takes the new expected value.
8. `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** changing `stop`, `status`, `forget` (beyond what it inherits from the `start` function), `install-service`, `uninstall-service`, or `run`; making `drive.md` and `file.md` honor `questionBot: manual`; the bot code under `bot/`; a `systemctl` probe anywhere else; a migration as agent instructions (`.md`), since its insertion rules must be testable.

## Diagrams

```mermaid
flowchart LR
  M["manager: commands/manage.md Bot step"] -->|"start --respect-manual QUESTIONS.md"| Q["scripts/question-bot.sh start"]
  Q -->|"reads questionBot from front matter"| P["PROJECT.md beside the board"]
  Q -->|"show-environment, is-enabled, restart"| S["systemctl --user"]
  Q -->|"exit 0 running/started/skipped; 1 failure; 4 unreachable + normal-shell: restart command"| M
  M -->|"normal-shell: command under Needs you"| N["Final summary step 4"]
  N -->|"kind=handoff item (existing normal-shell: kind; drive pass, questionBoard true)"| B["QUESTIONS.md via bot/board.py"]
  G["migrations/010-question-bot-mode.sh"] -->|"adds questionBot: auto"| P
```

## Acceptance criteria

- [ ] (respec 2) With the unit file present, `INVOCATION_ID` unset, and a `systemctl` stub whose `show-environment` fails, `start <board>` exits 4, its output holds a `normal-shell:` line followed by the command `systemctl --user restart code-factory-bot.service`, the board stays in the registered boards file, and no bot process starts; a test covers both no bot running and a bot running with a stale signature, and fails if either falls through to an own copy, exits 1, or prints the command without the `normal-shell:` line before it.
- [ ] (respec 2) With the same unreachable stub and two boards registered, `forget <one board>` removes that board from the registered boards file, exits 4 with the same `normal-shell:` line and command, and starts no bot process; a test fails if `forget` exits 1 or starts an own copy there.
- [ ] (respec 1) With the unit file present, the stub's `show-environment` succeeding, and its `is-enabled` failing, with no bot running, `start` starts its own copy and exits 0; a test fails if a disabled unit is reported as unreachable (exit 4).
- [ ] (respec 1) With the unit file present, the stub's `show-environment` and `is-enabled` succeeding, `start` restarts through `systemctl --user restart` (the test checks the stub was called with it) and starts no own copy; with no unit file, `start` still starts its own copy (existing `test_question_bot_stale.py` cases keep their assertions).
- [ ] With the same unreachable stub but a running bot whose signature matches the board set and `bot/` tree, `start` still prints `running` and exits 0; a test fails if the reachability check moves ahead of the running check.
- [ ] (respec 1) With `--respect-manual` and `questionBot: manual` (with a trailing comment) in the `PROJECT.md` beside the board, `start` exits 0, prints a skip line, leaves the board out of the registered boards file, and starts no process; with `questionBot: auto`, no `PROJECT.md`, or no field, the same call starts the bot; without the option a `manual` project still starts. A test covers each case and fails if the field is read from any directory but the board's (for example the working directory).
- [ ] (respec 2) `question-bot.sh` with no argument exits nonzero and its usage output names `--respect-manual` and exit 4; a test fails if the printed usage cuts off the header comment or includes a line that is not part of it.
- [ ] (respec 1) A test runs `migrations/010-question-bot-mode.sh` on a state dir with several projects and covers: the field inserted after the `maxOpenQuestions` block's last comment line; the fallbacks after `driveOnAnswer` and after `questionBoard` when the earlier anchors are missing; an existing `questionBot: manual` line left as it is; a second run leaving every file byte-identical; no line other than the inserted ones changed; and a state dir with no projects exiting 0. The test also checks `required: no` and `unattended: yes` in the first five lines.
- [ ] (respec 1) `templates/PROJECT.md` has `questionBot: auto`, and `templates/REPO.md` `stateVersion` equals the highest migration number (the existing check in `tests/acceptance/test_task_clones_migration.py` passes).
- [ ] (respec 2) `commands/manage.md` Question board, Bot tells the manager to call `start` with `--respect-manual`, that a `normal-shell:` line in its output goes under Needs you and is not an `issue:`, and that a skipped start is success; it adds no new handoff kind (Mode `drive`, Handoffs files the `normal-shell:` command through its existing kind); no statement in `commands/` or `docs/guide.md` contradicts this. The script side of this decision is tested by the exit 4 criteria above.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/question-bot.sh` and `migrations/010-question-bot-mode.sh`; `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: "unreachable" had no probe, so it could not be told from a disabled unit; Risk `standard` ignored the changed exit-code contract and check ordering; the migration was `.md` with no test; the handoff timing contradicted Final summary step 4; the usage range would cut the header; the option was unnamed.
- Changed: probe is `systemctl --user show-environment` with a disabled-unit criterion; Risk `high`; migration 010 is a tested `.sh` script; exit 4 goes under Needs you and Handoffs files it at step 4 (the "denied call" case dropped: it prints no command to file); usage range and option `--respect-manual` before the board are fixed; a cross-component diagram added. Type stays Chore: the template forbids a Feature with Milestone `none`.
- No branch work exists yet.

## Re-spec 2 - 2026-11-21

- Underspecified: the manager's exit 4 handling was prompt text no test could fail (high-risk hotspot); `forget` reaches the `start` function, so its exit code changes too, but Scope called it unchanged; whether the board stays registered on exit 4 was unstated; the usage range already prints a code line.
- Changed: exit 4 prints a `normal-shell:` line before the restart command (tested), manage.md maps that line to Needs you and drops the new Handoffs kind for the existing `normal-shell:` one; `forget` inherits exit 4 (new criterion, header and guide updated); the board stays registered; the usage output must be exactly the header comment; Context cut to three sentences, with no pointer to a report; Invariants names every entry whose Paths match Scope.
- No branch work exists yet.

## Rework 1 - 2026-11-22 (rebase)

PR #190 conflicts with main after a sibling PR merged (CHANGELOG.md, commands/manage.md). No defect in this task's own diff; every earlier gate passed tip 355914977cf691df0b83e145a696fdd5b36f9126.

### Required fixes
- [x] Rebase the branch onto origin/main, resolving the CHANGELOG.md and commands/manage.md conflicts so both sides' entries and text stay; change nothing else.
