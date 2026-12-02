# ENG-211 review 4

Branch `eng-211-question-bot-bot-tree-mismatch`, tip `04d67ee2ea89cd2d9ba9d5f9361fb1ce7be8f5c7`, base `origin/main` (3abbd8d). Full review (first review of this ticket), scratch `review-eng-211-question-bot-bot-tree-mismatch`.

## Summary

The diff does what the ticket says, and lint, the mutation record, and the Bug regression record are all clean. But the ticket rests on a false premise, and the diff states that premise as fact in three places. The ticket says enabling the unit lets later starts restart the bot. That is not true when the running bot is the script's own copy, and the new tests set up exactly that case. Fixing it means changing behavior or the command the ticket pins, so the verdict is NEEDS_SPEC.

## Blocking findings

1. `scripts/question-bot.sh:175-178`, `docs/guide.md:416-420`, `scripts/question-bot.sh:25-28` (header) - contract - the printed `systemctl --user enable --now code-factory-bot.service` does not end the loop when the mismatched running bot is the script's own copy. The new messages say it does: the guide's "once enabled, later starts restart the bot themselves", the header's "so later starts restart the bot themselves", and the stdout line's "so the factory can restart the bot itself".
   - **How it happens.** With the unit installed but disabled and no bot running, `start` starts its own setsid copy (lines 184-196). That copy holds `bot.lock` on fd 7 (line 194). Criterion 4 pins this path, and both new tests and the edges test reach their mismatch from it: `self.start()` with `enabled=False`, which `test_disabled_unit_starts_own_copy` shows prints `started (pid`.
   - **The owner runs the command.** `enable --now` starts the unit, whose `ExecStart` is `question-bot.sh run` (line 247). `run_foreground` stops at `flock -n 7 || { ...; exit 1; }` (line 216) because the own copy still holds the lock, and `Restart=always` repeats that every 10 s.
   - **The next manager pass.** `start` takes the enabled branch (lines 167-172), which calls `systemctl --user restart` without ever calling `stop` on the own copy. The unit fails on the lock again. `await_login` times out after 45 s because the refusal goes to the journal, not `bot.log`, and `start` exits 1.
   - **Result.** manage.md logs a fresh `issue:` every pass. That is the same symptom the issue reports, now behind a handoff the owner has already answered.
   - **What does work.** The command fixes things only when the running bot is the unit itself, active but disabled. That was likely the case in the issue's own report, since the owner's `systemctl restart` there did replace the bot.
   - **Why it matters.** The owner follows the instruction, it fails, and the loop the ticket exists to end goes on.
   - **Direction.** The spec must decide how a mismatched own-copy bot gets replaced (see Spec gaps). The code cannot fix this alone without changing the pinned command or the "changes nothing" rule.

## Acceptance criteria

1. pass (as specified): exit 5, a `needs-you:` line followed by the enable command, and pid, signature, and bot left as they were. Covered by `test_disabled_unit_with_a_mismatched_bot_running_exits_5_with_the_enable_command` (service.py:152). The base exits 1, as recorded in the implementer's regression run (`1 != 5`).
2. pass: `test_disabled_unit_with_a_changed_bot_tree_exits_5_with_the_enable_command` (service.py:161) commits to `bot/` between two starts.
3. pass: the inside-the-unit test (service.py:170-179) keeps exit 1 and `RESTART` on stderr, and now also asserts there is no `needs-you:`. The new branch is guarded by `-z ${INVOCATION_ID:-}` (line 175).
4. pass: `test_disabled_unit_starts_own_copy`, `test_enabled_unit_restarts_through_systemctl`, and `UnreachableService` are unchanged. No test asserts that the exit-4 output has no `needs-you:` line, but the code exits 4 at line 165, before the new branch, so it holds by reading.
5. pass: the manage.md Bot step covers exit 5: the command goes under Needs you, no `issue:` is logged, and Handoffs files it once, skipping an open item. This matches the Handoffs skip rule (manage.md:555-556).
6. pass as written, but it carries the false claim in finding 1. The text gives the case, exit 5, and the enable command.
7. pass: the disabled-unit test was renamed with its expectation moved to exit 5 (Scope Tests names it as an example). The edges test moved from exit 1 to exit 5. The inside-the-unit test keeps all its earlier assertions (inlined from the old helper) and adds one. No other assertion changed.
8. fail as a whole: there is no INVARIANTS.md regression (see below), but finding 1 means the fix does not hold for the own-copy case.

## Invariants touched

- **Rules agree across agents**: holds. `commands/drive.md:47` and `commands/file.md:53` show the message and stdout of a non-zero exit, which covers the new stdout lines. The manage.md exit-5 rule matches its Handoffs skip rule. `scripts/control.py` does not branch on `start`'s exit codes.
- **Merging stays gated**: holds. No gh PR call was added.
- **Plugin paths stay portable**: holds. No absolute path was added to manage.md.
- No other invariant's `Paths:` matches.

## Mutation and regression record

- `mutation-items.sh` over `origin/main..HEAD` prints `at 04d67ee... 08b048904cc77fe1`, the same hash as the implementer report. All 16 items have a row whose failing line is the item's own, or the shared helper line the row names (service.py:144 via 157 and 167, edges.py:14 via 8).
- The Bug regression record shows all three regression tests failing at base 3abbd8d on `1 != 5`, the assertion that names the bug.

## Linter

`commands.lint` exits 0 (bash -n, py_compile, shellcheck -S warning). No findings.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so there is nothing to reconcile.

## Non-blocking notes

- `commands/manage.md:533,537` already use `needs-you:` as a prefix for manager log lines, and the script's stdout now uses the same prefix. The manager reads the script output in context, so this is unlikely to confuse it. The ticket pinned the prefix.
- The guide's parenthetical "(a changed board set or committed `bot/` code)" leaves out a changed plugin path, which the header names. That is incomplete, not false.
- `forget` while boards remain calls `start`, so it can now exit 5 as well. The header covers this ("Exit codes of start, and of forget while boards remain"), and no prompt calls `forget`.

## Coverage

- **Files reviewed:** `scripts/question-bot.sh` (all of `start`, `stop`, `run_foreground`, `install_service`, `service`, the dispatch), `commands/manage.md` Bot step and Handoffs, `docs/guide.md` systemd paragraph, `commands/drive.md` and `commands/file.md` bot bullets, both changed test files and `test_question_bot_stale.py` helpers, and issue #293.
- **Checklist sections applied:** REPO.md Every diff, Engine prompts, and Scripts. No REPO.md field or state format changed, so no migration is needed.
- **Not run, by design:** UI inspection (`commands.preview` is empty, and there is no UI), review bot (none configured), and acceptance tests.

## Spec gaps

- Scope (`start` not-enabled refusal) - when the mismatched running bot is the script's own setsid copy, not the unit, the pinned `systemctl --user enable --now` starts a unit that fails on `bot.lock` (`run_foreground` `flock -n 7`). The enabled branch of later starts then calls `systemctl restart` without stopping the own copy, so the loop goes on and every pass logs an `issue:`. The spec must pick one fix: (a) the not-enabled branch replaces an own copy itself (`stop`, then start a new own copy), with exit 5 reserved for a running unit (for example when `systemctl --user is-active` succeeds); (b) the enabled branch stops a running own copy before `systemctl restart`; or (c) the printed owner command stops the old bot first. It must then add a criterion for the own-copy case. The guide, header, and stdout claims that later starts restart the bot themselves must stay true for both kinds of running bot.

## Verdict
verdict: NEEDS_SPEC
tip: 04d67ee2ea89cd2d9ba9d5f9361fb1ce7be8f5c7
