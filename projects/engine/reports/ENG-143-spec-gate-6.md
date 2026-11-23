# ENG-143 spec gate (report 6)

**Verdict: READY**

Lint (`ticket-lint.py --graph ... --spec`): exit 0, one warning (open-question). Judged under item 3: the owner question is about unattended resolution of a conflicting base-behind PR, an edge path, and the ticket says what happens meanwhile (exit 3 goes to Needs you). Not a gap.

Read at origin/main: `scripts/rebase.sh`, `scripts/checkout.sh` (`decide_reconcile`, `guard_replay`, `reconcile`), `scripts/graph.sh` (`list` exists), `scripts/allow.sh` header, `commands/manage.md` (run step 0, Rebases, Recorded PR head), the stack-only statements in README, guide, init, upgrade, and allow.sh. I ran no tests.

## Report 4 gaps: all closed

1. `--expect` from a stale task checkout: closed. Rebases now runs `checkout.sh task` first, with the pre-call record and own-commit check. It then reads the tip in its own Bash call and writes it literally into the allow-listed call. A failure there goes to Needs you with no `rebase.sh` call.
2. `UNKNOWN` dropped until the base moves again: closed. `lastBaseSha` is held for an `UNKNOWN` row, so the next pass reads again. I checked that `lastBaseSha` has no other reader at the base (only manage.md and a CHANGELOG line). The 0.2 and 0.3 work that re-runs is idempotent: the merged rows are already `integrated`.
3. Qualification decision was prose only: closed. `rebase.sh` checks the graph row (`in_review`, milestone `none`, exactly one row, read through `graph.sh list`) and `mergeStateStatus` (`DIRTY` or `BEHIND`) before any push. A table test covers `awaiting_merge`, a milestone row, no row, and `CLEAN`/`UNKNOWN`/`DRAFT`, with the realistic wrong selections in the mutation record. The in-flight-babysit skip stays prose and only removes rows from the selection.
4. Notes folded in: the `allow.sh` header is named and `scripts/` joins the grep. The usage table gains the malformed-tip and both `--merged` placements. The argument order is fixed. The checkout test's mutation record names "reset whenever diverged".

## Checks on the rest

- Item 1: every named file and function exists. `fork` resolves after the fetch and before the step-3 loop, so the existing step-3 checks run on it. At the base, the call `<project> <parent> fork --expect <tip> <child>` fails the `<old-tip>` hex check, so it is exit 2 and criterion 1 fails there as claimed.
- Item 2: criteria state behavior. The `decide_reconcile` criterion pins the pre-fetch tip rule. With local tip equal to the pre-fetch origin tip and a diverged origin, the base's guard finds no local-only commit above `prev` and dies 4, so the regression test fails at the base. With one commit above `prev` the guard still dies 4 on the old commits below it.
- Items 4, 5, 8, 9, 12: no problem found. The Invariants field is plausible, `On merge` is `none`, and no new contract name needs a CONTEXT.md entry.
- Item 10: `high` is right, since the change adds a force push.
- Item 11: the stale statements are listed with file and wording. They match what I found: manage.md Rebases, `init.md`, `upgrade.md`, the `allow.sh` header line 15, `README.md` line 49, and the `docs/guide.md` rebase row.
- Item 14: no open ticket overlaps. ENG-144 is the only other open unpushed ticket, and it concerns spec-gap folding.
- Item 15: the happy path (the `mergeStateStatus` values, drafts, `BEHIND`, and `UNKNOWN` timing) is listed.
- Item 16: the force-push qualification, the `--expect` refusal, the lease, and the reset-vs-guard decision each have a failing test. The headSha-before-sync order is the existing caller rule, and a stale pin makes a merge refuse rather than push, so it is not a new hotspot.
- Item 17: the only exception clause is "a `(rebase)` rework only when the fix is a new commit on top". The ticket edits every statement it knows of: the Rework in place kind, the aborted-branches line, and the "Only `rebase.sh` and the rebase agent force-push" rule. tech-lead's statements stay true.

## Notes

- Item 7: the ticket has a diagram and no Dependencies. Both are fine.
- The criterion that Scope's prose edits are "listed in the report" depends on the implementer's grep. The enumerated examples bound it well enough.
- If the implementer finds the explicit-form gh `--json` list is shared code, add `mergeStateStatus` only in the fork form, as the ticket says.
