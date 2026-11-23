# ENG-153 spec gate 5

Verdict: NEEDS_SPEC (one mechanical gap)

`git fetch` run; `ticket-lint.py --graph ... --spec ... origin/main` exited 0, no errors or warnings. ENG-150..152, 154..156 have no branch; ticket files read as the contract. No scratch checkout made.

Gate 4's gap is closed: Scope 3 states a tech-lead usage-limit stop writes the one `error` line, prints `result: error`, `reason: usage-limit`, a `limit:` line, and exits 1 (ENG-152 Scope 11; its `state` lines cover only work not started, and the row already has an `error` line); the criterion states each exit. `openPRs` creation when absent is in Scope 3 and a criterion. Scope 7 (dry run) matches ENG-152 Scope 1's `plan: <stage> <agent> <id> (<model>)` form.

## Gaps

1. **Acceptance criteria - Scope 7 (dry run) has no criterion** - mechanical. Scope 7 adds a behavior (`--dry-run` with a fast-path row prints `plan: batch suite <id> (<model>)` and no tech-lead plan line, launches nothing, writes nothing) that no criterion checks; ENG-152's dry-run criterion covers only earlier stage groups. Fix: add a criterion for the case Scope 7 states: `--dry-run` on a fast-path `tested` row prints the one suite `plan:` line with the resolved model and no tech-lead `plan:` line, launches no session, and writes no run log, handoff, or checkpoint change.

## Checked, no gap

- Items 1, 3-5, 8-9, 12, 13, 15, 17: grounded in ENG-152's layer and `batch-risk.sh`, `ci-wait.sh`, `checkout.sh task` usage; no open questions; decisions (g)-(j) agree; no new exception clauses; no throwaway work (the `tested, awaiting Batch gate` line is replaced by design and Scope 9 covers its tests).
- Item 16 hotspots each have a failing-test criterion: record order and atomic write, `gh pr view` verification, suite `sha:` mismatch, spec-gap routing, tech-lead no rerun, CI timeout group kill, no `gh pr ready/merge`.
- Risk `high` correct; size 170 LOC; On merge `none`; Invariants named are right.

## Notes

- ENG-155 still quotes ENG-153 Scope 3 as covering several-row batches; behavior agrees for one-row batches. Optional tidy.
