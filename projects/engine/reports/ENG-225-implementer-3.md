# ENG-225 implementer report (3)

- Ticket ENG-225, branch `eng-225-drive-end-classify`, tip `3c11ae1f28e00bc4902a2f730488bfb123a8a237` (two commits on `origin/main` 2828c80), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-225-drive-end-classify`.
- Prerequisites: python3, bash, shellcheck present. No runtime mismatch.

## Files touched

- `scripts/drive-end.py` (new, +x): `classify` CLI, `summarize`, `End`, `DriveEndError`; header states the contract.
- `scripts/drive-loop.sh`: writes `HH:MM board: Q<n> <path>` or `HH:MM board: none` right after the log name loop, before the `# drive loop:` header; failed read falls to `none` (`|| board_next=""`); header comment mentions the mark.
- `docs/guide.md`, `commands/manage.md`: the drive-log sentences mention the `board:` line.
- `tests/acceptance/test_drive_end.py` (new, 25 tests): classify, end, new, notify, usage, API, mark-ignored by status/cost.
- `tests/acceptance/test_drive_loop.py`: two new tests (mark line with a board; `none` for no board, no `next:`, a directory, loop still ends exit 0); the frozen-clock test's first-line assertion edited.

## Tests

- `test_drive_end.py`: 25 pass. `test_drive_loop.py`: 64 pass. `bot/tests`: 155 ok (61 skipped, discord.py absent locally). `test_allow_coverage.py`: 19 ok.
- Single-file command for the spec files: `python3 -m unittest discover -s tests/acceptance -p test_drive_end.py` (and `-p test_drive_loop.py`); `commands.acceptanceSetup` is empty. Both pass.
- Invariants encoded: eight keys in order; class from the right line; last line of a kind decides; pause only for `running`; `end` from `ended` line, mtime, and a live `drive-` lock only; failed `lock.sh` is exit 1; `lock.sh` not called for ended or fresh logs; `new` filter and numeric ascending sort; board never written; notify table; exit codes; `summarize` equals `classify` output; `control.py status` and `drive-cost.py` output unchanged with a mark line.

## Pre-existing tests edited

- `tests/acceptance/test_drive_loop.py:test_log_names_are_exclusive_and_sorted_under_a_frozen_clock`: first-line assertion now expects `board: none` on line 0 and the header on line 1. Allowed by the ticket Scope ("the first-log-line assertion named in Scope").

## Doc claims

- `scripts/drive-loop.sh` header: "Its first line is `HH:MM board: Q<n> <QUESTIONS.md path>` (the board's `next:` id when the loop started), or `HH:MM board: none` when the board has no such line." True per the mark block (also `none` when the board is missing or unreadable; the comment says "has no such line", which holds for those too in effect, since no line is read).
- `docs/guide.md` and `commands/manage.md`: "opens with a `board:` line (the board's next question id and path when the loop started, or `none`)": same block.
- `scripts/drive-end.py` header: each statement read against `summarize`, `end_of`, `classify`, `new_items`, `main`. Behavior beyond the ticket: a mark path that exists but cannot be read gives `new: -` (the ticket left it open); a named board that cannot be read exits 1.

## Pinned outputs

None (no engine output pinned).

## Mutation checks

`mutation-items.sh` at final tip: `at 3c11ae1f28e00bc4902a2f730488bfb123a8a237 a6313c27e6e1069d`. The table was built incrementally while three test edits landed (an added stale-pause assertion, an id-sort test, stderr-prefix assertions); each affected item was re-broken at its final text. Line numbers below are as of the run that failed them and can be off by a few lines from the final file; the failing test name is exact.

Ran in scratch `mutate-225` (branch plus copies of later edits, committed there; removed after). `tree-record.sh` of the task checkout before scratch creation: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`; after (task checkout clean at the final commit, scratch removed): empty listing, same hash. The checks needed no provisioning (stdlib only, no codegen). Each break reset by `git checkout -- <file>` and `git diff --exit-code`.

| test (item) | break in production code | failing assertion |
|---|---|---|
| `test_prints_the_eight_keys...` | `render` swaps `end` and `class` | test_drive_end.py:116 |
| `test_class_and_reason...` rows stop/cap/yield | classify order (STOP,CAP,YIELD) and (YIELD,STOP,CAP); `m.group(1)` reason blanked | :134 (class and reason tuple) |
| same, wait/drained rows | return `"wait"` always for not-run lines | :134 |
| same, nochange/none/pause/empty-reason rows | `== "no"` to `== "yes"`; drop `or "-"` | :134 |
| `test_the_last_line_of_a_kind_decides` (three claims: last stopped wins; `changed=yes` not nochange; last pass `changed=no` is nochange) | `found[-1]` to `found[0]`; `== "no"` to `== "yes"` | :139, :141, :143 |
| `test_pause_needs_a_running_log...` | drop `end == "running"`; `any` pause line instead of last non-pass line | :152/:154 (stale interrupted case), :148 |
| `test_counts_and_cost` (passes not counting `not run`/limit lines; two pauses; last cost; no cost is `-`) | PASS regex without `:`; pauses capped at 1; first cost line | :161 (passes/pauses/cost), :162 |
| `test_end_states` | `ended` check forced off; `OLD_SECONDS` 1000; `<= 0` for freshness; no lock check | :169/:171/:172 |
| `test_a_live_drive_lock_keeps_an_old_log_running` | lock status for `dirname(log)` instead of grandparent; no lock check | :177 |
| `test_an_interactive_lock_does_not_keep...` (rejected alternative: any lock keeps it running) | `or bool(locks)` | :179 |
| `test_lock_failure_is_an_error_never_interrupted` | `if False` on lock.sh failure; `except` of the wrong class in `main` | :186/:188 |
| `test_lock_is_not_called_for_an_ended_or_fresh_log` | ended check off; freshness check off | :193 |
| `test_lists_open_and_answered_items...` | `>` for `>=`; drop answered; drop the open-or-answered filter | :199 |
| `test_ids_sort_by_number_not_by_text` (rejected alternative: text sort) | `key=lambda i: i.id` | :206 |
| `test_no_new_items` rows (above mark, file gone, directory) | mark with `none` accepted as a number; unreadable path raises | :219 (row bodies) via mark-handling breaks |
| `test_log_without_a_usable_mark...` (no line; `board: none`) | `mark.group(1) is None` check dropped | :217 |
| `test_board_argument_replaces_the_marks_path` (rejected alternative: mark's path) | `path = mark.group(2)` | :222 |
| `test_unreadable_board_argument_exits_1` | `raise` disabled; `read_text` returns `""`; wrong except class | :236 |
| `test_the_board_is_never_written` (digest and mtime) | append a byte to the board after reading | :242 |
| `test_notify_table` rows (stop, cap, yield, wait, drained, nochange, none, each new empty/not) | `yield` notifies; `cap` dropped from stop/cap; drop the `bool(new)` term; notify rendered as a string | :264 (per row) |
| `test_interrupted_notifies...` | interrupted returns False | :270 |
| `test_running_notifies_only_for_a_pause` | running pause returns False | :274 |
| `test_usage_errors_exit_2` rows (none, bogus, footer, no log arg, extra arg) | `argv[0] != "classify"` dropped; accept 4 args | :288 |
| `test_unreadable_log_exits_1` | `read_text` returns `""`; `main` catches another class | :295 |
| `test_summarize_equals_what_classify_prints` (int/bool/list types, values) | `passes` as str; `notify` as str; `new` as str | :305, :307, :308 |
| `test_summarize_raises...` (log, board) | `read_text` returns `""`; board `raise` disabled | :317, :318 |
| `test_status_and_cost_ignore_the_mark_line` | `control.py` pass count counts any stamped line; `drive-cost.py` counts `board` lines as passes | :338 (control), and a failure in the compare for drive-cost |
| helper assertions `fields` (:92) and `hold_lock` (:102) | script exits non-zero; lock not acquired | the helper assertion itself |
| `test_drive_loop.py:test_log_opens_with_the_boards_next_id_and_path` | mark forced to `none` | :307 |
| `test_drive_loop.py:test_unusable_board_marks_none...` rows (no board, no next, directory) | mark forced to Q; `|| board_next=""` removed (directory row ends the loop); `none` text changed | :326, :328 |
| `test_drive_loop.py` frozen-clock first/second line | `none` text changed; an extra line before the header | :357, :358 |

Base-behavior check: a base loop writes no mark line, so `test_log_opens_with_the_boards_next_id_and_path` (:307) fails there; shown by the forced-`none` break.

## Codegen, build, lint

No codegen or build set. Lint: `bash -n`, `py_compile`, `shellcheck -S warning` (exit 0), `test_allow_coverage`, `migration-check.sh`: all clean. `bot/tests` unit suite passes.

## Invariant check

- Merging stays gated: `drive-end.py` calls no `gh`.
- Rules agree / Plugin paths portable: the two prose edits add no path and match the guide.
- No owner answer lost: the script only reads `bot/board.py` (`parse`, `is_open`), and a test fails if a board is written.
- State upgrades: no state format change (the log gains a line readers ignore); no migration.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds

- Redundant pre-read of the board in `summarize` that made the race branch in `new_items` unreachable: removed (test: `test_unreadable_board_argument_exits_1`).

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 3c11ae1f28e00bc4902a2f730488bfb123a8a237
