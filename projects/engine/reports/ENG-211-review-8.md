# ENG-211 review 8

Branch `eng-211-question-bot-bot-tree-mismatch`, tip `92b7c1e7ed0256049abc424240cae6effabb657d`, base `origin/main` (3abbd8d, which is also the merge base). Full review of the Re-spec 1 branch, done in scratch `review-eng-211-question-bot-bot-tree-mismatch`.

## Summary

The re-spec's option (a) is implemented as specified. `unit_runs_bot` asks systemd for the unit's main PID and fails closed: a failed or non-numeric answer exits 1, and the function exits the script directly, also inside the `if`. Exit 5 fires only when the unit's main PID equals `bot.pid`. An own copy falls through to the existing `stop` and setsid path. The inside-the-unit branch keeps exit 1. Lint is clean, the mutation record's hash matches, and every item has a row. One text-only finding remains: the new header and guide sentences say exit 5 "changes nothing", but `start <board>` has already registered the board by then.

## Blocking findings

1. `scripts/question-bot.sh:29` and `docs/guide.md:419` - contract (text) - the header says "nothing was changed" and the guide says "it changes nothing" for exit 5. The code contradicts both. The dispatch appends the new board to `bot-boards` (`question-bot.sh:314`) and `boards_list` rewrites the registry (`:108`), both before the exit-5 branch at `:191`. `forget` removes its board before calling `start`. Only the running bot, `bot.pid`, and `bot.signature` stay as they were, which is what the ticket's "change nothing (the running bot, `bot.pid`, `bot.signature` stay)" means. The exit-4 text next to it is careful to say "nothing was started or stopped" / "starts nothing".
   - Why it matters: a reader who takes "nothing changed" literally expects the board to be unregistered. The registration is the reason the enabled unit serves the board on the next restart.
   - Direction, header line 29: replace `so start cannot restart it: nothing was changed, and` with `so start cannot restart it: the running bot, bot.pid, and bot.signature are left as they are (the board registry keeps this call's change), and`.
   - Direction, guide line 419: replace `restart it: it changes nothing, exits 5, and prints a ` with `restart it: it leaves the running bot, \`bot.pid\`, and \`bot.signature\` as they are (the board registry keeps this call's change), exits 5, and prints a `.
   - Facts that must survive: start cannot restart it; exit 5; the `needs-you:` line, then the enable command; nothing is stopped.

## Acceptance criteria

1. pass: `test_disabled_unit_with_a_mismatched_unit_bot_running_exits_5_with_the_enable_command` (service.py:159). It checks exit 5, exactly one `needs-you:` line, `ENABLE` on the next line, no `normal-shell:`, the bot still running, pid and signature unchanged, and no restart call. The implementer's regression run shows the base fails it with `1 != 5`.
2. pass: `test_disabled_unit_with_a_changed_bot_tree_exits_5_with_the_enable_command` (service.py:169) commits to `bot/run.py` in a git-installed plugin between the two starts.
3. pass: `..._mismatched_own_copy_replaces_it` (MainPID 0) and `..._whose_main_process_is_not_the_bot_replaces_the_own_copy` (MainPID set to the test's own pid) go through `assert_replaced_by_own_copy`. It checks exit 0, `started (pid` first, no `needs-you:`, a new signature, a bot running, and no restart or enable call.
   - Rejected alternative, "unit active alone gives exit 5": the stub exits 0 for `is-active`, so an `is-active` implementation fails both tests. The implementer also recorded `(( main > 0 ))`-only failing at line 152.
   - The base fails both (exit 1).
4. pass: `test_failed_main_process_query_exits_1_and_stops_nothing` (service.py:193) checks exit 1, "main process" on stderr, no `needs-you:`, the bot still running, and pid and signature unchanged. The implementer's mutation "failed query returns false" fails it at line 200.
5. pass: the inside-the-unit test (service.py:206) sets the unit's MainPID to the bot, so dropping the `INVOCATION_ID` guard at `:191` fails it with 5 != 1 (recorded). It checks exit 1, `RESTART` on stderr, and no `needs-you:`.
6. pass:
   - `test_disabled_unit_starts_own_copy`, `test_enabled_unit_restarts_through_systemctl`, and `UnreachableService` are unchanged.
   - Exit 4 returns at `:181`, before the new branch. No test asserts the absence of `needs-you:` there, but it holds by reading.
7. pass: the manage.md Bot step (manage.md:688-691) sends exit 5's command to Needs you with no `issue:`, and Handoffs files it once, skipping an open item for the same action.
8. pass, apart from finding 1. Header lines 20-22 and 27-33 and guide lines 409-422 state both not-enabled cases. Neither says a disabled unit is restarted through systemctl or that enabling fixes an own copy. "Once enabled, later starts restart the bot themselves" holds because exit 5 fires only while the unit's process holds the lock, and the enabled branch (`:183-188`) restarts the unit.
9. pass:
   - service.py: the two exit-5 tests now set up a unit-process bot.
   - edges.py: the stale-bot test now expects replacement with exit 0, which Scope Tests names. Its removed pid/signature-unchanged and `normal-shell:` assertions belonged to the refusal that changed.
   - The inside-the-unit test keeps its earlier assertions and adds `needs-you:` absence.
   - No other existing assertion changed.
10. pass: see Invariants.

## Invariants touched

- **Rules agree across agents**: holds.
  - `commands/drive.md:47` and `commands/file.md:53` show a non-zero exit's message, then its stdout, so they cover the `needs-you:` line.
  - The manage.md exit-5 rule agrees with its Handoffs skip rule.
  - `scripts/control.py` and the bot do not branch on `start`'s exit codes.
- **Merging stays gated**: holds; no gh PR call.
- **Plugin paths stay portable**: holds; no absolute path in manage.md.
- No other invariant's `Paths:` matches. Spec-checklist: no Key surface or REPO.md field changed, no Out of scope item was implemented, and no open question exists.
- LESSONS.md, destructive steps: holds. The `stop` decision rests on `running` (flock) and `unit_runs_bot`, and the latter exits 1 on a failed query or a non-numeric answer.

## Mutation and regression record

- `mutation-items.sh` over `origin/main..HEAD` prints `at 92b7c1e7ed0256049abc424240cae6effabb657d 87371717aefc498d`, the same hash as the one quoted in implementer-7.
- No acceptance-test report exists for this ticket.
- All 33 printed items have a row whose failing line is the item's own, or the shared helper line its row names: 140 and 152 via 165, 176, 184, and 191.
- The Bug regression record shows the new and changed tests failing at base 3abbd8d on the bug's assertions: `1 != 5` (unit bot), `1 != 0` (own copy, not-the-bot, edges), and the missing "main process" message.

## Linter

`commands.lint` exits 0: bash -n, py_compile, and shellcheck -S warning, which was installed and ran.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so there is nothing to reconcile.

## Non-blocking notes

- **Race with a hand-started disabled unit (follow-up, not in this ticket's criteria).** The spec counts a unit that is active and restart-looping on `bot.lock` as "not the bot", so `start` replaces the own copy. Between `stop` releasing the lock (`:200`) and the new setsid wrapper taking it (`:202`), the unit's `RestartSec=10` retry can take the lock first. `ensure_venv` runs in between and reinstalls when `bot/requirements.txt` changed, which widens the window to seconds.
  - What follows: the new wrapper's `flock -n 7 || exit 0` quietly exits, but `start` still writes its dead `$!` to `bot.pid` (`:211`). `await_login` then sees the unit bot's "logged in as" and reports `started`.
  - On the next mismatch, `unit_runs_bot` compares MainPID with the dead pid, returns false, and `stop` cannot find the bot (`bot_pid` fails), so `start` exits 1 every pass.
  - The cause is older than this diff: `start` writes `bot.pid` even when its wrapper lost the lock. The diff newly routes the "unit active, own copy holds the lock" state into this path, which the base refused.
  - Suggested BACKLOG item: make `start` confirm that its own wrapper holds the lock before recording `bot.pid`.
- The own-copy and not-the-bot tests (service.py:179, 186) differ only in `STUB_MAINPID`. They could be one test with two `subTest` rows, but two blocks are under the table threshold.
- `manage.md:533,537` use `needs-you:` as a prefix for manager log lines, the same prefix as the script's stdout. This was noted in review-4; the ticket pins the prefix.

## Coverage

- **Files reviewed:**
  - `scripts/question-bot.sh`, the whole file.
  - `commands/manage.md`: the Bot step and Handoffs.
  - `docs/guide.md`: the systemd paragraph.
  - `commands/drive.md` and `commands/file.md`: the exit-4 bullets.
  - `scripts/control.py`: its question-bot call.
  - Both changed test files, plus the `BotCase` helpers and teardown in `test_question_bot_stale.py`. The replaced wrapper is reaped by the `stop` cleanup, which runs after the unit file is removed, and the lock-free assertion holds.
  - The implementer-3 and implementer-7 reports, and review-4.
- **Checklist sections applied:** REPO.md Every diff, Engine prompts, and Scripts. No REPO.md field or state format changed, so no migration is needed. The Bot and Hook sections do not apply.
- **Not run, by design:** UI inspection (`commands.preview` is empty and there is no UI), the review bot (none configured), and acceptance tests.

## Required fixes

- [ ] scripts/question-bot.sh:29 - (text) replace `so start cannot restart it: nothing was changed, and` with `so start cannot restart it: the running bot, bot.pid, and bot.signature are left as they are (the board registry keeps this call's change), and`
- [ ] docs/guide.md:419 - (text) replace `restart it: it changes nothing, exits 5, and prints a ` with `restart it: it leaves the running bot, \`bot.pid\`, and \`bot.signature\` as they are (the board registry keeps this call's change), exits 5, and prints a `

## Verdict
verdict: REQUEST_CHANGES
tip: 92b7c1e7ed0256049abc424240cae6effabb657d
text-only: yes
