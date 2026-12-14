# ENG-225 review (4)

Branch `eng-225-drive-end-classify`, tip `3c11ae1f28e00bc4902a2f730488bfb123a8a237`, base `origin/main` (2828c80). First review of this ticket (full range, not delta mode). Scratch `review-eng-225-drive-end-classify`.

## Blocking findings

1. `scripts/drive-end.py:124-126` - contract - When the log has no `board:` line, or has `board: none`, `new_items` returns before it reads the board named on the command line, so an unreadable named board exits 0. The ticket CLI says exit 1 "when the log, or a board named on the command line, cannot be read", and the header this diff adds (`drive-end.py:25`) says the same. Reproduced: a log `10:00 board: none` / `10:10 ended`, run with `classify <log> /tmp/.../missing.md`, prints all eight keys and exits 0. Production reaches this: `drive-loop.sh` writes `board: none` for a missing or id-less board, and logs from before this change have no mark, so any caller that passes its project's board (the bot sweep ENG-226 will add) hits it. Why it matters: the caller is told the board was read when it was not, and the header contradicts the code. Direction: when `board_arg` is given, read it (raising `DriveEndError` on `OSError`) before the mark check, and still return `[]` for a missing or `none` mark. Add a test that fails at this tip.
   criterion: new: With the `<QUESTIONS.md>` argument given, a board that cannot be read exits 1 with a message on stderr also when the log has no `board:` line or has `board: none`.

2. `ENG-225-implementer-3.md` Mutation checks - test - The record's hash matches (`at 3c11ae1f… a6313c27e6e1069d` both in the report and in `mutation-items.sh` at this tip), so I checked it row by row. Many items printed by `mutation-items.sh` have no row, or their row cites a line that is not the item's own assertion. The report itself says its line numbers "can be off by a few lines".
   - Items with no row: `test_drive_end.py:115` (returncode in the key-order test), `:150` (ended log is not `pause`), `:187` (`assertNotIn("interrupted")`), `:192` (ended log with broken flock), `:237` (`missing.md` in stderr), `:290` (usage error prints nothing on stdout), `:296` (`drive-missing.md` in stderr), `:306` (`isinstance End`), `:311` (field-by-field equality with `classify`), `:337` and `:339` (status/cost test returncode and data precondition); `test_drive_loop.py:306` (exit 0), `:308` (header on line 2).
   - Rows that cite a line which is not an assertion of their item: `:169/:171/:172` (the assertions are :171-:173), `:179` (:181), `:217` for `test_log_without_a_usable_mark…` (its assertions are :222/:224), `:222` for `test_board_argument_replaces_the_marks_path` (:229/:231), `:242` (:243/:244), `:270` (:271), `:274` (:275), `:288` (:289/:290), `:305/:307/:308` (the isinstance lines are :306-:310), `:317/:318` (:318/:320); `test_drive_loop.py:326` (the assertions are :327/:329).
   - Name claims with no claim rows (claim words plus a failing assertion that checks the claim). Examples: `test_prints_the_eight_keys_in_order_one_line_each` (eight keys / in order / one line each), `test_lists_open_and_answered_items_at_or_above_the_mark_ascending` (open / answered / at or above the mark / ascending), `test_status_and_cost_ignore_the_mark_line` (status / cost), `test_unusable_board_marks_none_and_the_loop_still_ends` (marks none / still ends), `test_lock_failure_is_an_error_never_interrupted` (error exit / never interrupted).

   Why it matters: an assertion no recorded break fails cannot be shown to be able to fail. Direction: re-run the mutation checks at the final tip and record one row per item `mutation-items.sh` prints, giving the item's `file:line` and the failing assertion's exact `file:line`, plus one claim row per claim in each test name. Delete any assertion no break can fail.

## Acceptance criteria

1. Mark line `board: Q<n> <abs path>` first, before the header - pass (`test_drive_loop.py:299-308`; a base loop writes no mark, so :307 fails there).
2. `board: none` for no board, no `next:`, a directory; loop still ends exit 0 - pass (`test_drive_loop.py:310-329`; `|| board_next=""` at `drive-loop.sh:216` keeps `set -e` from ending the loop).
3. Eight keys, in order, one line each - pass (`test_drive_end.py:111-116`, `render` at `drive-end.py:163-166`).
4. One fixture per class, reason from the right line - pass on the fixtures. But the `pause` fixture is not the shape the loop writes: see Spec gaps.
5. Last stopped line decides; `changed=yes` not nochange; pause running vs ended - pass (`:136-154`).
6. `end` states, `drive-` lock, interactive lock - pass (`:165-193`).
7. Notify table - pass as the ticket states it (`:247-279`). The `running`+`pause` row never fires for a real usage-limit pause: see Spec gaps.
8. `new` filter, no mark, board argument, unreadable board argument exits 1 - **fail**: an unreadable board argument exits 0 when the log has no mark or `board: none` (Blocking 1). The rest passes (`:196-244`).
9. passes/pauses/cost counts - pass (`:156-162`).
10. Exit codes 2/1, lock failure exits 1 and never prints `interrupted` - pass (`:183-188`, `:283-296`).
11. `summarize` equals `classify`, imported by path; `DriveEndError` - pass (`:298-321`).
12. Pre-existing tests keep their assertions except the first-line one; status and cost unchanged with a mark - pass. Only `test_log_names_are_exclusive_and_sorted_under_a_frozen_clock` changes, which Scope allows (`test_drive_loop.py:357-358`). Status and cost are covered by `test_drive_end.py:325-339`.
13. Guide and manage.md mention the `board:` line - pass (`docs/guide.md:509`, `commands/manage.md:1508`, worded alike; no other prose lists the log's contents).
14. No INVARIANTS.md regressions - pass (below).

## Invariants touched

- Merging stays gated (`scripts/**`): holds. `drive-end.py` runs only `bash lock.sh status`, and no `gh`.
- Rules agree across agents (`commands/**`): holds. The two prose edits match each other and the script.
- Plugin paths stay portable: holds. The prose adds no path.
- No owner answer is lost: holds. The board is opened read-only, and `test_drive_end.py:239-244` checks its digest and mtime.
- State upgrades: no state format change. The log gains a line its readers ignore, and the ticket rules out a migration.

## spec-checklist

- Contracts: `End` field names, the CLI keys and `DriveEndError` match the ticket and `design/M5.md` Contracts. The `summarize` seam the design names stays open.
- Scope: no `footer` subcommand, and no bot or `control.py` change. No open question was answered with an invented constant (120 s comes from the design).
- Naming: fine. The other Engine items' paths are not touched, except the gh one, which holds.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning, test_allow_coverage 19 OK, migration-check) passes clean. `scripts/drive-end.py` is executable.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- `tests/acceptance/test_drive_end.py:250-257`: each `test_notify_table` row carries a third element, `"ended"`, that the loop discards (`for cls, lines, _`). It is a dead field and can be dropped.
- `scripts/drive-loop.sh:22-23`: the header says `board: none` is written "when the board has no such line". A missing or unreadable board also gives `none`. The sentence is not contradicted, but it could name those cases, as `drive-loop.sh:214-215` does.
- `scripts/drive-end.py:96`: if the log is deleted between the read and `os.stat`, a `FileNotFoundError` escapes as a traceback (exit 1) rather than a `DriveEndError`. This is a narrow window, and the bot sweep drops deleted logs anyway.
- `scripts/drive-loop.sh:216`: the `sed` accepts `[[:space:]]*` after the id, while `bot/board.py:52` `NEXT` accepts `[ \t]*`. The difference only matters for a `\r` line end, which board.py itself would not parse.

## Coverage

Reviewed:
- `scripts/drive-end.py` (all of it)
- `scripts/drive-loop.sh` (the mark block and header, plus the log writes at :530-694 traced for line shapes)
- `docs/guide.md`, `commands/manage.md` (the changed sentences, plus a grep for other drive-log descriptions)
- `tests/acceptance/test_drive_end.py`, `tests/acceptance/test_drive_loop.py` (the diff)

Compared against siblings `scripts/drive-cost.py` (header contract style) and `bot/board.py:43` (the import-by-path pattern), and `scripts/lock.sh` status/owner for the `drive-` owner (`drive-loop.sh:174`).

REPO.md Review checklist:
- Every diff: no REPO.md field changed, so no readers or migration are needed. Rules agree was checked by grep.
- Scripts: the usage header matches the parsing and exit codes. No destructive step, no git commands.
- Engine prompts: the prose edits add no step.

Two probes were run in `/tmp/claude/review-ENG-225`. I ran no acceptance tests.

## Spec gaps

- Ticket Scope `class` (and `design/M5.md` Contracts `class`) - The spec orders `nochange` ahead of `pause`. But `drive-loop.sh:615` always writes the limited pass's own `pass N: <result> changed=<moved>` line before the `pass N hit the usage limit; paused until` line (`:637`), and a usage-limited pass that moved nothing logs `changed=no`. So while the loop sleeps through a real pause, `classify` prints `class: nochange` and `notify: no`, never `pause`/`yes`. Reproduced: `pass 1: ok changed=yes`, `pass 2: error changed=no`, `pass 2 hit the usage limit; paused until 12:30` on a fresh log gives `end: running`, `class: nochange`, `notify: no`. The design's notify row `running | pause | yes` (owner decision 2026-12-08), which the bot's pause notice rests on, therefore cannot fire in the common case. The fixtures (`test_drive_end.py:129,146,274`) pass only because they put a `changed=yes` pass from an earlier pass before the pause line. The designer or ticket author must decide the class order for a running log. One option: for `end: running`, check the last-non-pass-line `paused until` rule before `nochange`, or apply `nochange` only to an ended log. They must also make the pause criterion's fixture the loop's real shape (the limited pass's `changed=no` line directly before the pause line).

## Verdict

verdict: NEEDS_SPEC
tip: 3c11ae1f28e00bc4902a2f730488bfb123a8a237
