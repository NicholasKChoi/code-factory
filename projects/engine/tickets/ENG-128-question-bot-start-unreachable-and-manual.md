# ENG-128: question-bot start reports an unreachable service once, and honors questionBot: manual

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: State upgrades are never skipped (`templates/PROJECT.md` gains a field, so a migration and a `stateVersion` bump ship with it); Rules agree across agents (`commands/manage.md` Question board, Bot and Mode `drive`, Handoffs must agree with the script's new exit code and with `docs/guide.md`)
- **Unverified assumptions**: `systemctl --user show-environment` exits nonzero when the session cannot reach the systemd user manager (a sandboxed Claude Code session) and exits 0 from a normal login shell; with the manager reachable, `systemctl --user is-enabled -q code-factory-bot.service` exits nonzero for an installed but disabled unit and 0 for an enabled one; `systemctl --user restart` on an enabled unit starts the bot, which then logs `logged in as` (the tests replace `systemctl` with a stub on `PATH` that answers by subcommand)
- **LOC estimate**: 115 (`scripts/question-bot.sh` `start`, its `case` arm, the reachability probe, the `questionBot` reader, and the usage header about 45; `migrations/010-question-bot-mode.sh` about 40; `commands/manage.md` about 15; `templates/PROJECT.md` and `templates/REPO.md` 5; `docs/guide.md` about 10; tests and CHANGELOG excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #177; discovery standalone 2026-11-21 (code-factory retro 2026-11-21, engine project)

## Context

Every manager mode runs `question-bot.sh start`. From a sandboxed session with the systemd service installed, `start` cannot reach the user manager and fails, and each pass logs another `issue:` line (ten across ten passes in the engine project); worse, when the unit file exists but no bot runs, `start` falls through and starts a second, session-bound copy of the bot, because `service()` (`systemctl --user is-enabled`) fails the same way for an unreachable manager and a disabled unit. An owner who keeps the bot off has no setting the manager reads, so one pass started the bot against the owner's choice. Typed Chore by the manager, but it changes a CLI exit code and adds a `PROJECT.md` field the owner sets (see report: Feature needs a milestone, so the type stands until the manager picks Bug or keeps Chore).

## Scope

1. `scripts/question-bot.sh`, the `start` function: add a reachability probe for the systemd user manager: reachable means `systemctl` is on `PATH` and `systemctl --user show-environment` exits 0 (the probe `install_service` already uses). The `running`-with-matching-signature check stays first: a bot that serves the same board set and `bot/` tree prints `running` and returns 0 before any systemd check. After it, with `INVOCATION_ID` unset and the unit file present:
   - probe fails: exit 4 with a message saying the service is unreachable from this session and naming the command to run from a normal shell, `systemctl --user restart code-factory-bot.service`. This holds whether no bot runs or a bot runs with a stale signature, and replaces both today's exit 1 for that case and the fall-through that starts an own copy. Nothing is started or stopped.
   - probe succeeds and the unit is enabled: restart through systemctl, as today.
   - probe succeeds and the unit is disabled: today's behavior (an own copy when no bot runs; the existing exit 1 when one runs).
   With `INVOCATION_ID` set, or no unit file, `start` behaves as today. `service()`'s result for `stop` and `forget` does not change.
2. `scripts/question-bot.sh` `start` arm of the `case`: a new option `--respect-manual`, given before the board path (`start --respect-manual <QUESTIONS.md>`), which the manager uses. With it, when the `PROJECT.md` in the board's directory (the directory of the resolved board path, not the working directory) has `questionBot: manual` in its front matter (a trailing `#` comment allowed), `start` registers nothing, starts and stops nothing, prints one line saying the start was skipped because the project runs the bot manually, and exits 0. A missing `PROJECT.md`, a missing field, or any other value (`auto`) starts normally. `--respect-manual` without a board path is a usage error (nonzero exit, nothing registered). Without the option `start` ignores the field, so an owner running `start <board>` from a normal shell on a manual project still starts the bot. The option is covered by the existing `allow.sh` rule `question-bot.sh start *`; `tests/acceptance/test_allow_coverage.py` keeps its assertions.
3. `scripts/question-bot.sh` header comment: list the `--respect-manual` option and `start`'s exit codes (0 started, running, or skipped; 1 failure; 4 service unreachable from this session). The `*)` usage arm prints the header with `sed -n '2,14p'`; that range must cover the whole header after this change (bump it or derive it from the header), so the printed usage is never cut.
4. `templates/PROJECT.md`: add `questionBot: auto` after the `maxOpenQuestions` block, with a comment stating `auto` (the manager starts the bot) and `manual` (the owner runs the bot; the manager never starts it). `templates/REPO.md`: `stateVersion` to 10. New `migrations/010-question-bot-mode.sh`, a script taking the state dir as `$1` in the shape of `migrations/008-rescan-issues.sh` (`required: no` and `unattended: yes` in its first five lines, usage exit 2 on a wrong argument count): for each `projects/*/PROJECT.md` that lacks a `questionBot` line, insert `questionBot: auto` with the template's comment lines right after the `maxOpenQuestions` block (after its last continuation comment line); when that block is missing, after the `driveOnAnswer` line; when that is missing too, after the `questionBoard` line; when none of them exists, before the front matter's closing `---`. Leave an existing `questionBot` line as it is, change no other line, print one line per project saying what it did, and exit 0 when there are no projects.
5. `commands/manage.md` Question board, Bot: call `start --respect-manual $PROJECT_DIR/QUESTIONS.md`. On exit 4, log no `issue:`; put the command the script printed, and that it runs from a shell outside Claude Code, under Needs you. In a drive pass with `questionBoard` true, Final summary step 4 then files it as a `kind=handoff` item, skipping one `$B list` already shows open, so later passes do not re-file it. Mode `drive`, Handoffs: add the unreachable-service bot restart command to its list of handoff kinds filed at Final summary step 4. A skipped start (`questionBot: manual`) is not a failure: no `issue:`, no Needs you line. Every other nonzero exit keeps today's handling (log an `issue:` and keep filing).
6. Docs made untrue or incomplete: `docs/guide.md` Answering questions from Discord: the step 3 sentence that every mode but `status` starts the bot (now unless `questionBot` is `manual`), and the systemd paragraph's statement that a sandboxed session that cannot reach systemd prints the `systemctl` command (it now exits 4 and the manager puts the command under Needs you, a handoff in a drive pass); document `questionBot`. `README.md` lists no `PROJECT.md` fields and needs no edit. `commands/drive.md` and `commands/file.md` call `start` without the option and show the script's message on failure; they need no edit, but check that the exit 4 message reads sensibly there.
7. Tests (on `tests/acceptance/fixture.py`): extend `tests/acceptance/test_question_bot_stale.py` or add a sibling for the script cases, with a `systemctl` stub on `PATH` that answers `show-environment`, `is-enabled`, and `restart` separately; add a test file for migration 010. No existing test pins the old exit 1 or its message; any that does takes the new expected value.
8. `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** changing `stop`, `status`, `forget`, `install-service`, `uninstall-service`, or `run`; making `drive.md` and `file.md` honor `questionBot: manual`; the bot code under `bot/`; a `systemctl` probe anywhere else; a migration as agent instructions (`.md`), since its insertion rules must be testable.

## Diagrams

```mermaid
flowchart LR
  M["manager: commands/manage.md Bot step"] -->|"start --respect-manual QUESTIONS.md"| Q["scripts/question-bot.sh start"]
  Q -->|"reads questionBot from front matter"| P["PROJECT.md beside the board"]
  Q -->|"show-environment, is-enabled, restart"| S["systemctl --user"]
  Q -->|"exit 0 running/started/skipped; 1 failure; 4 unreachable + restart command"| M
  M -->|"exit 4: command under Needs you"| N["Final summary step 4"]
  N -->|"kind=handoff item (drive pass, questionBoard true)"| B["QUESTIONS.md via bot/board.py"]
  G["migrations/010-question-bot-mode.sh"] -->|"adds questionBot: auto"| P
```

## Acceptance criteria

- [ ] (respec 1) With the unit file present, `INVOCATION_ID` unset, and a `systemctl` stub whose `show-environment` fails, `start <board>` exits 4, names `systemctl --user restart code-factory-bot.service`, and starts no bot process; a test covers both no bot running and a bot running with a stale signature, and fails if either falls through to an own copy or exits 1.
- [ ] (respec 1) With the unit file present, the stub's `show-environment` succeeding, and its `is-enabled` failing, with no bot running, `start` starts its own copy and exits 0; a test fails if a disabled unit is reported as unreachable (exit 4).
- [ ] (respec 1) With the unit file present, the stub's `show-environment` and `is-enabled` succeeding, `start` restarts through `systemctl --user restart` (the test checks the stub was called with it) and starts no own copy; with no unit file, `start` still starts its own copy (existing `test_question_bot_stale.py` cases keep their assertions).
- [ ] With the same unreachable stub but a running bot whose signature matches the board set and `bot/` tree, `start` still prints `running` and exits 0; a test fails if the reachability check moves ahead of the running check.
- [ ] (respec 1) With `--respect-manual` and `questionBot: manual` (with a trailing comment) in the `PROJECT.md` beside the board, `start` exits 0, prints a skip line, leaves the board out of the registered boards file, and starts no process; with `questionBot: auto`, no `PROJECT.md`, or no field, the same call starts the bot; without the option a `manual` project still starts. A test covers each case and fails if the field is read from any directory but the board's (for example the working directory).
- [ ] (respec 1) `question-bot.sh` with no argument exits nonzero and its usage output names `--respect-manual` and exit 4; a test fails if the printed range cuts off the header.
- [ ] (respec 1) A test runs `migrations/010-question-bot-mode.sh` on a state dir with several projects and covers: the field inserted after the `maxOpenQuestions` block's last comment line; the fallbacks after `driveOnAnswer` and after `questionBoard` when the earlier anchors are missing; an existing `questionBot: manual` line left as it is; a second run leaving every file byte-identical; no line other than the inserted ones changed; and a state dir with no projects exiting 0. The test also checks `required: no` and `unattended: yes` in the first five lines.
- [ ] (respec 1) `templates/PROJECT.md` has `questionBot: auto`, and `templates/REPO.md` `stateVersion` equals the highest migration number (the existing check in `tests/acceptance/test_task_clones_migration.py` passes).
- [ ] (respec 1) `commands/manage.md` Question board, Bot tells the manager to call `start` with `--respect-manual`, to put the printed command under Needs you (not an `issue:`) on exit 4, and to treat a skipped start as success; Mode `drive`, Handoffs lists the unreachable-service restart command among the kinds Final summary step 4 files; no statement in `commands/` or `docs/guide.md` contradicts this.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/question-bot.sh` and `migrations/010-question-bot-mode.sh`; `commands.lint`, `commands.unit`, and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: "unreachable" had no probe, so it could not be told from a disabled unit; Risk `standard` ignored the changed exit-code contract and check ordering; the migration was `.md` with no test; the handoff timing contradicted Final summary step 4; the usage range would cut the header; the option was unnamed.
- Changed: probe is `systemctl --user show-environment` with a disabled-unit criterion; Risk `high`; migration 010 is a tested `.sh` script; exit 4 goes under Needs you and Handoffs files it at step 4 (the "denied call" case dropped: it prints no command to file); usage range and option `--respect-manual` before the board are fixed; a cross-component diagram added. Type stays Chore: the template forbids a Feature with Milestone `none`.
- No branch work exists yet.
