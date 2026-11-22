# ENG-139 implementer report 2

Status: needs_review
Branch: eng-139-question-bot-stale-messages, tip 3c52ba0dd0db7f66f6a662d03e110e2fd2ea7c32
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-139-question-bot-stale-messages
Base: origin/main (3af2768), which already contains ENG-128 (f583950). The local `main` ref is stale; the branch is cut from origin/main.

## Files
- scripts/question-bot.sh: exit-1 message in `start` reworded; `service()` comment states the three conditions.
- tests/acceptance/test_question_bot_service.py: two tests in `ReachableService` plus helper `assert_mismatched_bot_left_running`.
- CHANGELOG.md: Unreleased entry.

## Tests
- `python3 -m unittest test_question_bot_service` (tests/acceptance): 12 pass. Also test_question_bot_stale and test_question_bot_service_edges: 19 pass.
- `commands.unit`: 114 run, OK (37 skipped, no discord.py).
- Invariants encoded: a mismatched running bot with the unit installed-but-disabled, or with INVOCATION_ID set, gives exit 1, stderr contains the `systemctl --user restart code-factory-bot.service` command, no "cannot reach", and the bot is left running.
- Single-file command for the spec file: `cd tests/acceptance && python3 -m unittest test_question_bot_service`.
- No pre-existing test edited.

## Doc claims
- scripts/question-bot.sh `service()` comment: "True when the systemd user service is installed, systemctl reaches the user manager, and the unit is enabled. False inside a unit's own start (systemd sets INVOCATION_ID)...". It matches the function: `-z INVOCATION_ID`, `-f $unit_file`, `command -v systemctl`, `is-enabled`.
- Message: "a bot is running that does not match this start, and the service $unit is installed but not enabled (or this start runs inside it); to replace the bot run: systemctl --user restart $unit". It sits in the `[[ -f $unit_file ]] && running` branch, which is reached only on those two paths.
- CHANGELOG entry: matches the same branch.

## Bug regression at base
Base 3af2768, in scratch regress-139: both new tests fail with `AssertionError: 'cannot reach' unexpectedly found in 'the bot runs as the systemd service code-factory-bot.service, which this session cannot reach; ...'`. Scratch removed.

## Mutation checks
Ran in scratch `mutate-139` (branch plus a committed copy of the task checkout's changes), via a script, against `ReachableService`. Each break was reset with `git checkout --` and `git diff --exit-code` was clean after the run. Each break below failed both new tests unless noted.
- scripts/question-bot.sh:150 `restart` to `start` in the message: fails the `assertIn(RESTART, stderr)` check.
- Same line, adds "this session cannot reach it": fails `assertNotIn("cannot reach")`. This is the base behavior.
- Same branch, `exit 1` to `exit 0`: fails the returncode check (0 != 1).
- Same branch, `stop; exit 1`: fails `assertTrue(bot_running())`.
- `start` condition `-z ${INVOCATION_ID:-} && -f $unit_file` changed to `-f $unit_file` (the rejected alternative, ignoring INVOCATION_ID): fails only the inside-the-unit test (`0 != 1`, "started by systemd").
- Two assertions were deleted after those runs because no break could fail them independently: `assertIn(UNIT, stderr)` (subsumed by RESTART) and the pid/signature unchanged check (subsumed by `bot_running`). I did not re-run the breaks after that deletion; the final 12-test run passed.
- Status listing and tracked-diff hash of the task checkout: the hash before scratch creation was 1f597f7 and the listing was the 2 modified files. After the run the hash was 18479d5, because I removed those two assertions from the task checkout during the run, so the before and after records do not match. No break was ever made in the task checkout.

## Clean
- codegen, build: not set.
- lint: `bash -n` and `shellcheck -S warning` on scripts/question-bot.sh pass; `py_compile` of the test passes. I did not run the full `commands.lint` string.
- Diff stat against origin/main: 3 files, 24 insertions, 3 deletions.
- Searched tests, docs, and commands for the old message text; found only "cannot reach" in exit-4 descriptions (docs/guide.md, commands/manage.md), which are unchanged.

## Invariants
Rules agree across agents: docs and manage.md describe exit 4 only, and it is unchanged. Merging stays gated and plugin paths stay portable: untouched.

## Unverified assumptions added
None.

## Out-of-scope findings
Local `main` is behind origin/main (7e40174 vs 3af2768). Anyone who bases a branch on local `main` will miss ENG-128.
