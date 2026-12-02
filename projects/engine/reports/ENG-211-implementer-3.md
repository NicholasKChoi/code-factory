# ENG-211 implementer report

Ticket ENG-211, branch `eng-211-question-bot-bot-tree-mismatch`, tip `04d67ee2ea89cd2d9ba9d5f9361fb1ce7be8f5c7`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-211-question-bot-bot-tree-mismatch` (base main 3abbd8d).

## Files
- `scripts/question-bot.sh`: `start` not-enabled refusal outside the unit prints `needs-you:` line, then `  systemctl --user enable --now code-factory-bot.service` on the next line, exits 5, changes nothing; inside-the-unit branch keeps exit 1 and the restart message (reworded to say it runs inside the service); header lists exit 5.
- `commands/manage.md`: Bot step handles the `needs-you:` line (exit 5): command under Needs you, no `issue:`, Handoffs files it once and skips one `$B list` shows open.
- `docs/guide.md`: systemd paragraph states the installed-but-not-enabled case, exit 5, the enable command.
- `tests/acceptance/test_question_bot_service.py`: new enable-command tests (board-set mismatch, `bot/` tree change), inside-the-unit test now also asserts no `needs-you:`.
- `tests/acceptance/test_question_bot_service_edges.py`: stale-bot test expects exit 5 and `needs-you:`.

## Tests
- `test_question_bot_service`, `test_question_bot_service_edges`, `test_question_bot_stale` run from `tests/acceptance`: 20 pass. `commands.unit`: 155 run, OK (61 skipped, discord.py absent). Lint (`bash -n`, py_compile, shellcheck): clean. No build or codegen set.
- Invariants encoded: exit 5 and exact `needs-you:` / enable-command lines; running bot, `bot.pid`, `bot.signature` untouched and no systemctl restart; inside the unit exit 1, restart command, no `needs-you:`.
- Acceptance spec files edited (single-file form `cd tests/acceptance && python3 -m unittest test_question_bot_service test_question_bot_service_edges`): pass. The suite was not run.

## Pre-existing tests edited
- `test_question_bot_service.py`: `test_disabled_unit_with_a_mismatched_bot_running_exits_1_with_the_restart_command` became `..._exits_5_with_the_enable_command` (ticket Scope Tests; examples named). The shared helper `assert_mismatched_bot_left_running` became `mismatch_start` plus `assert_enable_requested`; the inside-the-unit test keeps exit 1 and the restart assertions and gains a `needs-you:` absence assertion.
- `test_question_bot_service_edges.py`: `test_disabled_unit_with_stale_bot_running_exits_1_and_leaves_it` became `..._exits_5_...` with the exit 5 and `needs-you:` assertions (same rule).

## Doc claims
- `scripts/question-bot.sh` header: "5 the service is installed and reachable but not enabled, and the running bot does not match this start (board set, plugin path, or committed bot/ code), so start cannot restart it: nothing was changed, and stdout holds a needs-you: line, then the enable command on the next line" (the `start` branch at the `exit 5`, after the unreachable `exit 4` and the enabled restart return).
- `commands/manage.md` Bot step: "A `needs-you:` line (exit 5 ...) is handled the same way: the command after it ... goes under Needs you ... no `issue:` is logged, and Handoffs files it once, skipping one `$B list` already shows open for the same action." Matches the `normal-shell:` rule beside it and Handoffs' existing skip.
- `docs/guide.md`: "`start` cannot restart it: it changes nothing, exits 5, and prints a `needs-you:` line, then `systemctl --user enable --now code-factory-bot.service` ... once enabled, later starts restart the bot themselves" (enabled branch of `start` restarts via systemctl).

## Bug regression at base
Regression tests: `test_disabled_unit_with_a_mismatched_bot_running_exits_5_with_the_enable_command`, `test_disabled_unit_with_a_changed_bot_tree_exits_5_with_the_enable_command`, and the edges test. Run at base 3abbd8d in scratch `regress-eng-211`: `cd tests/acceptance && python3 -m unittest test_question_bot_service.ReachableService test_question_bot_service_edges`. All three failed on `AssertionError: 1 != 5` (the base prints the restart message and exits 1). The scratch was removed.

## Mutation checks
`mutation-items.sh` line: `at 04d67ee2ea89cd2d9ba9d5f9361fb1ce7be8f5c7 08b048904cc77fe1`; rerun at the final tip printed the same hash. Breaks ran in scratch `mutate-eng-211` (no dependency install needed: stdlib python and bash). Tree record before and after: both empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, matching.

| Item | Break | Failing line |
|---|---|---|
| service.py:144 returncode 5 | `exit 5` to `exit 1` (the base's code) at `scripts/question-bot.sh` new branch | service.py:144 |
| service.py:147 one needs-you line | rename prefix to `need-you:` | service.py:147 |
| service.py:148 enable command on next line | print the restart command instead | service.py:148 |
| service.py:149 no normal-shell | add `echo "normal-shell: x"` after the enable line | service.py:149 |
| service.py:152 and 157 (exit 5, command, board-set mismatch) | exit 1 | service.py:144 via the 157 call |
| service.py:158 pid and signature unchanged | write `x` to the sigfile before exit | service.py:158 |
| service.py:159 no restart call | call `systemctl --user restart` before exit | service.py:159 |
| service.py:161 and 167 (bot/ tree change) | `HEAD:bot` to `HEAD:nonexistent`, the rejected alternative signing only the board set | service.py:144 via the 167 call (`0 != 5`, `running`) |
| service.py:168 pid and signature unchanged (tree test) | write `x` to the sigfile | service.py:168 |
| service.py:177 no needs-you inside the unit | add `needs-you:` to the inside-the-unit branch's stderr | service.py:177 |
| service.py:179 bot still running inside the unit | call `stop` in the inside-the-unit branch | service.py:179 |
| edges.py:8 and 14 returncode 5 | exit 1 | edges.py:14 |
| edges.py:15 needs-you in stdout | rename prefix to `need-you:` | edges.py:15 |

The rows for service.py:144, 147 and 148 reach their lines through the shared helper `assert_enable_requested`. The row for 149 uses `assert_enable_requested` as well.

## Build, lint, codegen
No codegen or build configured. Lint clean (shellcheck present). I did not run the full acceptance suite (acceptance-test's job).

## Invariant check
- Rules agree across agents: `drive.md` and `file.md` exit-4 bullets show a non-zero exit's message and stdout, which covers the new line; no change needed.
- Merging stays gated: upheld, no PR step touched.
- Plugin paths stay portable: upheld, no absolute path added in `commands/manage.md`.

## Unverified assumptions added
None beyond the ticket's (`systemctl --user enable --now`, faked by the test stub, never run).

## Out-of-scope findings
None. One caveat: `enable --now` starts the unit while the mismatched bot still runs, and the unit's own start then hits the inside-the-unit refusal (exit 1) until the owner stops the old bot (`question-bot.sh stop`). The ticket pins the command, so I left it as written.

## Verdict
verdict: needs_review
tip: 04d67ee2ea89cd2d9ba9d5f9361fb1ce7be8f5c7
