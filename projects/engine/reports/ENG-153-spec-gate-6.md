# ENG-153 spec gate 6

Verdict: READY

`git fetch` run; `ticket-lint.py --graph ... --spec ... origin/main` exited 0, no errors or warnings. ENG-150..152, 154..156 have no branch; ticket files read as the contract. No scratch checkout made.

Gate 5's one gap is closed: the criterion "(respec 4) With a fast-path `tested` row and no earlier stage work, `--dry-run` prints one `plan: batch suite <id> (<model>)` line and no tech-lead plan line, launches nothing, and leaves the state dir unchanged" covers Scope 7 and agrees with ENG-152 Scope 1 (`plan: <stage> <agent> <id> (<model>)`) and its "launches and writes nothing" criterion.

No other changes since gate 5 (only the added criterion and the Re-spec 4 note). Gate 5's checks stand: grounded scope, testable criteria, no open questions, invariants named, contracts agree with ENG-152, size 170 LOC, risk high correct, On merge none, no new exception clauses, no throwaway work, every high-risk hotspot (record order and atomic write, `gh pr view` verification, suite `sha:` mismatch, spec-gap routing, tech-lead no rerun, CI timeout group kill, no `gh pr ready/merge`) has a failing-test criterion.

## Notes

- ENG-155 still quotes ENG-153 Scope 3 as covering several-row batches; behavior agrees for one-row batches. Optional tidy.
