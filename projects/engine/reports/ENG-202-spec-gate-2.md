# ENG-202 spec-gate report 2

ticket-lint: no errors, no warnings. I read ENG-197's branch tip in `$FACTORY_DIR/worktrees/eng-197-migration-number-check`, since it is not on origin.

## Checks

1. Grounded: `scripts/migration-check.sh` and `tests/acceptance/test_migration_check.py` exist at the ENG-197 tip, and the ticket says they are ENG-197's end state. `commands/upgrade.md` "Writing a migration" exists. At the tip, the contiguity loop runs `1..highest` and `highest` starts at 0, so a 000 file passes today. The ticket's claim holds. `scripts/state-version.sh` treats a migration as pending only when `n > current`, which matches the ticket.
2. Criteria are testable through the existing `tree()` and `fails()` helpers. A 000 file alone with version 0 makes `highest` 0 and the versions match, so only the new rule can fail it, and that case can fail at the base. Nothing pins a stale number or list.
3. Open questions: none.
4. Invariants: the listed ones fit.
5. Contracts: none introduced.
6. Size: about 6 LOC, with ENG-197 as the dependency. It is `reviewed` but not yet integrated.
7. Diagrams: not needed.
8. Decisions: no conflict.
9. On merge: `none`.
10. Risk: `standard` is right. Scope has no critical path and no strong-model trigger.
11. Docs: `commands/upgrade.md` is in Scope. `docs/guide.md:137` mentions `migrations/NNN-*` but states no numbering rule, so it is not stale. No other doc states a numbering rule.
12. Input validation: not applicable.
13. Correct as written: the quoted behaviors match the code. The Type is Bug and it corrects wrong behavior, so that is right.
14. Throwaway work: no overlap with another open ticket.
15. Unverified assumptions: `none` is right, since there is no external service.
16. High-risk hotspots: not applicable.
17. Rule exceptions: none added.

## Notes

- The ENG-197 header already says "contiguous from 001". The implementer only needs to make the header say explicitly that 000 is invalid.
- ENG-197's `upgrade.md` text does not say numbering starts at 001, so the conditional in Scope resolves to "add it".

## Verdict
verdict: READY
