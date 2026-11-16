# ENG-054 spec gate 5

Verdict: READY

Read at origin/main b1028c1 (ENG-053, ENG-055, ENG-058 integrated; Depends-on satisfied).

Re-spec 4 changes checked against the base:
- maxMergeRisk guard: Auto-merge says "With `autoMerge.maxMergeRisk` empty, the factory never merges or un-drafts"; babysit On GREEN ("merge the PR if it qualifies under Auto-merge. Otherwise never merge or un-draft") has no decline line at the base. The ticket's guard agrees with the open-PR pass's maxMergeRisk-empty paragraph (main ~790-792).
- Handoffs unit: Final summary step 4 files handoffs once, at the end of the mode, from the message's Needs you list. Each pass ends with an `ended` line, so a `drive once` or `drive-loop.sh` pass starts a new log; a single-session `drive` keeps one log (Run log section resumes only a log with no `ended` line). The ticket's session-log unit matches this, and scenario 6 (i) and (ii) are discriminating.
- Reopen clause: the `resolved: PR #<n> <file> (merged|closed)` form exists at the base (Stale PR body / Batch gate); the later-record-wins rule and the "listed" case for a reopened PR are consistent.
- Quoted base sentences (Auto-merge declined-PR sentence, open-PR pass steps 3 and 5, Final summary stale-body sentence, Handoffs sentence) match main. Class list and order match the Auto-merge conditions.
- Risk high, Invariants, On merge none, Unverified assumptions none, diagrams, docs search, input validation: no gap. No open ticket removes the same prose (ENG-056 depends on this ticket and edits the merge command only).

## Notes (non-blocking)
- A PR with an open stale-body line and a decline shows two Needs you items; state that this is intended or drop the decline item when a stale-body item for the PR is listed.
- A decline logged by a non-drive session (interactive babysit) and first listed in a later drive pass is never filed as a handoff; acceptable, the implementer should not "fix" it.
- A PR closed unmerged with no `resolved:` line stays listed; already accepted in the ticket.
- The "report quotes base prose" criterion is process; keep only if review enforces it.
