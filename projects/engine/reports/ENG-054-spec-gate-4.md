# ENG-054 spec gate 4

Verdict: READY

Read at origin/main b1028c1. ENG-053 (#101), ENG-055 (#102) and ENG-058 (#104) are integrated, so the Depends-on is satisfied and the base is the right one for reading.

Gate 3's one gap is closed. Scope now edits Mode: `drive` Handoffs so a decline is filed only in the pass that logs its `not auto-merged:` line, and scenario 6 covers it. The quoted Handoffs sentence ("everything under Needs you that the board does not already carry is filed") matches main line 766-768. Final summary step 4 (ENG-058) files handoffs for the message's Needs you list, so the Handoffs edit fits it.

Checks run against the base:
- Quoted prose matches: Auto-merge "keeps its current state ... list it under Needs you with the reason", open-PR pass step 3 "never open" sentence, step 5, the Final summary stale-body sentence, and the `resolved: PR #<n> <file> (merged | closed ...)` form.
- The class list agrees with `checks-evidence.sh` outcomes as step 3 describes them (1, 3, 124, other) and with the Auto-merge condition order.
- ENG-055 is integrated, so the step 3 conflict gate 3 expected is gone. The `maxMergeRisk`-empty paragraph (line 792) already says no `not auto-merged` line is logged, which agrees with this ticket.
- Risk high, Invariants (Merging stays gated; Rules agree across agents), On merge none, Unverified assumptions none, diagrams, docs search, and input validation are fine. No open ticket removes the same prose.

## Notes (non-blocking)
- A PR with an open stale-body line and a decline will show two Needs you items. State once that this is intended, or drop the decline item when a stale-body item for the same PR is listed.
- A decline logged by a non-drive session (interactive babysit) and first listed in a later drive pass is never filed as a handoff, by the Handoffs rule as written. Acceptable, but the implementer should not "fix" it.
- A `resolved: ... (merged|closed)` line exists only for PRs that had a stale-body file, so a PR closed unmerged without one stays listed. The ticket already accepts this.
- The criterion that the implementer's report quotes base prose is process. Keep it only if review enforces it.
