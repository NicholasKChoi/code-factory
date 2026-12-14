# ENG-225 review (8)

Branch `eng-225-drive-end-classify`, tip `c026c262bb6592292e7712742c9b17c581b79e27`, base `origin/main`. This is the first review after Re-spec 1. The manager passed no approved tip, so I reviewed the whole branch, not a delta. Scratch `review-eng-225-drive-end-classify`.

## Blocking findings

1. `scripts/drive-end.py:17-18` - contract (text) - The header says `notify` is yes when the log is "running with a pause line". The code (`owner_needed`, `drive-end.py:147-148`) says yes only for `class: pause`, and that class needs the last non-pass line to be the pause line (`:114-116`). So a running log can hold a pause line and still give `notify: no`.
   - Reproduced: a fresh log with `pass 1: error changed=no`, then `pass 1 hit the usage limit; paused until 10:30`, then `pass 1: ok changed=yes`, then `issue: pass 1 loaded more than code-factory: x` prints `end: running`, `class: none`, `notify: no`, `pauses: 1`.
   - Production reaches this: `drive-loop.sh:623-629` writes `issue:` lines after the redone pass's line, and driver passes write `agent:` lines.
   - Why it matters: ENG-226 and ENG-227 code against this header, and the sentence says more than the code does.
   - Direction: replace lines 17-18 with exactly
     "  notify   yes | no: whether the owner is needed (ended with stop or cap, or with wait, drained,
                nochange, or none while `new` is not `-`; interrupted; running with class `pause`)"
   - Facts kept: ended with stop or cap is yes; ended with wait, drained, nochange, or none is yes while `new` is not `-`; interrupted is yes; the yes/no values. Only the running condition changes.

2. `ENG-225-implementer-7.md` Mutation checks (with `ENG-225-implementer-3.md`) - test - The hash check passes: `mutation-items.sh origin/main` prints `at c026c262… 4cdb5bfcc216f945`, the same hash report 7 quotes, so I checked the rows one by one. No acceptance-test report exists for this ticket.
   - Report 3's rows for `test_drive_end.py` do not count: they were run against `scripts/drive-end.py` before commit 8b6747f changed it. Its `test_drive_loop.py` rows still count, because neither `drive-loop.sh` nor that test changed after them.
   - Report 7 says its line numbers come from an older test file, and that a reader should "locate it by name if a number is off". The rule needs the item's own failing `file:line`. The gaps:
   - **Items with no row:**
     - `test_drive_end.py`: `:92` (the `fields` helper's returncode), `:102` (the `hold_lock` ACQUIRED check), `:115`, `:146` (a last `changed=no` pass is nochange), `:163` (reason of the running pause), `:175` (no cost gives `-`), `:186` (old log, no lock, is interrupted), `:346`, `:348`, `:365`, `:366`, `:367`.
     - `test_drive_loop.py`: `:306`, `:308`, `:327`, `:329`.
     - Rows with no break that fails them:
       - the `:135` class table rows "stop", "yield is not stop", "empty log body", and "pause then passes";
       - the `:229` rows "board file gone" and "mark path is a directory" (the only break, "no mark filter", fails only "mark above every item");
       - the `:314` rows `[]` and `["bogus", log]`;
       - the `:113` per-log rows.
   - **Rows whose failing line is not an assertion of their item:**

     | Cited | Actual assertion |
     |---|---|
     | `:136` | `:137` |
     | `:141` | `:142` |
     | `:143` | `:144` |
     | `:149`, `:150`, `:156` | `:151`, `:153`, `:155`, `:157` (`:156` is the `stale =` line) |
     | `:161` | `:162` |
     | `:164` | `:165` |
     | `:173` | `:174` |
     | `:184` for "running branch never taken" | `:185` (that break fails it, not `:184`) |
     | `:193` | `:190` / `:194` |
     | `:198` | `:199`-`:201` |
     | `:204` | `:205` / `:206` |
     | `:211` | `:212` |
     | `:218` | `:219` |
     | `:231` | `:232` |
     | `:241` | `:242` / `:244` |
     | `:247` | `:248`-`:250` |
     | `:257` | `:262` / `:263` (`:257` is the `missing =` line) |
     | `:265` | `:269` / `:270` |
     | `:286` | `:289`-`:291` |
     | `:296` / `:300` | `:303` / `:307` |
     | `:310` | `:317` / `:318` |
     | `:315` | `:322`-`:324` |
     | `:325` | `:334`-`:339` |
     | report 3's `test_drive_loop.py:326` | `:327`-`:329` |

   - **Test-name claims with no claim row:**
     - `test_prints_the_eight_keys_in_order_one_line_each` ("eight keys", "one line each"; only "in order" has a break);
     - `test_lists_open_and_answered_items_at_or_above_the_mark_ascending` (open / answered / at or above / ascending as separate claims);
     - `test_ids_sort_by_number_not_by_text`;
     - `test_lock_failure_is_an_error_never_interrupted` (error exit / never interrupted);
     - `test_summarize_raises_for_an_unreadable_log_and_board` (log / board);
     - `test_status_and_cost_ignore_the_mark_line` (status / cost);
     - `test_unusable_board_marks_none_and_the_loop_still_ends` (marks none / still ends).
   - Why it matters: an assertion that no recorded break fails has not been shown to be able to fail. Review 4 raised this same gap and it is still open.
   - Direction: re-run the breaks at the final tip. Record one row per item `mutation-items.sh` prints, each with the item's `file:line` and the exact `file:line` of the assertion that fails. Add one claim row per claim in each test name. Delete any assertion that no break can fail.

## Acceptance criteria

1. Mark line first, before the header - **pass**. `test_drive_loop.py:299-308`; a base loop writes no mark, so `:307` fails there.
2. `board: none` for no board, no `next:`, or a directory, and the loop still ends with exit 0 - **pass**. `test_drive_loop.py:310-329`; `|| board_next=""` at `drive-loop.sh:216`.
3. Eight keys in order - **pass**. `test_drive_end.py:111-116`; `render` at `drive-end.py:166-169`.
4. (respec 1) One fixture per class, reason from the right line, and a pause fixture in the loop's real shape - **pass**. `:118-137`; the row at `:130` is `[PASS_NO, PAUSE]`.
5. (respec 1) A real-shape running pause gives `pause` with notify yes; the same lines ended give nochange - **pass**. `:159-167`; with nochange checked first, `:162` gets `nochange`.
6. (respec 1) The last `stopped` line decides; `changed=yes` is not nochange; pause followed by pass lines; ended is not pause - **pass**. `:139-157`.
7. `end` states, `drive-` lock, interactive lock - **pass**. `:182-206`.
8. Notify table - **pass**. `:274-307`: yield with new gives no; wait with and without new; interrupted; running+pause; running+other.
9. (respec 1) `new`: filtering, no mark, missing or directory mark path, board argument, and an unreadable board argument exiting 1 even without a usable mark - **pass**. `:210-263`; `new_items` at `drive-end.py:123-141` reads `board_arg` before the mark check.
10. passes, pauses, and cost counts - **pass**. `:169-175`.
11. Exit codes 2 and 1, and a lock failure exits 1 without `interrupted` - **pass**. `:196-201`, `:311-324`.
12. `summarize` equals `classify`; `DriveEndError` - **pass**. `:326-349`.
13. Pre-existing tests keep their assertions except the first-line one - **pass**. Only `test_drive_loop.py:357-358` changes, which Scope allows. Status and cost stay the same with a mark (`test_drive_end.py:353-367`).
14. Guide and manage.md name the `board:` line - **pass**. `docs/guide.md:509`, `commands/manage.md:1508`.
15. No INVARIANTS.md regressions - **pass** (see below).

## Invariants touched

- Merging stays gated (`scripts/**`, `commands/manage.md`): holds. The new code calls no `gh`; `drive-end.py` only runs `lock.sh status`.
- Rules agree across agents (`commands/**`): holds. The manage.md sentence agrees with the guide and with `drive-loop.sh`.
- Plugin paths stay portable: holds. The prose adds no path.
- No owner answer is lost: holds. The board is only opened for reading, and `test_drive_end.py:265-270` checks its digest and mtime.
- State upgrades: not touched. No state format changes, and the ticket rules out a migration.

## spec-checklist

- Contracts: the CLI keys, the `End` fields, `summarize`, and `DriveEndError` match the ticket and `design/M5.md` Contracts. The `summarize()` seam the design names for `control.py status` stays open.
- Scope: no `footer` subcommand and no bot or `control.py` change. 120 s comes from the design, not an invented constant.
- Naming: fine. No new `gh` call. No plugin path in commands.

## Lint

`commands.lint` passed clean in the scratch: bash -n, py_compile, shellcheck -S warning (`/usr/bin/shellcheck` present), test_allow_coverage (19 OK), and migration-check. `scripts/drive-end.py` is executable.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `test_drive_end.py:275-283`: each `test_notify_table` row carries a third element, `"ended"`, that the loop discards. It is a dead field. `empty.md` is also rewritten inside the loop on every row.
- `drive-end.py:112-113`: when a log holds both a `wait` and a `drained` not-run line, the last one decides, while the ticket's first-match order would pick `wait`. The loop breaks right after writing either line (`drive-loop.sh:570-573`), so a real log holds at most one.
- `drive-end.py:96`: if the log is deleted between the read and `os.stat`, the `FileNotFoundError` escapes as a traceback instead of a `DriveEndError`. Review 4 also noted this.
- `drive-loop.sh:22-23`: the header says `board: none` is written "when the board has no such line". A missing or unreadable board also gives `none`. The sentence is not contradicted, but it is narrower than `:214-215`.
- `drive-end.py:126`: an empty-string board argument counts as absent (`board_arg or ...`). No caller exists yet.

## Coverage

Reviewed:
- `scripts/drive-end.py` (all of it).
- `scripts/drive-loop.sh`: the mark block and header, plus the log writes at `:534-694`, traced for line shapes, pause order, and `issue:` and `agent:` lines after a pause.
- `commands/manage.md` and `docs/guide.md` (the changed sentences).
- `tests/acceptance/test_drive_end.py` (all of it) and the `test_drive_loop.py` diff.
- `bot/board.py` `is_open` and `parse`, the import-by-path target.
- `mutation-items.sh` over the full range, compared with the records in implementer reports 3 and 7.

REPO.md Review checklist:
- Every diff: no REPO.md field or state format changed.
- Scripts: the usage header matches the parsing and exit codes, apart from finding 1. There is no destructive step and no git command. The script does not rely on PATH beyond `bash` and `python3`.
- Engine prompts: the manage.md edit is description only and adds no step.

I ran one probe, the log for finding 1, in `/tmp/claude/review-ENG-225`. I ran no acceptance tests.

## Required fixes

- [ ] scripts/drive-end.py:17 - (text) Replace header lines 17-18 with exactly:
  "  notify   yes | no: whether the owner is needed (ended with stop or cap, or with wait, drained,
             nochange, or none while `new` is not `-`; interrupted; running with class `pause`)"
- [ ] tests/acceptance/test_drive_end.py:92 - Redo the mutation record at the final tip: one row per item `mutation-items.sh origin/main` prints, in both `test_drive_end.py` and `test_drive_loop.py`. Each row gives the item's `file:line` and the exact `file:line` of the assertion that fails (for example `:137`, not `:136`). Cover every class-table, `test_no_new_items`, usage, and key-order row, and add one claim row per claim in each test name (the list is in Blocking finding 2). Delete any assertion that no break can fail.

## Verdict

verdict: REQUEST_CHANGES
tip: c026c262bb6592292e7712742c9b17c581b79e27
text-only: no
