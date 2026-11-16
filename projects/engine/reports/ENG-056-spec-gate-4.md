# ENG-056 spec gate 4

Verdict: READY

Read at origin/main (b1028c1): commands/manage.md (Auto-merge ~1076-1103, Recorded PR head, babysit GREEN, open-PR pass), scripts/checks-evidence.sh, the ENG-054 ticket (re-spec 3, status ready), TASK-GRAPH rows 60-65, spec-gate-3 report.

The one gate-3 gap is closed. Scope now adds a failed-merge class to ENG-054's reason-class list, last in list order, adjusts the list's lead-in, puts the stderr first line and head-moved wording in the detail, and compares repeats by class. Criterion 5 carries a same-class and a different-class scenario.

Checks:
- Grounding: Auto-merge's merge sentence is at base with no pin; `gh pr merge` appears only there, in the permission-denial sentence, and in init.md, upgrade.md and allow.sh, which `gh pr merge *` already covers. checks-evidence.sh prints `#<pr>: qualified at <sha> (...)`, which matches the ticket's pin source. "No current head" output carries no qualified line, so the pin only exists on qualification.
- Contracts with ENG-054: the line form, never-open rule, repeat rule and Final summary listing stay in ENG-054, and ENG-056 only adds the class and its detail. ENG-054's class list is closed at its base ("no class for a merge that ran and failed"), so the extension is consistent and nothing duplicates. ENG-054's Handoffs rule files a decline in the pass that logs it, so a failed-merge line behaves like the other classes.
- Criteria: prose-only with a scenario criterion in place of a test. No match counts. Existing tests do not depend on the merge prose.
- Risk high, invariants, on merge none, unverified assumptions, diagrams: fine.
- No throwaway overlap: ENG-053 is integrated and ENG-054 is ready and a dependency.

## Notes

- If ENG-054 lands with a different class-list location or lead-in wording than its ticket, the implementer adjusts to what is in manage.md; the ticket says to adjust the lead-in rather than quote it.
- Run ENG-056 only after ENG-054 is integrated; the report-quoting criterion (base = origin/main with ENG-053 and ENG-054) depends on it.
