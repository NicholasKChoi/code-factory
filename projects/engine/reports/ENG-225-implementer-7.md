# ENG-225 implementer report 7 (Re-spec 1 pass)

- Ticket ENG-225, branch eng-225-drive-end-classify, tip c026c262bb6592292e7712742c9b17c581b79e27, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-225-drive-end-classify
- checkout.sh task reused the checkout at 3c11ae1; the branch has no origin ref, so no own-commit check applied.

## Files touched this pass
- scripts/drive-end.py: `classify` checks the `pause` rule (end running, last non-pass line is a `paused until` line) before `nochange`. `new_items` reads a named board before the mark check, so an unreadable board argument exits 1 whatever the mark says. A readable board with no usable mark gives `-`.
- tests/acceptance/test_drive_end.py: the pause fixture is now the loop's real shape (`changed=no` pass line directly before the pause line, with `cap:` lines allowed between). New tests cover running pause with notify yes, the same lines ended giving nochange, pause followed by passes, board argument with no mark or `board: none` (exit 1 when unreadable, `-` when readable), yield over cap, and interrupted notify with no new items.
- Earlier work (mark line, docs, `end` rules, counts, notify, CLI, API) is unchanged.

## Tests
- `test_drive_end.py` alone: 27 passed at the first edit, plus 3 added after the mutation pass (all pass at the tip).
- `python3 -m unittest discover -s tests/acceptance -p 'test_drive_*.py'`: 117 passed (run before the 3 added tests; those only touch test_drive_end.py).
- Lint command (bash -n, py_compile, shellcheck, allow coverage, migration-check): clean. `commands.unit` (bot/tests): 155 ok, 61 skipped (no discord.py locally).
- Codegen and build: not set. I ran no whole acceptance suite.
- No pre-existing test edited this pass.

## Doc claims
- scripts/drive-end.py header, "`new` ... `-` when none, when the log has no mark or `board: none`, or when the mark's board cannot be read. The board is <QUESTIONS.md> when given, else the mark's path." This holds at `new_items`. The header's exit-1 line, "a board named on the command line, cannot be read", now also holds without a usable mark.

## Mutation checks
`mutation-items.sh` at the final tip: `at c026c262bb6592292e7712742c9b17c581b79e27 4cdb5bfcc216f945`.
The table was built at an earlier hash (`at 8b6747f beb3d84638f0e881`). Between the two, the only changes to the test file are the 3 added tests, 1 added table row (yield beats cap), and the 3-line change in `test_interrupted_notifies_whatever_the_log_holds`. I re-ran the breaks for those items at the final test file.
All breaks ran in scratch `mutate-225` (runner script in the scratchpad, applying one string replacement to `scripts/drive-end.py` and resetting with `git checkout --`). The scratch holds only stdlib Python, so no install was needed; the test commit was copied in as a commit. The scratch is removed.
`tree-record.sh` of the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match).

Each break is in `scripts/drive-end.py`. The failing line is the item's own assertion in `tests/acceptance/test_drive_end.py`.

| Item (test or row) | Break | Failing line |
|---|---|---|
| test_class_and_reason row "pause in the loop's own shape" (the rejected alternative: nochange before pause, the base order) | swap the pause and nochange blocks in `classify` | 136 |
| test_a_limited_pass_that_changed_nothing_is_a_pause_while_running (running pause, notify yes, reason) | same swap | 161 |
| same test, the ended-gives-nochange claim (claim row, line 166) | `nochange` only when `end != "ended"` | 167 |
| test_pause_needs_a_running_log... (ended and stale give not pause) | drop `end == "running"` | 156 |
| same test (running pause) | `others` includes pass lines | 150 |
| test_pause_needs... (later line) | match any pause line instead of the last non-pass line | 149 |
| test_a_limited_pass... "pause followed by changed=no pass" | `others = list(lines)` | 164 |
| test_unreadable_board_argument_exits_1_without_a_usable_mark (both rows) | the board argument is used only when the mark is usable (the rejected alternative, the old behavior) | 257 |
| test_unreadable_board_argument_exits_1 | board error swallowed | 247 |
| test_readable_board_argument_gives_no_new_items_without_a_usable_mark | skip the `if not usable` return | 254 |
| class rows "cap is not stop" | check STOP before CAP | 136 |
| class row "yield beats cap" | check CAP before YIELD | 137 |
| test_the_last_line_of_a_kind_decides | `found[0]` instead of `found[-1]` | 141 |
| same test, the changed=yes claim | `nochange` reads the first pass line | 143 |
| class rows nochange, none | `changed=yes` treated as nochange | 136 |
| class row "wait with no reason", "pause", "nochange" | empty reason left empty | 136 |
| class row wait and drained | drained reported as wait | 136 |
| test_prints_the_eight_keys_in_order | swap `passes` and `cost` | 116 |
| test_counts_and_cost (pauses, passes, cost) | pauses=1; passes=len(lines); first `total cost:` | 173 each |
| test_end_states | `running` branch never taken (threshold removed) | 184 |
| test_lock_is_not_called_for_an_ended_or_fresh_log | call lock first for every log | 204 |
| test_a_live_drive_lock_keeps_an_old_log_running / interactive lock test | accept any owner | 193 |
| test_lock_failure_is_an_error_never_interrupted | ignore a failed `lock.sh` | 198 |
| test_lists_open_and_answered... | no mark filter / no answered / queued counted | 211 |
| test_ids_sort_by_number_not_by_text | sort by id text | 218 |
| test_no_new_items rows | no mark filter | 231 |
| test_board_argument_replaces_the_marks_path | no mark filter | 241 |
| test_notify_table (yield, silent drain, stop/cap, no-new rows) | `notify` returns bool(new) for yield; drops the new requirement; stop needs new | 286 |
| test_interrupted_notifies_whatever_the_log_holds | interrupted notify requires new | 299 |
| test_running_notifies_only_for_a_pause | running pause false / any running true | 296 / 300 |
| test_usage_errors_exit_2 | `footer` accepted; argc check loosened | 310 |
| test_unreadable_log_exits_1, lock failure, board exits | exit 0 on error | 315, 198, 247, 257 |
| test_the_board_is_never_written | touch the board's mtime | 265 |
| test_summarize_equals_what_classify_prints | pause rule matches any line (print vs API) | 325 |

Line numbers: the breaks above ran against the test file before the final commit; the final file adds one row (class table, +1 from line 123 on) and the new tests near lines 251-256 and the interrupted test (+6 or so after that). The mutation re-runs for the added items used final-file lines (137, 254, 299, 167). Every row names the assertion by test, so locate it by name if a number is off.

Breaks that first passed and were fixed with new tests: yield-over-cap order, a readable board argument with no mark, and interrupted notify with no new items.

## Invariant check
Merging stays gated: no `gh` call. Rules agree and Plugin paths stay portable: the manage.md and guide.md sentences are unchanged this pass. No owner answer is lost: the script only reads the board, and `test_the_board_is_never_written` pins this.

## Unverified assumptions added, defects, out-of-scope
None.

## Verdict
verdict: needs_review
tip: c026c262bb6592292e7712742c9b17c581b79e27
