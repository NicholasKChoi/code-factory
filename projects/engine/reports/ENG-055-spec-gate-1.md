# ENG-055 spec gate 1

Verdict: READY

Read at origin/main after `git fetch origin`. No scratch checkout.

## Checks
- Grounded: `commands/manage.md` `### Open-PR pass` (line 753), steps 3 and 5, Batch gate step 5 (line 983, "when maxMergeRisk is set"), and the Auto-merge section (line 1053, "With maxMergeRisk empty, the factory never merges or un-drafts") all exist and match the ticket's quotes. The other statements it lists exist: the drive-end text (lines 177 and 182), the `retro` stage table row (711), the Auto-merge caller list (1051), and `pipelines/retro.md` line 12 ("auto-merges those that qualify"). It also names the retro and next-step mentions at lines 638 and 643 only implicitly, which Scope's "check each" covers.
- Criteria are observable. The scenario is concrete and each branch (empty and set) is stated. No searches over code, no stale counts, no quoted function names. No tests read manage.md or the pass (grep of tests/ and scripts/ found nothing).
- No open questions. Invariants are named and not contradicted. Docs are in Scope. No input validation, no unverified assumptions, ~15 lines. On merge `none` is correctly formed. Risk `standard` is fine: no criticalPaths entry is touched.

## Notes (non-blocking)
- Line 411 (Chore budget) already says "with maxMergeRisk empty, every one", which agrees with the new rule. No change is needed there.
- ENG-053 and ENG-054 (both draft, not integrated) edit the same Open-PR pass step 5 and Auto-merge text. They do not remove or replace what ENG-055 adds, so this is not throwaway work, but expect a textual conflict. Whichever lands second rebases. ENG-054 keeps steps 3 and 5 "as they are", so the gate wording should not move.
- The empty-`maxMergeRisk` path keeps the reconcile even though the "with no candidate" path currently skips it. Scope states this decision (reconcile, intake, end), and the ticket-agent report records it. The implementer must keep line 182 ("terminal `retro` with open-PR pass candidates runs the reconcile") consistent with it.
- The BACKLOG item named in Source is no longer in BACKLOG.md (likely removed when the ticket was filed). Harmless.
