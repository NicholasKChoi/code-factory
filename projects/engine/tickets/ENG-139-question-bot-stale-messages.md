# ENG-139: Fix the question-bot messages that wrongly say the session cannot reach the service

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 10 (the exit-1 message and the `service()` comment in `scripts/question-bot.sh`)
- **Depends on**: ENG-128
- **On merge**: none
- **Source**: follow-up of ENG-128, `reports/ENG-128-review-8.md` non-blocking notes 2 and 3

## Context

After ENG-128, `start` in `scripts/question-bot.sh` reaches its later "a bot runs and the unit file exists" branch only when systemd is reachable and the unit is installed but disabled, or when `INVOCATION_ID` is set. Its message there still says this session "cannot reach" the service, which is wrong on both paths (the unreachable case now exits 4 earlier with `normal-shell:`). The `service()` comment says systemctl "can reach the user manager", but the function also requires the unit file and `is-enabled`.

Docs: `docs/guide.md` question bot section (the systemd paragraph) and the script header; both already describe exit 4 for the unreachable case and say nothing about the exit-1 message, so they match the intended behavior.

## Scope

Read at the ENG-128 branch tip (`eng-128-question-bot-start-unreachable-and-manual`), not `origin/main`.

- `scripts/question-bot.sh`, `start`: reword the stderr message printed before `exit 1` in the `[[ -f $unit_file ]] && running` branch so it states what is true on both paths: a bot is running that this start did not match, the service `$unit` is installed but not enabled (or this start runs inside the unit), and the restart command to run. Keep the exit code 1 and the printed command (`restart` also starts a disabled unit). Do not mention that the session cannot reach anything.
- `scripts/question-bot.sh`, `service()`: fix the doc comment to say it is true only when the unit is installed, systemctl reaches the user manager, and the unit is enabled; keep the INVOCATION_ID sentence.
- Search the tests, `docs/`, and `commands/` for the old message text; update any that quote it (the earlier grep found none in tests; `commands/manage.md` and `docs/guide.md` describe only the exit 4 case, which is unchanged).

**Out of scope:** the exit 4 `normal-shell:` message, exit codes, `/code-factory:drive` and `file` honoring `questionBot`, any other subcommand.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] When a bot runs, the unit file exists, systemd is reachable and the unit is disabled, and the running bot does not match the start (the path that reaches the exit-1 branch), `start` exits 1 and its stderr names the unit and gives the `systemctl --user restart` command, and does not say the session cannot reach the service. A regression test covers this case in `tests/acceptance` next to the existing question-bot service tests; it fails at the base because the base message says it cannot reach.
- [ ] The same message is covered with `INVOCATION_ID` set (the other path into the branch): exit 1, no "cannot reach" claim.
- [ ] Pre-existing tests keep their assertions; the unreachable case still exits 4 with `normal-shell:` first.
- [ ] The `service()` comment states all three conditions it checks (no test: comment only).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-22 (review)

Finding (reports/ENG-139-review-3.md; reviewed tip 3c52ba0): tests/acceptance/test_question_bot_service.py:138, the added `assertIn("started", self.start())` has no failing break on record, and the breaks were not re-run after two assertions were deleted.

Required fixes:
- [ ] Either record a break that fails only that assertion (drop the success "started" echo in `start`) or delete the assertion.
- [ ] Re-record the breaks against the final test and confirm the task checkout record matches before and after.
