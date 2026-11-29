# ENG-180 acceptance-test report

Branch eng-180-board-followup-same-thread, input tip 5ab67c096125cfa4c20f0b2ccc862d59c0d80422, new tip 36fb96603330fdc638f618384c06d181737da8ef.

## Tests written

`tests/acceptance/test_board_followup_cli.py` (drives the real `bot/board.py` CLI and a real `Sync` on `FakeTransport`):

- `test_add_and_set_place_followup_before_thread`: `add`/`set followup=Q<n>` is accepted through the CLI, sits before `thread`, and `followup=` removes it.
- `test_malformed_followup_is_rejected_and_leaves_the_board_alone`: rows `118`, `q118`, `Q1,Q2`, `Q`, each through `add` and `set`, exit 1 with a followup error and the file unchanged.
- `test_manager_order_add_then_delete_keeps_the_conversation_in_one_thread`: CLI add `followup=Qa` then delete Qa, reconcile: the question goes into thread 1001, no new thread, no close, Qb's `thread` is 1001, and deleting Qb closes once.
- `test_delete_reconciled_before_add_gives_the_followup_a_new_thread`: Qa deleted and reconciled first closes thread 1001, and Qb gets thread 1002 with nothing posted into the closed one.

Existing specs the diff adds (`test_board_followup_migration.py`, the edited `test_pass_driver_migration.py`) cover the migration criterion. I did not duplicate them. Sync ownership, restart, settled and withdrawn criteria are covered by the implementer's `bot/tests/test_sync.py`; I wrote nothing for them.

## Results

- New file: 4 pass. Migration, pass-driver migration, task-clones migration, state-version, upgrade-plan and design-questions migration specs run together with it: 71 tests OK.
- `bot/tests`: 127 tests OK (38 skipped, no discord.py locally).
- `commands.lint` ran clean (`bash -n`, `py_compile`; shellcheck was not run separately). Full `commands.acceptance` hit my 500 s timeout and was not completed. I did not see a full-suite pass.
- Commit 36fb966 (test file only).

## Mutation checks

Run in the `mutate-ENG-180` scratch (checkout.sh scratch of the branch, test file copied in and committed there). The scratch needed no provisioning because the tests use only the stdlib and the repo's bot modules. Each break was reset with `git checkout --` and `git diff --exit-code` exited 0 at the end of each run. The scratch was removed.

- `bot/board.py` FIELD_ORDER, followup moved after thread: `test_add_and_set_place_followup_before_thread` failed on `['thread','followup'] != ['followup','thread']`.
- `bot/board.py` `check_fields`, followup validation disabled: all four rows `118`, `q118`, `Q1,Q2`, `Q` failed at `(0, ...) != (1, '')`.
- Choice alternatives, each a working variant of `QID`: `match` instead of `fullmatch` failed rows `Q1,Q2` and `Q`. `re.I` failed `q118`, `Q1,Q2` and `Q`. `Q\d*` failed `Q`. `Q?\d+` failed `118`, `q118`, `Q1,Q2` and `Q`.
- `set_fields` without validation failed all four rows, on the `set` call; `add` without validation failed all four rows, on the `add` call.
- `set_fields` keeping the field on an empty value: the first test failed, `['followup','thread'] != ['thread']`.
- `add` dropping followup: the first test and the malformed-value rows failed.
- `bot/sync.py:157` `followed` returning None (no reuse): the manager-order test failed on `['1001','1002'] != ['1001']`.
- `bot/sync.py` reuse path writing `thread + "9"`: the manager-order test failed on `thread=1001` not found. This is its own assertion, which I moved ahead of the other assertions so it is reached.
- The sweep closing every thread, and the sweep never closing: both failed `closed` assertions in the manager-order test and in the delete-before-add test.
- The close message posted twice: both tests failed on the exactly-one `closed` list.
- Not needed beyond these: `post_into` skipped the thread write (first run): the manager-order test failed.
- Deleted for want of a break: `test_rewriting_an_unchanged_followup_leaves_the_file_identical`, because no break could fail it. The "no rebind" break (`bot/sync.py` dropping `self.threads[thread] = item.id`) also passed. `own()` repairs the mapping from the board, so no assertion of mine depends on the rebind, and I claimed none.

tree-record on the task checkout, before the scratch: `?? tests/acceptance/test_board_followup_cli.py`, hash 744fa959d0ed9dd977ccd2fbb48ddbe9e34f0ca7. I then edited my own test file (deleted the unchanged-rewrite test and reordered one assertion), so the after-record differs only by that: same listing, hash 97012b8105adafdaf5bbb268fa75bb23d15a9214. The task checkout was otherwise untouched; the breaks ran only in the scratch.

## Failures

None.

## Criteria not expressible in this harness

Sync criteria (restart, `missed`, settled, withdrawn, two follow-ups of one item) need the in-process async fakes and are pinned by `bot/tests/test_sync.py`, which the implementer owns. Prose criteria are review-checked.

## Verdict
verdict: PASS
tip: 36fb96603330fdc638f618384c06d181737da8ef
