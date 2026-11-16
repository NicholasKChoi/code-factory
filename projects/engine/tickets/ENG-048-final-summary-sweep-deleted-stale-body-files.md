# ENG-048: Close stale-body items for owner-deleted files before the Final summary

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 10 (prose in commands/manage.md Stale PR body and Final summary; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "commands/manage.md Stale PR body (after ENG-039): `resolved:` lines for owner-deleted files are added only at check points" (found by the ENG-039 implementer)

## Context

Prompt-only change: the fix is prose in `commands/manage.md`, so no test can read it; a base reading
replaces the regression test (agents/ticket.md, For a bug).

A stale-body `needs-you:` line stays open until a `resolved:` line for the same PR and file exists in a
run log (Open rule). The owner's route out of a head-moved or retry-failed line is to delete the file.

### Cause

`commands/manage.md`, Stale PR body: the run-log sweep that gives a `resolved: ... (deleted by owner)`
line to every open line whose file is gone runs only "at each check point": a tech-lead return with a
failed rewrite, each Batch gate entry, and each Auto-merge consideration. The Final summary
(`commands/manage.md`, Final summary, Needs you) lists every stale-body `needs-you:` line that is open
per the Open rule, and is not a check point. Scenario at the base: the owner deletes the file after the
session's last check point (during the closing board check, or between passes of a `drive` session
that ends with no Batch gate), so the session ends with no `resolved:` line and the Final summary lists
the handled item under Needs you.

Why the gates missed it: no test exercises manage.md prose, and ENG-039's review checked the check-point
list against the cases that create the lines, not the Final summary that reads them. Same defect
elsewhere: the Final summary is the only reader of the Open rule besides Auto-merge, which already
runs the check (searched `stale-body`, `check point` across `commands/`, `agents/`, `pipelines/`,
`references/`, `templates/`).

## Scope

- `commands/manage.md`, Stale PR body (Batch gate): add the point where the Final summary is built to
  the places the run-log sweep runs, so a file deleted since the last check point gets its
  `resolved:` line (`deleted by owner` when no other closure applies) before Needs you is built.
  Only the sweep of open lines whose file no longer exists is added there; a Final summary does not
  retry a PATCH, delete files, or log new `needs-you:` lines. State the end condition as a rule, not
  a second copy of the sweep text.
- `commands/manage.md`, Final summary: Needs you is built after that sweep, in the same step that
  runs the closing board check or right after it, so a line is listed only while open after the sweep.
  Keep the phrasing consistent with the existing "open per the open rule" sentence.
- Check for other statements that list the check points (Auto-merge, `drive` mode text) and make
  them agree; do not change Auto-merge qualification.

**Out of scope:** the retry and head-moved behavior, the once-per-file rule, the Batch gate and
Auto-merge check points, scripts, tests, and the board.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Stale PR body states that a stale-body file deleted since the last check point gets its
  `resolved:` line when the Final summary is built, before Needs you is built, so a session that ends
  with no later check point does not list the handled item.
- [ ] The Final summary's sweep only logs `resolved:` lines for open lines whose file is gone; it
  does not PATCH, delete files, or log `needs-you:` lines.
- [ ] A stale-body line whose file still exists at the Final summary is still listed under Needs you
  and still blocks Auto-merge; no text weakens either.
- [ ] Base reading for the implementer's report: at the base, for a session whose last check point
  precedes the owner's deletion of the file, the text lists the open line under Needs you; the changed
  text does not.
- [ ] Every statement in `commands/` of when the run-log sweep runs agrees with the new one.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none
