# ENG-153 spec gate 4

Verdict: NEEDS_SPEC (one small gap)

`git fetch` run; `ticket-lint.py --graph ... --spec ... origin/main` exited 0 with no errors or warnings. ENG-150..152, 154..156
are drafts with no branch, so their ticket files were read as the contract. No scratch checkout was made.

Gate 3's gaps are closed: spec-gap now writes a `return` line (the handoff file's presence makes the next prescan exit 10,
ENG-152 Scope 4, so the `low` row case holds); suite `sha:` and the PR are verified (`gh pr view` before recording);
the failed `checkpoint.json` write and the suite `respecThreshold` cases have criteria; the handoff `<id>` rule now agrees
(ENG-152 Scope 13 says the row's task id and still accepts `<first>-<last>`, so ENG-155's reader needs no edit).

## Gaps

1. **Scope 3 "No rerun" vs ENG-152 Scope 11 - a usage-limit stop during the tech-lead session has two unreconciled rules.**
   Scope 3 says a usage-limit stop during the tech-lead's session writes one `error` line (`PR state unknown`) and the row stays
   `tested`. ENG-152 Scope 11 says a limit session stops new launches, writes `state` lines for work not started, prints
   `result: error`, `reason: usage-limit`, `limit: ...`, and exits 1. Scope 6 resolves this only for the suite. For the
   tech-lead the ticket does not say whether the run also prints the limit result and exits 1 (so drive-loop's limit wait runs),
   or ends as a normal handoff pass (exit 10). An implementer guesses, and the criterion ("one `error` line, row `tested`, no
   CI wait") passes under either. Not mechanical: it decides the exit path.
   - Fix: state that a tech-lead limit stop writes the one `error` line and also takes ENG-152 Scope 11's limit result
     (`reason: usage-limit`, exit 1, no `state` line for this row, since an `error` line already covers it), or that it does
     not; and add to the criterion the expected stdout `reason` and exit code.

## Checked, no gap

- Lint clean; 170 LOC; diagram present; Open questions `none`; Decisions (g)-(j) agree (one-row fast path = (i); design
  Stage groups 4 still says "each `pr:` line", which the ticket says the session updates); On merge `none`; Risk `high` correct;
  Invariants named are right.
- `batch-risk.sh <branch> <risk>` usage, `simplify:` and `tech-lead:` lines, exit 0 or 2 match; a one-row batch can only be
  sonnet (high gives `simplify: run` and hands off), which the Models criterion states. `ci-wait.sh <host/owner/repo> <pr>`
  matches.
- Hotspots (item 16) each have a failing-test criterion: record order and atomic write (graph.sh failing, read-only dir, replace
  forced to raise), PR verification against `gh pr view`, suite `sha:` mismatch, spec-gap routing, no rerun of tech-lead,
  CI timeout killing the group, no `gh pr ready/merge`.
- No new exception clauses against a stated rule (item 17); no new trust-boundary input (item 12); no throwaway work:
  ENG-152's `tested, awaiting Batch gate` line is replaced by design and Scope 8 covers its tests (no other file in the
  repo or tickets quotes that line).

## Notes

- ENG-155 line 41 still quotes "ENG-153 Scope 3: after a batch tech-lead `OPENED` whose `pr:` lines do not cover every row,
  the driver records the rows that did open ... then one `return` line". For a one-row batch this reduces to Scope 3's "no
  `pr:` line for this row: a `return` line", so behavior agrees, but the sentence describes a several-row case that no
  longer exists. Optional tidy in ENG-155; not blocking.
- Still open from gate 3 notes: state that the OPENED record creates `openPRs` (same layout) when the key is absent; state
  whether `--dry-run` prints `plan:` lines for stage 4.
- With `autoMerge.maxMergeRisk` set, every opened PR ends in an `auto-merge` handoff and exit 10; per the design.
