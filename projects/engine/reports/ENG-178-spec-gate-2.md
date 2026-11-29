# ENG-178 spec-gate report 2

ticket-lint: no errors, no warnings. Code read at origin/main (`scripts/drive-loop.sh`, `bot/run.py`, `bot/intake.py`, `scripts/control.py`, `scripts/lock.sh`, `docs/guide.md`, `bot/tests/test_discord.py`). Scope names exist, the `key` computation matches `drive_request_path`, and the `lock_holder` call shape is right. No dependency, no exception clauses (item 17), no overlapping open ticket.

## Notes

- `docs/guide.md` lines ~417-428 (drive requests, `/drive`) and ~462 (yield sentence) are the stale statements; Scope names them.
- Existing `RequestLoopTest` cases will now run the real `lock.sh status` through `take_request`. Scope's rule for existing tests covers this; the implementer should stub or point the status call at a temp state dir so those cases stay hermetic.

## Spec gaps

- Scope `bot/run.py take_request` + yield stop - the design loses the request at the yield stop. The loop writes the request while it still holds the manager lock (the holder is kind `drive`), and `take_request` only blocks on an interactive holder, so a sweep in that window removes the request and starts `drive-loop.sh --from-answer`. That start finds the loop's flock held, touches `.rerun`, and exits 0. The yielded loop skips the rerun check by design, so the request is spent, the interactive session takes the lock, and the drive never resumes (the bug this ticket fixes). An implementer would guess whether the bot also defers on a pending yield, or whether the loop reruns after a yield. Proposed fix: close the window with a rule, either (a) `take_request` also leaves the request while `lock.sh yield-requested <project>` is live, or (b) a yielded loop, after releasing its locks, re-writes the request if `.rerun` exists. Add a criterion with a test that fails when this breaks: a sweep that runs while a yielded loop still holds the lock, with a `--from-answer` start that finds the flock held, leaves a request or leaves a drive that starts once the interactive session releases. Today's criteria only assert the request exists after the loop exits (criterion 2). That passes even when a sweep spent it in between. This is the untested hotspot (item 16) of an order of operations.
- Acceptance criteria 4 and 6 - criterion 6 ("the bot starts a drive after the release") and criterion 4's "a later sweep starts exactly one drive" are only covered end to end by separate unit and acceptance cases, with no test of the real chain across `take_request`, the loop's held-interactive exit, and the release. Proposed fix: state which test asserts the chain (for example a `RequestLoopTest` case with a real `lock.sh` holder and a stub `start_drive`, run through re-leave then release). If the chain is meant to be verified by the two halves, say so. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1
