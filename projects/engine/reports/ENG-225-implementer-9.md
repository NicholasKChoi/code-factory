# ENG-225 implementer report 9 (Rework 1)

- Ticket ENG-225, branch eng-225-drive-end-classify, tip 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-225-drive-end-classify
- `checkout.sh task` reused the checkout at c026c26. The branch has no `origin/<branch>` ref, so no own-commit check applied.
- Commits on top of c026c26: 0e7596e (header text), 5fb56d9 (two test edits, below).

## Rework checklist
- [x] `scripts/drive-end.py:17-18`: header replaced with the review's exact text ("... running with class `pause`)").
- [x] Mutation record redone at the final tip, below. Two assertions could fail only inside a helper, so I changed them to fail on their own line (below). I deleted no assertion: every one failed under a break.

## Files touched
- `scripts/drive-end.py`: header line 18 now says `running with class \`pause\``.
- `tests/acceptance/test_drive_end.py:205,206` (`test_lock_is_not_called_for_an_ended_or_fresh_log`): assert `self.classify(log).stdout.splitlines()[:1]` equals `["end: ended"]` / `["end: running"]`. Before, a lock call on those logs failed inside `fields` at `:92`, not on the test's own line.
- `tests/acceptance/test_drive_loop.py:324-329` (`test_unusable_board_marks_none_and_the_loop_still_ends`): runs `self.start`, asserts `returncode == 0` on its own line, then reads the log the loop printed. Before, a loop that died in the mark step printed no log path and failed in the `drive` helper (`:224`), not on the test's own line.

## Tests
- `test_drive_*.py`: 118 passed. `commands.unit` (bot/tests): 155 ok, 61 skipped (no discord.py locally).
- Lint command (bash -n, py_compile, shellcheck, allow coverage, migration-check): clean. Codegen and build: not set. I ran no whole acceptance suite.
- No acceptance spec file added; the ones edited are `test_drive_end.py` and `test_drive_loop.py`, both run as above (single module each, inside the `test_drive_*.py` glob) and mutation-checked below.
- No pre-existing test edited this pass beyond the `test_unusable_board...` and `test_lock_is_not_called...` tests this branch added. The ticket-allowed `test_drive_loop.py` first-line edit is unchanged (now lines 359-360).

## Doc claims
- `scripts/drive-end.py` header: "notify   yes | no: whether the owner is needed (ended with stop or cap, or with wait, drained, nochange, or none while `new` is not `-`; interrupted; running with class `pause`)". True at `owner_needed` (`:144-151`): interrupted is yes; running is `cls == "pause"`; stop and cap yes; the rest yes only with `new`; yield no.

## Mutation checks

`mutation-items.sh origin/main` at the final tip: `at 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c a23ce427febea9e5`. No test file changed after it.

Ran in scratch `mutate-225`, with the test files copied in and committed there. The scratch holds only stdlib Python and needs no install. A runner applied one break, ran `python3 -m unittest test_drive_end` (or `test_drive_loop -k <the three loop tests>` for loop breaks) from `tests/acceptance`, recorded the last `test_drive_*.py` frame of every failure, and restored the file. All 124 runs failed at least one test; none passed. `tree-record.sh` of the task checkout before and after: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). The scratch is removed.

Breaks. `E` = `scripts/drive-end.py`, `L` = `scripts/drive-loop.sh`. Failing lines are the assertions listed in the item table.

| Break | Where | Change |
|---|---|---|
| exit3 | E main | success returns 3 |
| lockfail | lock.sh | `acquire` prints `HELD x` |
| swap_passes_cost | E render | `passes` and `cost` swapped |
| drop_pauses_key | E render | `pauses` entry removed |
| blank_lines | E render | each line followed by an empty line |
| no_stop | E classify | `STOP` removed from the pattern tuple |
| stop_first | E classify | order `(STOP, YIELD, CAP)` |
| yield_after_stop | E classify | order `(CAP, STOP, YIELD)` |
| cap_before_yield | E classify | order `(CAP, YIELD, STOP)` |
| wait_always_drained / drained_always_wait | E classify | not-run class forced to `drained` / `wait` |
| wait_reason_dropped | E classify | not-run reason returned empty |
| reason_dash_removed | E summarize | `reason.strip() or "-"` becomes `reason.strip()` |
| nochange_never | E classify | nochange rule disabled |
| changed_yes_nochange | E classify | any `changed=` pass line counts as nochange |
| none_is_nochange | E classify | final fallback is `nochange` |
| empty_body_is_stop | E classify | final fallback is `stop` when there are no pass lines |
| nochange_first | E classify | nochange rule checked before pause (the base order, rejected alternative) |
| others_all_lines | E classify | `others` keeps pass lines |
| last_becomes_first | E last_match | `found[0]` |
| nochange_first_pass / nochange_any / nochange_all | E classify | nochange reads the first pass line / any pass line / all pass lines |
| pause_off | E classify | pause rule disabled |
| pause_any_end | E classify | `end == "running"` dropped |
| pause_any_line | E classify | any non-pass line may be the pause line |
| pause_ignores_ended | E classify | `ended` and `total cost` lines skipped, and no `running` requirement |
| pause_stale_ok | E classify | `end != "ended"` instead of `running` |
| running_off | E end_of | fresh threshold `<= -1` |
| notify_pause_off | E owner_needed | running returns False |
| pause_reason_empty | E classify | pause reason empty |
| nochange_not_ended | E classify | nochange only when `end != "ended"` |
| pauses_capped / passes_len / passes_loose / cost_first | E summarize, PASS, last_match | pauses `min(1, n)` / passes `len(lines)` / PASS also matches `not run` and `hit the usage limit` lines / first `total cost:` line |
| cost_dash_empty | E summarize | no cost gives `""` |
| ended_never | E ENDED | regex never matches |
| interrupted_never | E end_of | stale unlocked log returns `running` |
| lock_ignored / any_owner | E live_drive_lock | always False / any owner counts |
| lockfail_ignored / lockfail_prints_interrupted / lockfail_msg | E live_drive_lock, main | failed `lock.sh` ignored / `end: interrupted` printed on error / message prefix `lock ... failed` |
| lock_before_ended / lock_before_fresh | E end_of | `lock.sh` called before the `ended` check / before the freshness check |
| no_mark_filter / no_open / no_answered / queued_counted / not_sorted | E new_items | mark filter dropped / open items dropped / answered dropped / every item counted / no sort |
| sort_text / filter_text | E new_items | sort by id text / compare id text to `Q<mark>` (rejected alternatives: by name, not number) |
| missing_board_item / dir_board_item | E new_items | an unreadable mark path returns `Q1` when it is not / is a directory |
| nomark_fallback / nonemark_fallback | E new_items | a log with no mark / with `board: none` falls back to the project's `QUESTIONS.md` from 0 |
| ignore_board_arg / board_arg_hidden | E new_items | board argument ignored / read but returns nothing |
| board_error_swallowed / board_arg_needs_mark | E new_items | unreadable board argument returns `-` / raises only when the mark is usable (the old behavior) |
| board_msg_prefix / board_msg_nopath | E new_items | message `cannot open board` / path dropped from the message |
| arg_none_mark_only / arg_nomark_only | E new_items | a readable board argument with `board: none` / with no mark uses mark 0 |
| board_appended / board_touched | E new_items | board gets an appended byte / its mtime touched |
| new_always_empty | E new_items | returns `[]` |
| no_stop_class_notify | E classify | same as no_stop |
| yield_notifies_new / yield_notifies_always | E owner_needed | yield notifies when new / always |
| `<c>`_silent_with_new / `<c>`_notifies_without_new (c = wait, drained, nochange, none) | E owner_needed | that class never / always notifies |
| stop_not_notified / cap_not_notified / stop_needs_new / cap_needs_new | E owner_needed | that class never notifies / needs new |
| interrupted_needs_new / interrupted_silent_`<c>` (c = none, nochange, yield) | E owner_needed | interrupted needs new / is silent for that class |
| running_notifies_`<c>` (c = none, nochange, stop, wait) / running_always | E owner_needed | running notifies for that class / always |
| usage_empty / usage_bogus / usage_footer / usage_one / usage_four | E main | no args exits 0 / `bogus` accepted / `footer` accepted / one arg accepted / four args accepted |
| usage_stdout | E main | usage printed to stdout |
| err_exit_2 | E main | read errors exit 2 |
| log_msg_prefix / log_msg_nopath | E read_text | `cannot open log` / path dropped |
| summarize_not_end | E summarize | returns a `SimpleNamespace` |
| passes_str / pauses_str / notify_str / new_str | E summarize | field returned as a string |
| print_differs | E render | cost printed with an added `x` |
| log_error_not_raised | E read_text, end_of | unreadable log returns `""`, no raise |
| ctl_status_counts_mark / ctl_rc | control.py | status counts the mark as a pass / exits 1 |
| cost_counts_mark / cost_rc1 / cost_silent | drive-cost.py | cost counts the mark as a pass / exits 1 / prints nothing |
| loop_exit_nonzero | L | final `exit $((status + 3))` |
| loop_mark_renamed / loop_mark_id_off / loop_mark_relative | L mark | `brd:` / id plus 1 / relative path |
| loop_line_before_mark / loop_line_after_mark | L | a line written before the mark / between the mark and the header |
| loop_no_fallback | L | `\|\| board_next=""` removed |
| loop_none_renamed | L | `board: n/a` |
| loop_nomark_when_missing | L | no mark when the board file is missing |
| loop_nonext_fallback / loop_dir_fallback | L | a board with no `next:` / a directory writes a `Q` mark |
| loop_none_skips_ended | L | `ended` line not written after a `none` mark |

Items. A test-level item is covered by the claim, line, and row entries under it (its own name claims are listed as claim rows). Each row: item, then the break and the assertion that failed (`file:line`). Claim rows are marked `claim`. `E:` = `tests/acceptance/test_drive_end.py`, `L:` = `tests/acceptance/test_drive_loop.py`.

| Item | Break | Failing line |
|---|---|---|
| E:92 `fields` returncode | exit3 | E:92 |
| E:102 `hold_lock` ACQUIRED | lockfail | E:102 |
| E:111 claim "eight keys" | drop_pauses_key | E:116 |
| E:111 claim "in order" | swap_passes_cost | E:116 |
| E:111 claim "one line each" | blank_lines | E:116 |
| E:113 row `[PASS_YES, STOPPED, ended]`, `[PAUSE]`, `[]`, `[PASS_NO, pass 2 changed=no]` (four rows) | swap_passes_cost (each of the four subtests failed) | E:116 each |
| E:115 returncode | exit3 | E:115 |
| E:116 key list | swap_passes_cost | E:116 |
| E:135 row stop | no_stop | E:137 |
| E:135 row cap is not stop | stop_first | E:137 |
| E:135 row yield is not stop | yield_after_stop | E:137 |
| E:135 row yield beats cap | cap_before_yield | E:137 |
| E:135 row wait | wait_always_drained | E:137 |
| E:135 row drained | drained_always_wait | E:137 |
| E:135 row nochange | nochange_never | E:137 |
| E:135 row none | none_is_nochange | E:137 |
| E:135 row empty log body | empty_body_is_stop | E:137 |
| E:135 row wait with no reason | reason_dash_removed | E:137 |
| E:135 row pause in the loop's own shape (rejected alternative: nochange first) | nochange_first | E:137 |
| E:135 row pause then passes | others_all_lines | E:137 |
| E:137 class and reason | wait_reason_dropped (reason), no_stop (class) | E:137 |
| E:142 claim "last stop line decides" | last_becomes_first | E:142 |
| E:144 claim "changed=yes is not nochange" | nochange_any, nochange_first_pass | E:144 |
| E:146 claim "last pass line nochange" | nochange_all | E:146 |
| E:151 claim running log is pause | pause_off | E:151 |
| E:153 claim ended log is not pause | pause_ignores_ended | E:153 |
| E:155 claim a later non-pass line is not pause | pause_any_line | E:155 |
| E:157 claim stale (interrupted) log is not pause | pause_stale_ok | E:157 |
| E:162 claim class pause | nochange_first | E:162 |
| E:162 claim end running | running_off | E:162 |
| E:162 claim notify yes | notify_pause_off | E:162 |
| E:163 reason is the pause line | pause_reason_empty | E:163 |
| E:165 pause stays when a pass follows | others_all_lines | E:165 |
| E:167 ended log is nochange | nochange_not_ended | E:167 |
| E:174 claim pauses | pauses_capped | E:174 |
| E:174 claim passes | passes_len, passes_loose | E:174 |
| E:174 claim cost is the last line | cost_first | E:174 |
| E:175 no cost gives `-` | cost_dash_empty | E:175 |
| E:184 ended | ended_never | E:184 |
| E:185 fresh log running | running_off | E:185 |
| E:186 stale log interrupted | interrupted_never | E:186 |
| E:188 / E:190 live drive lock keeps running | lock_ignored | E:190 |
| E:192 / E:194 interactive lock does not | any_owner | E:194 |
| E:199 claim error exit | lockfail_ignored | E:199 |
| E:200 claim never interrupted | lockfail_prints_interrupted | E:200 |
| E:201 message prefix | lockfail_msg | E:201 |
| E:205 ended log skips `lock.sh` | lock_before_ended | E:205 |
| E:206 fresh log skips `lock.sh` | lock_before_fresh | E:206 |
| E:212 claim open | no_open | E:212 |
| E:212 claim answered | no_answered | E:212 |
| E:212 claim queued unanswered excluded | queued_counted | E:212 |
| E:212 claim at or above the mark | no_mark_filter | E:212 |
| E:212 claim ascending | not_sorted | E:212 |
| E:214 `test_ids_sort_by_number_not_by_text` | sort_text (rejected alternative), filter_text | E:219 |
| E:229 row mark above every item | no_mark_filter | E:232 |
| E:229 row board file gone | missing_board_item | E:232 |
| E:229 row mark path is a directory | dir_board_item | E:232 |
| E:232 new is `-` | the three above | E:232 |
| E:235 no mark line | nomark_fallback | E:235 |
| E:237 `board: none` | nonemark_fallback | E:237 |
| E:242 argument board read, not the mark's | ignore_board_arg | E:242 |
| E:244 argument board's item listed | board_arg_hidden | E:244 |
| E:248 exit 1 | board_error_swallowed | E:248 |
| E:249 message prefix | board_msg_prefix | E:249 |
| E:250 message names the file | board_msg_nopath | E:250 |
| E:254 `-` with a readable argument (no mark / `board: none`) | arg_nomark_only / arg_none_mark_only | E:254 |
| E:260 rows no mark, `board: none` | board_arg_needs_mark (old behavior); both subtests failed | E:262 |
| E:262 exit 1 | board_arg_needs_mark | E:262 |
| E:263 message | board_msg_prefix | E:263 |
| E:269 digest | board_appended | E:269 |
| E:270 mtime | board_touched | E:270 |
| E:285 rows stop/cap/yield/wait/drained/nochange/none, new or not (14 rows) | stop_not_notified (stop, both), cap_not_notified (cap, both), yield_notifies_always (yield no-new), yield_notifies_new (yield new), `<c>`_silent_with_new and `<c>`_notifies_without_new for wait, drained, nochange, none | E:291 each; every row's subtest listed as failing |
| E:289 class | no_stop | E:289 |
| E:290 new is `-` exactly when no new | new_always_empty | E:290 |
| E:291 notify value | the 14 above | E:291 |
| E:297 rows `[PASS_YES]`, `[PASS_NO]`, `[YIELD]` | interrupted_silent_none / _nochange / _yield | E:299 each row |
| E:299 | interrupted_needs_new (all three rows) | E:299 |
| E:303 pause yes | notify_pause_off | E:303 |
| E:305 rows `[PASS_YES]`, `[PASS_NO]`, `[STOPPED]`, `[WAIT]` | running_notifies_none / _nochange / _stop / _wait | E:307 each row |
| E:307 | running_always | E:307 |
| E:314 rows `[]`, `bogus`, `footer`, `classify`, `classify log board x` | usage_empty, usage_bogus, usage_footer, usage_one, usage_four | E:317 each row |
| E:317 exit 2 | the five above | E:317 |
| E:318 stdout empty | usage_stdout | E:318 |
| E:322 exit 1 and empty stdout | err_exit_2 | E:322 |
| E:323 message prefix | log_msg_prefix | E:323 |
| E:324 message names the file | log_msg_nopath | E:324 |
| E:329 rows (three logs) | summarize_not_end (each subtest failed) | E:334 each |
| E:334 `End` instance | summarize_not_end | E:334 |
| E:335 passes int | passes_str | E:335 |
| E:336 pauses int | pauses_str | E:336 |
| E:337 notify bool | notify_str | E:337 |
| E:338 new list | new_str | E:338 |
| E:339 values equal what is printed | print_differs | E:339 |
| E:346 claim log | log_error_not_raised | E:346 |
| E:348 claim board | board_error_swallowed | E:348 |
| E:365 returncode 0 | ctl_rc, cost_rc1 | E:365 |
| E:366 claim status | ctl_status_counts_mark | E:366 |
| E:366 claim cost | cost_counts_mark | E:366 |
| E:367 cost prints a report | cost_silent | E:367 |
| L:306 exit 0 | loop_exit_nonzero | L:306 |
| L:307 claim "opens with" the mark | loop_line_before_mark | L:307 |
| L:307 claim next id | loop_mark_id_off | L:307 |
| L:307 claim path | loop_mark_relative | L:307 |
| L:307 claim format (a base loop writes none) | loop_mark_renamed | L:307 |
| L:308 header follows the mark | loop_line_after_mark | L:308 |
| L:322 rows no board, no next line, a directory | loop_exit_nonzero, loop_no_fallback (no board, directory), loop_none_renamed, loop_none_skips_ended: each row's subtest failed | per assertions below |
| L:327 exit 0 | loop_exit_nonzero (all three rows); loop_no_fallback (no board, directory rows) | L:327 |
| L:330 claim marks none | loop_nomark_when_missing (no board row), loop_nonext_fallback (no next row), loop_dir_fallback (directory row), loop_none_renamed (all) | L:330 |
| L:331 claim still ends | loop_none_skips_ended (all three rows) | L:331 |
| L:359 first line is the mark | loop_none_renamed, loop_nomark_when_missing, loop_line_before_mark | L:359 |
| L:360 header second | loop_line_after_mark | L:360 |

Notes on rows: `loop_no_fallback` also fails the pre-existing `test_log_names_are_exclusive_and_sorted_under_a_frozen_clock` in the `drive` helper (`L:224`); that is not one of its cited lines. `exit3` and `lockfail` break code other tests share, so they fail other tests too; only the cited lines are claimed.

## Codegen, build, lint
- Codegen and build: not set. Lint: clean, as listed under Tests.

## Invariant check
Merging stays gated: no `gh` call. Rules agree and Plugin paths stay portable: no prose changed. No owner answer is lost: the script only reads the board; `test_the_board_is_never_written` (E:265) fails under `board_appended` and `board_touched`.

## Unverified assumptions added, defects, out-of-scope
- None added. No defect in this branch's code beyond the header text. Test edits above were to make assertions fail on their own lines.
- The five non-blocking notes in review 8 (dead field in `test_notify_table` rows, last-wins on wait/drained, `os.stat` race, `drive-loop.sh` header wording, empty board argument) are untouched; the ticket did not ask for them.

## Verdict
verdict: needs_review
tip: 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c
