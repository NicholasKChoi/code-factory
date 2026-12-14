# ENG-225 acceptance-test report 11

Branch eng-225-drive-end-classify, tip 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c. I committed nothing.

## Tests written

None. The spec files the diff already adds or edits cover every criterion through the real boundary:
- `tests/acceptance/test_drive_end.py` runs the CLI as a subprocess and covers the `summarize` API.
- `tests/acceptance/test_drive_loop.py` runs a real `drive-loop.sh` on the stubbed `claude` for the mark line.

A duplicate would add nothing.

## Run

I ran `python3 -m unittest discover -s tests/acceptance -p 'test_drive_*.py'` through `run.sh`. `commands.acceptanceSetup` is empty.
- 118 tests ran and all passed (OK). This is `test_drive_end.py`, `test_drive_loop.py`, and the other `test_drive_*.py` files (for example `test_drive_cost.py`).
- The harness ran.
- Lint (`commands.lint`) passed.

## Skipped tests

None.

## Mutation checks

The checks ran in the `mutate-ENG-225` scratch, created with `checkout.sh scratch` at the branch tip. No dependencies were needed (stdlib only), so no provisioning command ran. Each break was applied by `/tmp/acceptance-test-ENG-225/mutate.py`, run against its test, then reset with `git checkout -- <file>`. The scratch was removed afterwards and its status was clean.

`tree-record.sh` on the task checkout before and after: the status listing was empty both times and the hash was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so the two match.

All 49 breaks failed the named test on its own assertion. Line numbers are in `tests/acceptance/test_drive_end.py` unless noted.

| Break (in `scripts/drive-end.py` unless noted) | Test | Assertion that failed |
|---|---|---|
| `pause` checked after `nochange` (`classify`) | `test_a_limited_pass_that_changed_nothing_is_a_pause_while_running`, and the pause rows of `test_class_and_reason_come_from_the_matching_line` | :162, :137 |
| `cap` checked before `yield` | `test_class_and_reason_come_from_the_matching_line`, row `yield beats cap` | :137 |
| `stop` checked before `cap` and `yield` | same test, rows `cap is not stop` and `yield is not stop` | :137 |
| `wait`/`drained` reason dropped | same test, rows `wait` and `drained` | :137 |
| `last_match` returns the first match (the rejected alternative to "the last one decides") | `test_the_last_line_of_a_kind_decides` | :142 |
| `nochange` taken from any pass line rather than the last | `test_the_last_line_of_a_kind_decides` | :144 |
| `pause` allowed when `end` is not `running` | `test_pause_needs_a_running_log_whose_last_non_pass_line_is_a_pause` | :157 |
| `pause` taken from any non-pass line rather than the last | same test | :155 |
| old log ignores the lock | `test_a_live_drive_lock_keeps_an_old_log_running` | :190 |
| any lock owner counts, not only `drive-` owners | `test_an_interactive_lock_does_not_keep_an_old_log_running` | :194 |
| lock failure guessed as no lock | `test_lock_failure_is_an_error_never_interrupted` | :199 |
| lock called for a fresh log | `test_lock_is_not_called_for_an_ended_or_fresh_log` | :206 |
| `ended` line never matched | `test_end_states` | :184 |
| log age ignored | `test_end_states` | :186 |
| `>=` mark becomes `>` | `test_lists_open_and_answered_items_at_or_above_the_mark_ascending` | :212 |
| open items dropped | same test | :212 |
| answered items dropped | same test | :212 |
| queued unanswered counted | same test | :212 |
| sort by text rather than number (the rejected alternative) | `test_ids_sort_by_number_not_by_text` | :219 |
| board argument ignored | `test_board_argument_replaces_the_marks_path` | :242 |
| board argument never raises | `test_unreadable_board_argument_exits_1` | :248 |
| board argument read only when the mark is usable | `test_unreadable_board_argument_exits_1_without_a_usable_mark` (both subTests) | :262 |
| unusable mark lists items anyway | `test_readable_board_argument_gives_no_new_items_without_a_usable_mark` | :254 |
| unreadable mark path raises | `test_no_new_items`, rows `board file gone` and `mark path is a directory` | :232 (via :92 `fields`) |
| board written to | `test_the_board_is_never_written` | :269 |
| `yield` notifies when `new` is not `-` | `test_notify_table` | :291 |
| a silent drain with new items does not notify | `test_notify_table` | :291 |
| `stop` or `cap` notifies only with new items | `test_notify_table` | :291 |
| `cap` does not notify | `test_notify_table` | :291 |
| `interrupted` notifies only with new items | `test_interrupted_notifies_whatever_the_log_holds` | :299 |
| `running` always notifies | `test_running_notifies_only_for_a_pause` | :307 |
| `running` + `pause` silent | `test_running_notifies_only_for_a_pause` | :303 |
| `passes` also counts `not run` and `paused until` lines | `test_counts_and_cost` | :174 |
| `pauses` capped at 1 | `test_counts_and_cost` | :174 |
| `cost` taken from the first `total cost:` line | `test_counts_and_cost` | :174 |
| `cost` is `0` rather than `-` when absent | `test_counts_and_cost` | :175 |
| key order changed | `test_prints_the_eight_keys_in_order_one_line_each` | :116 |
| `footer` and unknown subcommands accepted | `test_usage_errors_exit_2` | :317 |
| extra argument accepted | `test_usage_errors_exit_2` | :317 |
| unreadable log exits 3 | `test_unreadable_log_exits_1` | :322 |
| `End.new` as a string | `test_summarize_equals_what_classify_prints` | :338 |
| `summarize` does not raise | `test_summarize_raises_for_an_unreadable_log_and_board` | :347 |
| mark step removed (`scripts/drive-loop.sh`) | `test_log_opens_with_the_boards_next_id_and_path` in `tests/acceptance/test_drive_loop.py` | :307 |
| mark id replaced with a constant (`scripts/drive-loop.sh`) | same test | :307 |
| `board: none` branch removed (`scripts/drive-loop.sh`) | `test_unusable_board_marks_none_and_the_loop_still_ends` | :330 |
| failing mark read ends the loop: the `|| board_next=""` guard removed (`scripts/drive-loop.sh`) | same test | :327 |

I did not run these:
- A `ClassifyTest` break was matched by test class only, so rows `empty log body`, `none` and `nochange` of `test_class_and_reason_come_from_the_matching_line` have no break of their own. The other rows of that test were each killed.
- `test_status_and_cost_ignore_the_mark_line` has no break.
- The `test_notify_table` rows were killed only by the breaks above, not one break per row.

These add-nothing checks do not block the verdict. I added no tests, so there is no unmatched item of mine.

## Failures

None.

## Criteria not expressible

None. The doc-wording criterion (the `docs/guide.md` and `commands/manage.md` paragraphs list the mark line) is a review read, and the project rules forbid wording tests.

## Verdict
verdict: PASS
tip: 5fb56d9b50b562d5c1cac93724787bd26c7c9c8c
