# ENG-227 implementer 9 (Rework 1)

- Ticket ENG-227, branch `eng-227-footer-waiting`, tip `3a6a0654b72e4e2b3cab8a22392fb5f576ad6930`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-227-footer-waiting`.
- The checkout existed and had no `origin/eng-227-footer-waiting` ref, so the own-commit check was skipped per common.md. Pre-call tip `0a73fe1d...` is unchanged beneath the two new commits.

## Files touched (on top of 0a73fe1)

- `scripts/drive-end.py`: `open_count` now ends `return boardlib.open_count(boardlib.parse(text))` (Required fix 3).
- `tests/acceptance/test_drive_end.py`: the three same-shape tests became one `test_label_for_one_project` subTest table (Required fix 2). Each row clears and rebuilds `projects/a` at the row's start, so a failing row cannot make the next row fail for another reason.

## Rework checklist

- [x] mutation table re-recorded below at the new tip, with the 509 break and claim rows.
- [x] three tests folded into `test_label_for_one_project` (rows: `stopped, no open items`, `open items alone`, `no log`; expected lines unchanged).
- [x] `drive-end.py` `open_count` reuses `bot/board.py` `open_count`.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_drive_end.py`: 41 pass, 0 fail.
- `commands.unit` (`bot/tests`): 158 ran, OK (61 skipped, no discord.py locally).
- Invariants encoded: the label text and order, lock precedence, per-project failure isolation, only open items counted, the footer writes no board, and the usage and exit codes.
- No acceptance spec file was added by this pass beyond the existing `test_drive_end.py` (ran as above). No pre-existing test was edited in this pass. Pinned outputs: none new.
- Lint (`commands.lint`, shellcheck absent locally so it was skipped): `bash -n`, `py_compile`, `test_allow_coverage`, `test_load_budget`, `migration-check` pass. codegen and build: not set.

## Doc claims

None added or changed in this pass.

## Mutation checks

`mutation-items.sh` line at the final tip: `at 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930 b37facb56e5fcdce`. The breaks ran in scratch `mutate-ENG-227` (made with `checkout.sh scratch`, then the new test file copied in and committed there with an explicit path). No dependency install is needed (Python stdlib). Each break was reset with `git checkout -- .` and `git diff --exit-code`, and the scratch was removed. `tree-record.sh` on the task checkout before the scratch and after removal gave the same output: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. Breaks edit `scripts/drive-end.py` unless noted. "Fails at" is a line of `tests/acceptance/test_drive_end.py`, read from the traceback of the run, with the failing subTest named where there is one.

| Item (file:line) | Break | Fails at |
|---|---|---|
| 390 assertion (`line` helper) | `footer_main` ends `return 0 if parts else 1` | 390 |
| 400 assertion (lock helper) | `scripts/lock.sh:240` prints `NOPE` | 400 |
| 403 assertion | `if parts:` becomes `if True:` | 403 |
| 403, no `0 open` | parts always gets `f"{total} open"` | 403 |
| 407 row / 408 assertion (`--disconnected`) | `if parts or flags:` | 408 `[('--disconnected',)]` |
| 414 row / 417 assertion, stop | stop condition `("cap",)` | 417 `[stop]` |
| 414 / 417, cap | stop condition `("stop",)` | 417 `[cap]` |
| 414 / 417, interrupted | the `interrupted` clause dropped | 417 `[interrupted]` |
| 426 assertion, yield | add `yield` to the stopped classes | 426 |
| 426, wait | add `wait` | 426 |
| 426, drained | add `drained` | 426 |
| 426, nochange | add `nochange` | 426 |
| 426, none | add `none` | 426 |
| 426, pause | stopped when `found.cls == 'pause'` | 426 |
| 426, running (fresh log) | stopped when `end == 'running'` and `cls == 'none'` | 426 |
| 426, running stop | stopped when `end == 'running'` and `cls == 'stop'` | 426 |
| 433 assertion | `summarize(logs[0])` (oldest log) | 433 |
| 433, rejected alternative: any log | stopped if any log's class is stop or cap (`max(... key=...)`) | 433 |
| 442 assertion | `drive_stopped` returns `True` (lock ignored) | 442 |
| 442, rejected alternative: drive owner only | `not live_drive_lock(project)` | 442 |
| 442, interactive owner only | lock counts only non-`drive-` owners | 442 |
| 450 assertion | a failed `lock.sh status` returns `[]` | 450 |
| 450, others still count | `continue` becomes `break` | 450 |
| 450, skipped project's items left out | `total += count` moved before `drive_stopped` | 450 |
| 451 assertion | stderr skipped for `bad` | 451 |
| 452 assertion | stderr skipped for `hung` | 452 |
| 458 assertion, queued | counts `not i.answer` | 458 |
| 458, answered | counts `not queued` | 458 |
| 458, one project only | `total = total or count` | 458 |
| 463 assertion, order | `stopped.insert(0, name)` | 463 |
| 463, rejected alternative: reverse name order | `sorted(..., reverse=True)` | 463 |
| 463, open last | open part first | 463 |
| 463, joiner | `", "` | 463 |
| 463, joiner alt | `" \| "` | 463 |
| 463, prefix only with the flag | prefix always `disconnected` | 463 |
| 464 assertion | prefix never `disconnected` | 464 |
| 464, prefix not repeated | `" · disconnected"` appended after the join | 464 |
| 474 row / 477 assertion, `stopped, no open items` | `0 open` always printed | 477 `[stopped, no open items]` |
| 474 / 477, `open items alone` | `disconnected` prefix only when stopped parts exist | 477 `[open items alone]` |
| 474 / 477, `open items alone`, open part kept | open part only when stopped parts exist | 477 `[open items alone]`, `[no log]` |
| 474 / 477, `no log` | no log counts as stopped | 477 `[no log]` |
| 487 assertion | board read error becomes `return 0` | 487 |
| 487, log side | log read error swallowed, `return False` | 487 |
| 487, exits 0 | `return 1 if FAILED else 0`, FAILED set on a skip | 487 |
| 488 assertion | message `cannot open board` | 488 |
| 489 assertion | `read_text` message `cannot open` | 489 |
| 490 assertion | `open_count` appends a byte to `QUESTIONS.md` | 490 |
| 495 assertion | a missing board raises | 495 |
| 495, no error | missing board prints to stderr | 495 |
| 495, no items | missing board counts 1 | 495 |
| 499 assertion | the list error returns `[], 0` | 499 |
| 499, exit code | `return 3` after the list error | 499 |
| 500 assertion | message `cannot scan` | 500 |
| 505 row / 508 assertion, bogus flag | `--bogus` allowed | 508 `[footer, <dir>, --bogus]` |
| 505 / 508, two positionals | `len(rest) < 1` | 508 `[footer, <dir>, extra]` |
| 505 / 508, bare `footer` | `len(rest) > 1` | 508 `[footer]` |
| 505 / 508, flag without dir | `len(rest) != 1 and not flags` | 508 `[footer, --disconnected]` |
| 505 / 508, duplicate flag | flags compared as a set | 508 `[footer, <dir>, --disconnected, --disconnected]` |
| 508, exit code | `return 1` for usage | 508 |
| 508, stdout empty | usage printed to stdout | 508 |
| 509 assertion | `print(USAGE, file=sys.stderr)` deleted at `scripts/drive-end.py:238` | 509 (508 still passes) |

Claim rows, one per claim in each test name (item `file:line`: claim, break, failing assertion):

- 402 `test_prints_nothing_when_nothing_waits`: "prints nothing" with no projects is 403 (`if True`); "nothing waits" for non-stopped projects is 408 (`if parts or flags`) and 403 `0 open` break; with `--disconnected` is 408.
- 410 `test_a_stop_cap_or_interrupted_newest_log_is_a_stopped_drive`: stop, cap, and interrupted are the three 417 rows above; "is a stopped drive" is the label-text break (`drive halted`), 417 on all three rows.
- 420 `test_other_classes_and_a_running_log_are_not_stopped`: "other classes" (yield, wait, drained, nochange, none, pause) and "a running log" (fresh running, running stop) are the 426 rows above.
- 428 `test_only_the_newest_log_decides`: "newest" (oldest-log break) and "only" (any-log break), both 433.
- 435 `test_a_live_lock_of_any_owner_hides_the_stopped_part`: "live lock" (ignore-lock) 442; "any owner" (drive-only and interactive-only breaks) 442; "hides the stopped part" is the same assertion, and `free` still prints.
- 444 `test_a_failing_lock_call_leaves_that_project_out_only`: "leaves that project out" (`return []`) 450; "only" (`break`) 450; project items left out 450; stderr names `bad` 451 and `hung` 452.
- 454 `test_open_counts_are_summed_across_projects_without_queued_or_answered_items`: "summed across projects" (one project only) 458; "without queued" 458; "without answered" 458.
- 460 `test_parts_are_in_project_name_order_then_open_joined_by_middle_dots`: "name order" (insert, reverse sort) 463; "then open" (open first) 463; "joined by middle dots" (comma, pipe) 463; prefix claims 463 and 464.
- 467 `test_label_for_one_project`: "label" and the three rows above, 477.
- 479 `test_unreadable_board_or_log_leaves_that_project_out_and_exits_0`: "unreadable board" 487 (board `return 0`); "unreadable log" 487 (log swallowed); "leaves that project out" 487; "exits 0" 487 (FAILED break); reason on stderr 488 and 489; boards unchanged 490.
- 492 `test_a_project_without_a_board_has_no_items_and_no_error`: "no items" (counts 1) 495; "no error" (stderr print) 495; board missing handled (raises) 495.
- 497 `test_missing_projects_dir_exits_1`: "missing projects dir" (swallowed) 499; "exits 1" (`return 3`) 499; message 500.
- 502 `test_usage_errors_exit_2_with_a_usage_message`: "usage errors" per row 508; "exit 2" (`return 1`) 508; "usage message" (print deleted) 509.

## Invariant check

- Merging stays gated: `footer` still calls no `gh`.
- No owner answer is lost: `footer` still only reads boards, through `board.py` `parse` and `open_count`; test 490 checks the bytes.
- Rules agree across agents and Plugin paths stay portable: no prose or path changed.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

- The table test's rows could each break the next row (a failed row skipped its `rmtree`, so the next `makedirs` raised). The row now clears its own project first. The 410 test keeps the old trailing `rmtree`; a failing row there only breaks later rows of the same test.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930
