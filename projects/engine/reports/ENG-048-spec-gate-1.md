# ENG-048 spec gate 1

Verdict: READY

Read at origin/main (fetched). Read commands/manage.md Stale PR body, Final summary, Auto-merge, Closing board check; INVARIANTS.md; REPO.md criticalPaths.

Checks: scope grounded (Stale PR body sweep sentence "At each check point, also read every run log..." exists; Final summary Needs you sentence about the open rule exists; Auto-merge already runs the sweep as a check point; no other file under commands/ or agents/ mentions check points or stale-body). Criteria are observable and none pin counts or names. Risk standard is right (adjacent invariants, no criticalPaths). On merge none, Unverified assumptions none, no open questions, no overlap with ENG-049.

Notes (non-blocking):
- Ordering: say the sweep runs after the closing board check (and any work an answer unblocks), immediately before Needs you is built. The Scope wording ("same step that runs the closing board check or right after it") leaves it open whether the sweep precedes the board check.
- Update the sentence in Stale PR body "once the file is gone, the next check point logs its resolved: line" so it also names the Final summary; the criterion "every statement agrees" covers it but the implementer should look for this one explicitly.
- Context says the Final summary is the only reader of the Open rule besides Auto-merge; the Once-per-file rule also reads open lines. Harmless.
