# ENG-153 spec gate 3

Verdict: NEEDS_SPEC

`ticket-lint.py --graph ... --spec` printed no errors or warnings. Read at `origin/main`. ENG-152 and its siblings are
drafts with no branch, so their ticket files were read as the contract. No scratch checkout was made.

Gate 2's gaps are closed: the batch id is `<id>-<id>`, `openPRs` entries are exactly `{"headSha": ...}`, tech-lead is
never rerun, the record order is stated and atomic, the suite Source line is `passed tips: none`, the CI wait kills its
process group, and the criteria wording is rule-based. The gaps below are new.

## Gaps

1. **Scope 2 (suite `spec-gap`) - the route loses the gap.**
   Scope 2 says `spec-gap` "sets `needs_spec`" and writes nothing else: no handoff line, no ticket-agent launch. The next
   pass's prescan (ENG-152 Scope 4) stops on a `needs_spec` row only while `next.sh gaps <id>` prints a path, and that
   prints the latest spec-gate report. A `low` row has no spec-gate report, so the prescan passes, and stage 1 (ENG-152
   Scope 7) lints it clean and sets it `rework` (it has a `branch`) with the suite's gap never routed. A `standard` row
   exits 10 on a stale READY report with no handoff line, and the manager re-specs from the wrong report. The suite
   report has no `## Spec gaps` section either (design Contracts: a suite spec-gap is a `fail:` line), so the driver
   cannot re-spec it itself the way ENG-152 Scope 9 does for review.
   - Fix: on `spec-gap`, set `needs_spec` and also write a `return` line (agent `suite`, the report, word `FAIL`, why
     naming `spec-gap`), so the file's presence stops the next prescan and the manager routes it per the gate table. Add
     the criterion: after a suite `spec-gap` the row is `needs_spec`, one `return` line exists, and a following pass for
     a `low` row exits 10 at the prescan instead of reaching `rework`.

2. **Scope 2, Scope 3 (item 16, hotspot) - nothing checks that the PR the driver records is the code the suite tested.**
   Suite PASS only needs the word; its `sha:` is never compared to the row's `branchTip`. Tech-lead's `pr: <id> <n> <sha>`
   is written into `openPRs.<n>.headSha` and the row's `branchTip` unverified. manage.md Rules ("you verify agent claims
   that drive a state change: a SHA exists; a PR exists") and ENG-152 Scope 9 (review `tip:` must equal `branchTip`)
   both do this check. A wrong `sha:` records a head no gate saw, and the later Rebases and Auto-merge head pin read it.
   - Fix: (a) a suite PASS or FAIL whose `sha:` differs from the `branchTip` it was launched on writes a `return` line
     (agent `suite`, word as parsed), launches no tech-lead, and leaves the row unchanged; (b) before step (1) of the
     OPENED record, verify with `gh pr view <n> --repo <host>/<repo> --json headRefOid,isDraft,state` that the PR is open,
     draft, and at `<sha>`, and that `<sha>` equals the row's `branchTip` (the tested tip); on a mismatch write an `error`
     line naming `#<n> <sha>` and the mismatch, record nothing, leave the row `tested`. Add criteria for each of (a)
     and (b) with the `gh` stub; the "no `gh pr ready`/`gh pr merge`" criterion already covers the stub's other calls.

3. **Criteria, hotspot (item 16) - recording step (1) failure and the atomic write are untested - mechanical.**
   Scope 3 says a failure at step (1) writes an `issue:` and an `error` line naming `#<n> <sha>` and the step, and that the
   file is written to a temp file then `os.replace`d. The criteria test only a failing `graph.sh set` (step 2) and
   a failing `checkout.sh task` (step 3). A driver that writes `checkpoint.json` in place, or swallows a failed write,
   passes every listed criterion.
   - Fix: add a criterion: with `checkpoint.json`'s directory not writable (or `os.replace` forced to fail), after OPENED
     the file is byte-unchanged, an `issue:` line and an `error` line naming `#<n> <sha>` and step (1) are written, the
     row is still `tested`, and no `graph.sh set` or `checkout.sh task` call is logged.

4. **Criteria - the `respecThreshold` check on a suite rework is untested - mechanical.**
   Scope 2 routes `impl-defect` and `stale-test` through "ENG-152's cap and threshold checks", but the FAIL criterion tests
   only a bump past `reworkCap`.
   - Fix: add the case to that criterion: a suite `impl-defect` that would make the non-text, non-rebase Rework
     sections reach `respecThreshold` writes a `return` line and no Rework, and the row stays `tested`.

5. **Scope preamble - the handoff `<id>` rule contradicts ENG-152 Scope 13 and ENG-155 (item 17).**
   This ticket says every handoff line of stage 4 carries the row's task id, including `return` lines for the batch's
   suite and tech-lead. ENG-152 Scope 13 says a batch-level item (one line per batch return) uses `<first id>-<last id>`.
   ENG-155 (lines 36, 41, 193) keys its routing of "a batch line routed once, a batch tech-lead `return` routing only rows
   still ..." on that form, and still quotes "ENG-153 Scope 3: after a batch tech-lead `OPENED` whose `pr:` lines do not
   cover every row", a several-row case this ticket removed. The implementer of each ticket follows only its own text.
   - Fix: pick the rule once and make every statement agree: either (a) keep the row id here and edit ENG-152 Scope 13 to
     say a one-row batch's batch-level line uses the task id, and reword ENG-155's batch-line routing and the stale
     `OPENED` sentence; or (b) use `<id>-<id>` here for the suite and tech-lead `return` and `error` lines. The same
     statement of the rule must appear in `scripts/run-pass.py`'s header (it is in Scope).

## Checked, no gap

- Lint clean; 170 LOC is under the limit; diagram present; Open questions `none`; Decisions (g)-(j) agree with the body
  (the one-row restriction matches (i) and design Stage groups 4); On merge `none` is right; Risk `high` is right;
  Invariants named are right.
- The suite verdict keys (`sha:`, `fail:`, `environment:`) and the tech-lead `pr:` line match design Contracts and ENG-151's
  cross-field rules (`fail:` lines against `### <task id>` groups, one task per `fail:`). `batch-risk.sh` exits 0 or 2 and
  prints `tech-lead:` and `simplify:` as the ticket reads them; `ci-wait.sh <host/owner/repo> <pr>` matches. The `autoMerge`
  nested `maxMergeRisk` line matches `templates/REPO.md`. The suite's scratch name `suite-<first>-<last>` and tech-lead's
  `tech-lead-<first>-<last>` follow from the batch id.
- Suite routes match manage.md Batch gate step 3 (BLOCKER and environmental go to the manager through a `return` line;
  the row stays `tested`). Tech-lead's no-rerun is consistent with ENG-155 (an `error` line gets `issue:` and Needs you,
  no relaunch); manage.md Rules' rerun-once reaches the manager only through that handoff.
- Unverified assumptions cover the headless tech-lead, the `ci-wait.sh` foreground wait, and the suite's scratch
  resolving the branch.
- No new input at a trust boundary (item 12); no throwaway work (ENG-152's `tested, awaiting Batch gate` line is
  replaced by design and Scope 8 covers its tests).

## Notes

- The OPENED record when `checkpoint.json` has no `openPRs` key is unstated; state it is created, in the same layout.
- `--dry-run` (ENG-152 Scope 1) prints the plan for "the first stage group with work"; state whether stage 4 prints
  `plan: batch-gate ...` lines, so the implementer does not guess.
- With `autoMerge.maxMergeRisk: high` in this repo's `REPO.md`, every opened PR ends in an `auto-merge` handoff and exit
  10; the saving is the suite and tech-lead sessions only. Per the design; not blocking.
- ENG-155 should say a `return` line carrying `FAIL` and why `environmental` is the manager's rerun-once route.
