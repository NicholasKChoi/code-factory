# ENG-225 review (10)

Branch `eng-225-drive-end-classify`, tip `5fb56d9b50b562d5c1cac93724787bd26c7c9c8c`, base `origin/main`, scratch `review-eng-225-drive-end-classify`. Review 8 bounced tip `c026c26`. This run was a full review of the branch. It also checked both Rework 1 Required fixes. The delta from `c026c26` is commits `0e7596e` (the header text) and `5fb56d9` (two test edits that make assertions fail on their own line).

## Blocking findings

None.

## Rework 1 Required fixes

1. `scripts/drive-end.py:17` (text): **landed verbatim.** Lines 17-18 now read "notify   yes | no: whether the owner is needed (ended with stop or cap, or with wait, drained, nochange, or none while `new` is not `-`; interrupted; running with class `pause`)", with the original indentation. Every fact the fix listed survived: ended with stop or cap is yes; ended with wait, drained, nochange, or none is yes while `new` is not `-`; interrupted is yes; the values are yes and no. The sentence is true at `owner_needed` (`:144-151`): running returns `cls == "pause"`. The commit touches nothing else in the file.
2. `tests/acceptance/test_drive_end.py:92` (mutation record): **landed.**
   - `mutation-items.sh <task checkout> origin/main` prints `at 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c a23ce427febea9e5`. `ENG-225-implementer-9.md` Mutation checks quotes the same hash.
   - No acceptance-test report of this ticket exists, so the comparison applied. The hashes match, so I checked the rows one by one.
   - Every item the script prints has a row in report 9: 92 items in `test_drive_end.py` and 12 in `test_drive_loop.py`, including `E:92`, `E:102`, every class-table row at `:135`, the three `test_no_new_items` rows at `:229`, the five usage rows at `:314`, the four key-order rows at `:113`, and `L:306`-`L:360`.
   - Each row's failing `file:line` is the item's own assertion, not a helper or a setup line.
   - I read each break against the code and the fixture, and each one fails the cited line. Examples: `not_sorted` fails `:212` because `BOARD` lists Q12 before Q11. `nochange_first` fails `:137` and `:162` on the `[PASS_NO, PAUSE]` shape. `loop_no_fallback` fails `L:327` only on the rows where `sed` fails (no board, and a directory), as the row says.
   - Review 8 named seven tests whose name claims had no claim row. All seven now have one claim row per claim: eight keys, in order, and one line each. Open, answered, queued excluded, at or above, and ascending. By number. Error and never interrupted. Log and board. Status and cost. Marks none and still ends.
   - No assertion was left without a failing break.
   - The two test edits in `5fb56d9` are to tests this branch added, so no rule for existing tests applies. Both can still fail:
     - `:205` and `:206` get `[]` from the empty stdout when a break calls `lock.sh` first under the broken `flock`.
     - `L:327` asserts the loop's exit code on its own line, before the log is read.

## Acceptance criteria

1. Mark line first, before the header - **pass**. `test_drive_loop.py:299-308`. A base loop writes no mark, so `:307` fails there.
2. `board: none` for no board, no `next:` line, or a directory, and the loop still ends with exit 0 - **pass**. `test_drive_loop.py:310-331`. The fallback `|| board_next=""` is at `drive-loop.sh:216`. Under `set -euo pipefail`, a failing `sed` would otherwise exit the script, and `loop_no_fallback` fails `L:327`.
3. Eight keys in order - **pass**. `test_drive_end.py:111-116`; `render` is at `drive-end.py:166-169`.
4. (respec 1) One fixture per class, reason from the right line, and a pause fixture in the loop's real shape - **pass**. `:118-137`; the row at `:130` is `[PASS_NO, PAUSE]`.
5. (respec 1) A running pause in the real shape gives `pause` with notify yes; the same lines with an `ended` line give nochange - **pass**. `:159-167`.
6. (respec 1) The last `stopped` line decides; `changed=yes` is not nochange; a pause followed by pass lines; an ended log is not pause - **pass**. `:139-157`.
7. `end` states, the `drive-` lock, and an interactive lock - **pass**. `:182-206`.
8. Notify table - **pass**. `:274-307`.
9. (respec 1) `new`: the filtering, no mark, a mark path that is missing or a directory, the board argument, and an unreadable board argument exiting 1 without a usable mark - **pass**. `:210-263`. `new_items` (`drive-end.py:123-141`) reads `board_arg` before the mark check.
10. passes, pauses, and cost counts - **pass**. `:169-175`.
11. Exit codes 2 and 1, and a lock failure exits 1 without printing `interrupted` - **pass**. `:196-201` and `:311-324`.
12. `summarize` equals `classify`, and `DriveEndError` is raised - **pass**. `:326-349`. The module is loaded by path with `spec_from_file_location`.
13. Pre-existing tests keep their assertions except the first-line one - **pass**. Only `test_drive_loop.py:359-360` changes a pre-existing assertion, and Scope allows that edit. `test_drive_end.py:353-367` shows status and cost give the same output with and without a mark.
14. Guide and manage.md name the `board:` line - **pass**. `docs/guide.md:509` and `commands/manage.md:1508`. Both say the log "opens with a `board:` line (the board's next question id and path when the loop started, or `none`)", which the code at `drive-loop.sh:214-221` makes true.
15. No INVARIANTS.md regressions - **pass**; see below.

## Invariants touched

- **Merging stays gated** (`scripts/**`, `commands/manage.md`): holds. The diff adds no `gh` call; `drive-end.py` runs only `lock.sh status`.
- **Rules agree across agents** (`commands/**`): holds. The manage.md sentence agrees with `docs/guide.md` and `drive-loop.sh`.
- **Plugin paths stay portable**: holds. The prose adds no path.
- **No owner answer is lost**: holds. The board is only opened for reading (`drive-end.py:130`), and `test_drive_end.py:265-270` checks its digest and mtime.
- **State upgrades are never skipped**: not touched. No REPO.md field, state format, or layout changes.

## spec-checklist

- **Contracts:** the CLI keys, the `End` fields, `summarize`, and `DriveEndError` match the ticket and `design/M5.md` Contracts.
- **Scope:** there is no `footer` subcommand and no bot or `control.py` change. The 120 s threshold comes from the design. PROJECT.md has no open questions.
- **Naming:** fine.
- **Engine invariants:** there is no new `gh` call, and commands contain no plugin path.

## Lint

`commands.lint` exits 0 in the scratch. It ran `bash -n`, `py_compile`, `shellcheck -S warning` (`/usr/bin/shellcheck` present), `test_allow_coverage` (19 OK), and `migration-check`. `scripts/drive-end.py` is executable.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Conventions

- `live_drive_lock` (`drive-end.py:81-90`) matches its sibling `control.py:72-82` `lock_holder`: the same subprocess call, the same return-code check, and the same JSON-lines parse.
- The header follows the `drive-cost.py` contract style.
- The test layout follows `test_lock.py` (`ScratchCase` with subTest tables).
- The diff carries no ticket ids, factory pointers, or process history, in the code or the commit messages.

## Non-blocking notes

- `drive-end.py:82` has no timeout on the `lock.sh status` call, and `lock.sh:164` waits on `flock 8` with no bound. `control.py:73` does the same. `bot/run.py:49` bounds the same call with `LOCK_READ_TIMEOUT`, so ENG-226 should bound it when it calls `summarize` from the bot.
- `drive-end.py:90`: a JSON line that is not an object would raise `AttributeError`. `bot/run.py:191` guards against this. `lock.sh` only prints `json.dumps` of a loaded lock dict, so production cannot produce such a line.
- Report 9 records no break for the `>=` boundary of "at or above the mark" (`>` instead of `>=`). The assertion at `:212` expects Q11, which sits exactly at the mark, so that inversion would fail it. The claim row with `no_mark_filter` already satisfies the rule.
- The five notes from review 8 still stand, and the ticket did not ask for them:
  - the dead third field in the `test_notify_table` rows;
  - when both a `wait` and a `drained` not-run line are present, the last one wins;
  - the race between the read and `os.stat` at `:96`;
  - the `drive-loop.sh:22-23` header wording is narrower than the code;
  - an empty-string board argument is treated as absent.

## Coverage

Reviewed:
- `scripts/drive-end.py` in full.
- The `scripts/drive-loop.sh` mark block and header.
- The `commands/manage.md` and `docs/guide.md` sentences.
- `tests/acceptance/test_drive_end.py` in full, and the `test_drive_loop.py` diff, including the `start` and `drive` helpers.
- `lock.sh status` (`:164`, `:273-276`), `bot/board.py` `NEXT`, and the `lock.sh` callers in `control.py` and `bot/run.py`, for comparison.
- `mutation-items.sh` over the full range, checked against the table in report 9.

REPO.md Review checklist:
- **Every diff:** no REPO.md field or state format changed.
- **Scripts:** the usage header matches the argument parsing and the exit codes. The diff has no destructive step and no git command, and relies on no PATH beyond `bash` and `python3`.
- **Engine prompts:** the manage.md edit is description only and adds no step.

I ran no acceptance tests and no mutations.

## Verdict

verdict: APPROVE
tip: 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c
