# ENG-135 spec-readiness gate (report 2)

Ticket: tickets/ENG-135-loop-start-discovery-drained.md (risk high). Read at origin/main 31547f6
(ENG-131 integrated), ENG-133 judged from its ticket file. `ticket-lint.py` printed no errors or warnings.

## Verdict: NEEDS_SPEC

## Gaps

1. **Scope 3 (Files, discover-session cap rule) and criterion 6 - prose exception to the cap rule, with
   no test (items 16 and 17)**. The ticket adds an exception to the checkpoint rule in `commands/manage.md`
   Files (exit 3 means: launch nothing more, log `cap:`, end through the Final summary order with the
   terminal condition **context cap**). In a `discover` session with `CODE_FACTORY_DRIVE_PASS=1` it instead
   launches no scanner, records none, skips the remaining discover steps, and ends as Mode `discover` ends.
   Two problems:
   - The rule lives only in a prompt. The tests fake the session, so nothing fails if the session records
     scanners it never ran (the scanner then looks run and is skipped for a whole interval) or runs step 4.
     Criterion 6 tests only the loop's reading of the marker. This is an untested hotspot (item 16).
   - Other statements of the same rule are not listed or edited: `commands/manage.md` Run log ("a context
     cap stop (`cap:`, Files)", about line 377) and Mode `drive` Terminal conditions **Context cap**
     (about line 1041), plus the Files bullet that lists "a discovery scanner group" as a checkpoint unit.
     Each reader follows only the statement it loads (item 17).
   - Proposed fix: design the exception out. After this ticket a drive pass never picks `discover`, and
     the loop-start session is the only drive-loop session that reaches the `discovery` checkpoint unit.
     Drop the "a discovery scanner group" unit from the Files list (the scanners run in sub-agents, so
     the session's own context barely grows). Then the discover-session rule, the discover-specific final
     message wording, and the discovery `cap:` marker path all go away. The loop still logs
     `issue: discovery passed the context cap (...)` from the peak. If the owner wants the checkpoint
     kept, the alternative is a tested script: have `discovery.sh record` or a new script refuse to
     record a scanner when the marker exists, with an acceptance test, and list and edit the three
     manage.md statements above. This is a design change against M3 (C2 and the checkpoint row), so the
     fix for the design row may be `owner`.

2. **Acceptance criteria 7, 8, 14 - lock hotspots lack a failing test (item 16)**. For a high-risk
   ticket, the defects whose revert does not undo them are not each pinned by a criterion:
   - The discovery flock must be held through the due check and the session, and released before pass 1.
     Criterion 7 tests only a lock held by someone else, and criterion 8 only that the session inherits no
     descriptor. A mutation that never closes the loop's descriptor, or releases it before the session,
     passes every listed test. Add: the discover call's stub makes a non-blocking flock on a fresh open of
     `discovery-<fkey>.lock` and gets busy, and the pass-1 call gets the lock; the lock is free after the
     loop ends.
   - The discover session must run with the loop's `CODE_FACTORY_LOCK_OWNER` and `DRIVE_PASS=1`, and the
     loop must not export `DRIVE_PASS` (the trap's `lock.sh release` would then leave the manager lock held
     until its lease expires). Add: the recorded env of the discover call equals the pass call's lock owner
     and has `DRIVE_PASS=1`; the project's manager lock is free after a loop that ran discovery, after the
     `noplugin` stop, and after the busy-discovery-flock path (as `assert_lock_free` does in YieldTest).

3. **Invariants (item 4)**. "No owner answer is lost" (`Paths: bot/**`) is not named. The ticket does not
   touch `bot/`, but it is adjacent: the lean `drained` conditions and the `noplugin` stop with `$rerun`
   exist to keep answered items from being skipped. Name it as adjacent.

## Notes (non-blocking)

- Scope and Overlap are stale at the base: they read code at `9920532` and list ENG-131 as `draft`.
  ENG-131 is integrated (`origin/main` 31547f6; `pass-context.sh` and the Files checkpoint paragraph
  exist). Re-ground against `origin/main` and drop ENG-131 from the in-flight overlap list.
- The "claude session does not inherit the flock descriptor" requirement needs an edit to `run_claude`
  (ENG-133's function: for example `8>&-` on its launch) or a close on the call site. Say which, so the
  two tickets do not both edit it.
- `flock -n` returns 1 on conflict and also for some other failures; the busy and unusable branches should
  tell them apart, for example with `-E`. Leave to the implementer, but the unusable-path test (a
  directory) only covers an open failure.
- After a `noplugin` stop the end-of-script code `(( n > max )) && ... stopped at the N-pass cap` must not
  fire; the criterion "ends the log with `total cost:` and `ended`" does not forbid that line. Consider
  adding "and no `stopped at the` cap line".
- Checked and fine: the `wait` test's regex at base (`^- (?!\()`) matches the ticket's description; `board.py
  free` prints nothing and exits 1 on a missing file (so "missing `QUESTIONS.md` is no free slot" holds);
  `discovery.sh due` runs `gh issue list` only for `standalone` past no interval, as criterion 2 says;
  the fixture strips `CODE_FACTORY_DRIVE_PASS`; existing `test_next` and `test_drive_loop` cases
  (`test_lean_reads_a_non_leading_tag`, `LeanLoopTest`, `WaitPickTest`, the flock stub handoff test) keep
  their assertions as the ticket says; `control.py` counts only `pass <n>:` lines and shows a `stopped`
  line as the outcome; every quoted log line has a source in design/M3.md C2 and Behavior rules; no
  other statement of when `discover` is picked was found beyond those the ticket lists (manage.md Backlog
  intake's "`discover` (picked or named)" stays true).
- Open questions: none; Decisions: none conflicting; On merge `none` is right; Risk `high` is right.
