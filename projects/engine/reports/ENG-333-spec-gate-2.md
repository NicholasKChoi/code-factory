# ENG-333 spec-gate report

Read at `origin/main` (fetched). The lint ran with no errors and two warnings.

- `sibling-overlap` (ENG-335, `docs/guide.md`): `docs/guide.md` is a `hubFiles` entry, so no Depends-on is needed.
- `review-only` on the guide criterion: the text is a doc no test can run, so review may confirm it.

Checks that pass:

- `bot/run.py` at the base has `NoticeRecord`, `drive_end_sweep`, `drive_notice`, `waiting_lines`, `request_loop`, `start_up` and `notices_path`, as the Scope quotes them.
- The design's Contracts and decision rows for M8.5 match the Scope.
- The only doc the change makes untrue is `docs/guide.md` line 369, and it is in Scope.
- `bot/tests/test_discord.py` (the `request_loop` arguments) and `tests/acceptance/test_drive_end_sweep.py` are named in Scope.
- Risk `high` is stated and is not understated.
- The invariant entry is named.
- There are no open questions.

## Notes

- Criterion 2's "a test that kills the process between the two" is best built by making the record write raise, or by stopping the driver subprocess at that point. Say which, so the implementer does not try a real signal.
- A crash between a successful flush post and the pending-file save re-posts those entries once. This is the same class of risk as the listed Unverified assumption; consider naming it there.

## Spec gaps

- Scope `drive_end_sweep` and Acceptance 1 - the order of the at-once post and the pending-entry drop is not fixed. If the post comes first and the process dies before the drop, the restart treats the unrecorded log as quiet and records it silently. The pending entry then posts again later, so the log is posted twice, which the invariant forbids. With the drop first, a crash before the post leaves the log unrecorded, so the next sweep posts it. The implementer would guess the order, and this is a `high` hotspot whose criterion tests only the end state - fix: Scope fixes the order (drop and save the pending entry, then post, then set the record), and a criterion names a test that fails the post, or raises between the steps, and shows the log posts exactly once in total across the restart.
- Scope "An entry whose ... project is no longer in the served set ... its board lines come from its own project's board path, stored in or derived from the entry" - the pinned layout `{project, end, cls, reason, passes, cost, new, pauses}` has no board path. `board_of` finds a board only among served boards, and a board's file name is not derivable from the project dir. For an unserved project the implementer must guess between adding a `board` key (which breaks the layout the design fixes) and assuming a file name. Acceptance 12 depends on this - fix: pick one. Either add `board` to the layout in both the ticket and `design/M8.md` (and the Contracts sample), or state the derivation rule and its fallback when that file is absent (no waiting lines, drive line still posted). Then make criterion 12 test that case.
- Scope Wiring versus Existing tests - the rules conflict on a sweep given no digest. Wiring says "a loop given no digest keeps today's behavior", yet `drive_end_sweep` "takes the digest as a further argument" and Existing tests says other tests "pin the old timing in setup (a zero quiet window)". The driver in `test_drive_end_sweep.py` calls `request_loop` with a record and no digest, so whether those tests keep their assertions unchanged is a guess - fix: state that `digest=None` makes `drive_end_sweep` post every noticeable End at once and that `flush_digest` is skipped. Then limit the rule for existing tests to the ones that now pass a digest.

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=0
