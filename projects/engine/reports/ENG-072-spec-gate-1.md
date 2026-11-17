# ENG-072 spec-gate 1

Verdict: NEEDS_SPEC

Read at origin/main: scripts/next.sh, commands/manage.md (Owner answers, Re-spec route, Mode next step 2), tests/acceptance/test_next.py and fixture.py. Grep of commands/, pipelines/, scripts/ and agents/ for `-ticket-` / `-spec-gate-` finds only next.sh and manage.md (Mode next), so the scope's "other places" sweep is clean. The ENG-068 hotspot bar was not applied (ticket text not available).

## Gaps

1. Scope (next.sh recency signal) - the ticket leaves the signal to the implementer ("for example mtime, or commit order in the state branch"). Neither works as written, so the implementer would guess:
   - mtime: a git clone or pull sets every checked-out file's mtime to checkout time, so after a state pull the two reports tie, and the ticket's own tie rule ("gate is newer") then reports `continue` for a genuinely re-specced row. That is the same bug in the opposite direction. mtime is also coarse (about a jiffy), so the three-file writes in `test_respecced_needs_spec_row_forces_run` (ticket-1, gate-1, ticket-2, written back to back by `reports()`) can tie and flip the test.
   - commit order: the fixture's state dir is uncommitted files inside the code repo, and a fresh re-spec report is uncommitted until the pass ends, so history cannot order it; one commit can also hold several reports.
   - Fix: state one deterministic signal that works on uncommitted files and after a clone. Options: (a) read the order from file content, for example a required first line in ticket and spec-gate reports (a verdict line already exists for the gate; the ticket agent would need a marker, which touches "how reports are numbered/written" and is currently out of scope), or (b) keep `<n>` but make a single shared counter (next free `n` across `<id>-ticket-`, `<id>-spec-gate-`) so numbers order across kinds; this is a one-line change to manage.md line 93's "next free n" rule plus next.sh, and it avoids filesystem metadata. Either way, drop "the implementer picks" and say how the acceptance cases set the order (the `reports` helper needs an explicit order, since back-to-back writes cannot be relied on). Unverified assumptions then no longer needs the mtime/pull entry, or lists the new signal's real assumption. This is the gap that blocks readiness.
2. Scope (existing tests) - "the existing three cases keep their assertions" is not achievable with an unspecified signal (see 1); state that the `reports` helper is updated so all needs_spec cases, old and new, build an explicit order.
3. Scope and criterion 5 (fold rule) - "gaps no re-spec has folded in" has no stated test, so the implementer guesses. State the rule: the latest spec-gate report's Gaps are unfolded exactly when no ticket report is newer than that gate report (same recency signal as next.sh); when a ticket report is newer, they were folded and only the answer is passed. Also say what "have the Re-spec route and Mode next agree" requires in text (Re-spec route already passes findings; it should point to the single fold rule in Owner answers rather than restate it).
4. Acceptance criteria 1 - the first sentence and the parenthetical contradict (the "regression case" expects `continue` under a criterion headed `run`). Split into two criteria: ticket newer gives `run` forced; gate newer with ticket `<n>` higher gives `continue`.

## Notes

- Criterion 5's "no `commands/` or `pipelines/` text still says ..." is a doc-wording search and is fine.
- Risk `high`, Invariants, Diagram, Depends-on none, LOC, On merge `none`, no open questions, no input-validation or contract issues, no overlap with other open tickets: checked, fine.
- Add a criterion that `commands/manage.md` Mode next sentence (line 717 at base) and the next.sh comment (lines 105-106) match the new rule.
