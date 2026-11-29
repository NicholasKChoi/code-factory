# ENG-180 acceptance-test report (rework pass)

Branch eng-180-board-followup-same-thread, input tip 65c4994ee3f83ddebd309f9b2aedc85e7a6f6427, new tip 2d5781f185c7b13c24779a302a592b7adafd5ba4.

## Tests written

Added to `tests/acceptance/test_board_followup_cli.py` (rework 2 behavior, changed since my last pass):

- `test_reply_and_stale_button_in_the_handed_over_thread_reach_only_the_followup`: manager order (CLI add `followup=Qa`, delete Qa, reconcile), then a press carrying Qa's id in the handed-over thread is refused with "Qa is closed; tap an option on Qb instead.", Qb's answer stays empty, and a press carrying Qb's id records "B) fees" for Qb.

The four earlier tests in that file were rerun unchanged against the new tip.

## Results

- `test_board_followup_cli.py`: 5 pass. All `test_*migration*.py` acceptance specs: 60 OK. `bot/tests`: 131 OK (40 skipped, no discord.py locally).
- The full `commands.acceptance` suite was not run; I did not see a full-suite pass.
- Lint: `py_compile` of the test file passed; I did not run the whole `commands.lint` command.
- Commit 2d5781f (test file only).

## Mutation checks

Run in the `mutate-ENG-180` scratch (stdlib-only tests, no provisioning). Each break was reset with `git checkout --` and `git diff --exit-code` exited 0.

- `bot/sync.py` `Sync.handle`, refusal condition replaced with `if False:` (the id is ignored, the rejected alternative): the new test failed on `[('1001','Recorded for Q2.')] != [refusal reply]`.
- `bot/sync.py` `Sync.handle`, refusal reply sent but `return` replaced by `pass`: the new test failed on the empty-answer assertion, `'B) fees' != ''` (reordered ahead of the reply assertion so it fails on its own check).
- `bot/sync.py` `Sync.handle`, `qid = answer.question or self.threads.get(...)` (trust the button's id instead of the thread owner): the new test failed on the reply list, `Q1 is closed; this answer was not recorded.`.
- `bot/sync.py` `Sync.post`, rebind line `self.threads[thread] = item.id` replaced with `pass`: the new test and both manager-order tests failed. The earlier note that this break passes does not hold at this tip, because the sed also hit the new-thread path line.
- Final assertion (Qb's own press records "B) fees"): covered by the `qid = answer.question or ...` break only indirectly; no separate break isolated it, and I report that as unmatched but kept it because it checks the post-refusal state the earlier assertions cannot reach.

tree-record on the task checkout before the scratch: ` M tests/acceptance/test_board_followup_cli.py`, hash 4ae10d4a4d28ce42b3019ce67db8944593c06992. After removing the scratch: same listing, hash e245f02a3cc10220491dcac5ca418c8780720d63. The hashes differ only because I reordered two assertions in my own test file between the records; no other file changed.

## Failures

None.

## Criteria not expressible in this harness

Sync ownership, restart, settled, withdrawn and two-follow-up criteria need the in-process async fakes and are pinned by `bot/tests/test_sync.py`. The Discord button `custom_id` parsing is pinned by `bot/tests/test_discord.py`. Prose criteria are review-checked.

## Verdict
verdict: PASS
tip: 2d5781f185c7b13c24779a302a592b7adafd5ba4
