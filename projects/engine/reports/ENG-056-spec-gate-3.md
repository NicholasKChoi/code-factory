# ENG-056 spec gate 3

Verdict: NEEDS_SPEC

Read at origin/main (b1028c1; ENG-053 integrated, ENG-054 still needs_spec so read from its ticket): commands/manage.md (Auto-merge 1076-1103, open-PR pass 784-835, Recorded PR head 1016, babysit GREEN 1139), the ENG-054 ticket, TASK-GRAPH rows 60-64. The three gate-2 gaps are closed (Depends on ENG-054, logging under ENG-054's rule, PR state beside ENG-053's wording). Scope grounding, pin per caller, risk, invariants, docs grep, unverified assumptions, on-merge: fine.

## Gaps

1. Scope "logging a failed merge" and criterion 5 - ENG-054 defines "same reason" as same reason class: the class is named first in every `<reason>`, and the head SHA, durations, exit codes and detail wording are ignored. Its class list has one class per unmet Auto-merge condition or checks-evidence outcome, with none for a merge that ran and failed. ENG-056 says the `<reason>` is "the stderr first line plus head-moved wording" and the repeat rule applies when "the latest decline line already has the same reason" (criterion 5: "a second failure with the same reason"). An implementer cannot tell whether "same" means same stderr text (which includes the moved head SHA, so it almost never repeats) or same class, and has no class label to put first in the line, so the line is not valid under ENG-054's form. The "add only what ENG-054 lacks" instruction omits exactly what it lacks. Proposed fix: Scope adds one class to ENG-054's list for a failed `gh pr merge` (the implementer picks the label). Its position in the list order is last, since the merge runs only after every condition holds. The `<reason>` is that class, then the stderr first line and head-moved wording as detail. Repeat comparison is by class under ENG-054's rule: a second failed merge logs no new line while the latest decline line has that class. Criterion 5 drops "same reason" for "same class (a different stderr line or head SHA alone is not a new line)".

## Notes

- Mutual dependency: ENG-054's reason-class bullet says the class list is closed ("They are, one per unmet condition..."). Since ENG-056 depends on ENG-054, ENG-056 extends the list (the fix above). Do not edit ENG-054 for it unless the manager prefers ENG-054 to carry the class.
- Scope bullet 1 "Define `<pin>` once" and "taken from that same call's output": the base open-PR pass step 3 already says the script's one output line is the `<reason>`. Reading the SHA from the same line is consistent.
- Existing tests: only allow.sh rule tests mention `gh pr merge`; the added flag is covered by `gh pr merge *`. No test depends on the merge prose.
- `gh pr view --json headRefOid` for the diagnostic is read-only and already used by Recorded PR head; no allow change needed.
