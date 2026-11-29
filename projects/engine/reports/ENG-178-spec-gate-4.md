# ENG-178 spec-gate report 4

ticket-lint: no errors, no warnings. Code read at origin/main (`scripts/drive-loop.sh`, `bot/run.py`, `bot/intake.py`, `scripts/control.py`, `scripts/lock.sh`, `docs/guide.md`, `bot/tests/test_discord.py`, `tests/acceptance/test_drive_loop.py`). The report 2 gaps are closed: the loop writes the request only after releasing the manager lock and the flock, `take_request` defers on a live yield request, and the chain is stated as two halves joined at the request path. Scope names exist, and the `key` computation matches `drive_request_path`. `RequestLoopTest.setUp` already patches `XDG_STATE_HOME` to a temp dir, so the hermetic-test rule is workable. No dependency, no exception clauses against a repo-wide rule (item 17), no overlapping open ticket. The remaining race (a status read that sees no holder, then an interactive acquire, then a start) is covered by the loop re-leaving the request.

## Notes

- Criterion 2 needs the test to see "the request first exists" with the flock and manager lock both free. A stub `lock.sh release` can check the manager lock. The flock release (`exec 9>&-`) has no stub hook, so the test needs a stubbed command on PATH (for example the `mv` or write command) that tests the flock at that moment. The implementer must choose that hook, and review should confirm that a mutation writing between the manager release and `exec 9>&-` fails.
- `tests/acceptance/test_drive_loop.py` lines ~419-470 and ~1127-1135 (yield stops) will now leave a request file in the state dir. Scope's existing-test rule covers them.

## Spec gaps

- Scope `scripts/drive-loop.sh` held-interactive exit - the exit keeps the stdout line "a manager is already running for <slug>; it routes the answer before it ends: ...", which is false for an interactive holder once the loop defers the drive (a retro or milestone mode never routes the answer); it is owner-visible in `drive-loop.log` and is the evidence in issue #237, so an implementer would guess whether to keep or change it - fix: add to Scope that the interactive-holder branch prints a line stating the drive is deferred until the lock is released and still naming the holder summary, keeping today's line for a non-interactive holder, and add a criterion that the interactive-holder case's output says the drive is deferred and does not say the manager routes the answer [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
