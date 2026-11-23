# ENG-154 ticket author (report 2, re-spec 1)

Ticket: `tickets/ENG-154-drive-loop-runs-pass-driver.md` (re-specced in place, `## Re-spec 1 - 2026-11-23` appended).
Read at `origin/main` 6cc78f0; sibling tickets ENG-150..153, 155 read for their end state.

## Summary

ENG-154 "Run the pass driver from drive-loop.sh for `run` picks under `passDriver: script`". Component: scripts. Risk: high. Size: about 150 business lines; it was 110, and the `.sh` migration adds about 50. Depends on ENG-150, ENG-152 and ENG-153. It covers M4.4, M4.1 (`agent:` log lines) and M4.3 (exit 10 falls back to a session). There are 18 criteria; 9 are tagged `(respec 1)`, and 3 of those are new. Lint: `ticket-lint.py --graph --spec` printed no errors and no warnings.

## Findings folded in

- **Gap 1** (usage-limit and error passes):
  - Scope 4 now applies to every driver exit. The `agent:` lines are logged and the cost goes into the total before any wait, retry, stop or fallback.
  - Every exit except 10 then writes a `session=driver` pass line. An error pass's `error=` names the `reason:`, or the exit code or signal when the driver printed no reason. This also covers the spec-gate note about crashes.
  - The usage-limit and other-exit criteria now check the `agent:` lines, the pass line and the cost.
- **Gap 2**: new criterion. On exit 10, `changed=` is judged against the fingerprint taken before the driver ran, so a driver that moved rows and handed off counts as a change. Scope 5 says the fingerprint is not retaken.
- **Gap 3**: the limit criterion now also covers a past epoch and a missing `limit:` line. Each waits as an unparseable reset does: never 0 seconds, never a day. The drive-loop tests have no usage-limit case at base, so Scope 8 says these are the first. How a test observes the wait is left to the implementer.
- **Gap 4** and the session decision: the migration is now `migrations/011-pass-driver.sh`, shaped like 010 and stdlib-only per decision (j).
  - Its anchor chain: after the `upgrade:` block, else after `worktreeRoot`, else before the closing `---`. The template puts the field right after the `upgrade:` block.
  - An existing `passDriver` leaves the file byte-identical, and a second run changes nothing.
  - A missing REPO.md or one without front matter is left alone, with exit 0.
  - It has a new test under `tests/acceptance/`, with one case per anchor, a whole-file comparison, the already-present case, a second run, and the no-front-matter case.
- **Gap 5** and decision (g): `verdict.py` is dropped from Scope 7, the criteria and the list edits, and is listed as ENG-151's under Out of scope. `run-pass.py` stays in this ticket.
- **Gap 6**: Scope 9 lists every site the search found and assigns them to ENG-155 (its Scope 6 and 8). The sites are the `docs/guide.md` Flow intro, the `LOOP` row and the `driveOnAnswer` paragraph, plus the two `commands/manage.md` statements (Mode `drive` and Fresh-session loop).
- **Gap 7**: the `cap_hit` sentence is deleted, and the behavior is kept.
- **Notes**:
  - The Scope 1 "as `state-version.sh` reads" reference is dropped.
  - Scope 3 says the stream is overwritten on an exit-10 fallback, after the `agent:` lines are logged.

## Diagrams

One Mermaid flowchart of the `drive-loop.sh` pass loop (core control loop), grouped into read, act and record. It is updated so that `agent:` logging and the cost come before every exit branch.

## Open questions

none

## Overlap

- **ENG-151:** its file at the time of this run still says "No allow rule". Decision (g) gives the `verdict.py` allow rule and its `commands/upgrade.md` and `commands/init.md` list entries to ENG-151, which is being re-specced in parallel. If ENG-151 does not pick them up, no ticket adds that rule.
- **ENG-155:** its Scope 2 wording, "the ones ENG-151 and ENG-154 add", is still correct: ENG-151 adds `verdict.py` and ENG-154 adds `run-pass.py`.
- **ENG-154 and ENG-155:** both edit the same permission lists in `commands/upgrade.md` and `commands/init.md`. ENG-155 depends on ENG-154, so this means a rebase, not a conflict.
- No open ticket deletes code this ticket edits.
