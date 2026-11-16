# ENG-056 spec gate 2

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md (Auto-merge ~1065, open-PR pass 790-806), scripts/checks-evidence.sh (lines 45/58 print `#$pr: qualified at $head (...)`), ENG-054 ticket, TASK-GRAPH rows 60-64. The five gaps from gate 1 are closed (pin per caller and requireChecks value, SHA from output line, failed-merge rule, PR state, ci-wait newer head).

## Gaps

1. Depends on - the ticket says `none`, TASK-GRAPH records ENG-056 dependsOn ENG-054 (which dependsOn ENG-053). All three edit the same Auto-merge, Batch gate step 5, babysit GREEN, and open-PR pass step 3/5 sentences, and ENG-054 explicitly writes the base for the "declined PR" sentence as ENG-053 leaves it. An implementer on `none` would edit the base prose and conflict. Fix: `Depends on: ENG-054`, and read/describe the prose as ENG-053 and ENG-054 leave it.

2. Scope, Logging bullet - duplicates ENG-054, which owns the `needs-you: #<n> not auto-merged: <reason>` form for all callers (form, never-open, repeat rule, Final summary listing) once under Auto-merge. ENG-056 re-states "every caller lists it ... logs it as `needs-you: #<n> not auto-merged: <reason>`" and rewords open-PR pass step 5, throwaway/conflicting work. Fix: drop the line-form bullet and the criterion 5 line-form clause; say instead that a failed merge is a not-auto-merged outcome logged under ENG-054's rule with the stderr first line (and head-moved wording) as `<reason>`, and state whether ENG-054's repeat rule applies (same stderr first line as the latest line = no new line). Without this it is unclear whether a failed-merge line is never open (ENG-054) or an open stop that blocks later Auto-merge.

3. Scope, PR state bullet - "reword the stays-draft rule so the two cases read distinctly" overlaps ENG-053 (keep-its-state wording, `needs_review`) and ENG-054 (keeps that wording). After them the base sentence is no longer "stays draft", so the criterion "no sentence says such a PR stays draft" and the "(a draft stays draft)" edit may target text that no longer exists. Fix: rebase the bullet on ENG-053's wording; ENG-056 only adds the failed-merge case (ready for review, open, not re-drafted) next to ENG-053's keep-its-state rule, and criterion 6 becomes "the prose states that a PR whose merge failed stays ready and open, not re-drafted, and no sentence implies it is draft".

## Notes

- Criterion 1's base quote: record base as origin/main with ENG-054 integrated, as ENG-054 does.
- Risk high, Unverified assumptions, On merge `none`, Invariants, no diagram: fine. Existing tests do not depend on the merge prose (only allow.sh rule tests).
- Source says the BACKLOG entry is no longer there; fine.
