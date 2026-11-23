# ENG-153 spec gate 2

Verdict: NEEDS_SPEC

`ticket-lint.py --graph ... --spec` printed no errors or warnings. Read at `origin/main`. ENG-152 and its siblings
are drafts with no branch, so their ticket files were read as the contract. No scratch checkout was made.

Gate 1's gaps are closed: the one-row restriction removes the unresolvable merge SHA and the multi-PR CI wait, the opus
case is gone, suite inputs and model are stated, `host/repo` comes from `REPO.md`, the CI wait is bounded, and ENG-152's
tests have a rule. The gaps below are new or were left open.

## Gaps

1. **Scope intro, Scope 3, criterion 1 - the batch id is wrong - mechanical.**
   The ticket says "the batch is `<id>`" and "`next.sh ... report batch-<id> <agent>`", and criterion 1 pins
   "`batch-<id>` ones". manage.md Files and Batch gate name a batch `<first id>-<last id>`, and a one-row batch
   repeats the id. This project's own reports are `batch-ENG-001-ENG-001-suite-1.md`. The suite scratch is
   `suite-<first id>-<last id>` and tech-lead's is `tech-lead-<first id>-<last id>` (agents/suite.md step 1).
   - Fix: the batch is `<id>-<id>` everywhere (report ids, the suite and tech-lead prompts' batch, the handoff `<id>`
     for batch-level `return` lines). Rewrite the criterion to "the report paths are the ones `next.sh report
     batch-<first id>-<last id> <agent>` prints".
   - Also state the handoff `<id>` field per kind. ENG-152 Scope 13 gives a task id for a row item and `<first>-<last>`
     for a batch return, and says nothing for `ci` and `auto-merge`. Pick one (the row id is natural, since the row is the
     batch) so ENG-155's reader and the test agree.

2. **Scope 1, criterion 3 - "an `openPRs` entry whose branch is its branch" cannot be evaluated.**
   `checkpoint.json` `openPRs` is keyed by PR number and holds `headSha` and `rerunTally` only (manage.md Recorded PR
   head, Babysit; this project's `checkpoint.json`). No entry carries a branch. Scope 3 also writes the new entry with
   no stated fields, so the implementer would guess whether to add a `branch` key. ENG-152 Scope 8 has the same phrase.
   - Fix: a row has a PR when its `pr` column is non-empty; the only other `openPRs` lookup is by the row's `pr` number.
     State the new entry as exactly `{"headSha": "<sha>"}` (no other key). Replace the criterion case "a row whose branch
     is in `openPRs`" with "a row with a `pr` value" (one case, not two). Tell ENG-152 to drop its "branch has an
     `openPRs` entry" clause too.

3. **Scope 3 and ENG-152 Scope 5/11 - a tech-lead session that errors, times out, goes unparsed, or hits the usage limit
   is rerun or ignored, with a PR possibly already open (item 16, hotspot).**
   ENG-152 Scope 5 reruns any error, missing report, or `Unparsed` result once, and a timeout counts as an error. A
   tech-lead that pushed and opened a draft PR before its session died, then runs again, opens or edits a second PR.
   A revert does not undo that. Scope 6 here covers a limit stop only from the suite; a limit stop or kill during
   tech-lead leaves a pushed branch and a draft PR with the row still `tested` and no `openPRs` entry, and the next
   pass sees a `tested` row with no PR and relaunches tech-lead.
   - Fix: tech-lead is never rerun by the driver. Any error, timeout, missing report, unparsed report, or limit stop of
     the tech-lead session writes one `error` handoff line (kind `error`, agent `tech-lead`, report path or `-`, why
     naming the case and saying a branch may be pushed and a draft PR open) and leaves the row `tested`. Say it as a
     launch-layer option (no rerun) in Scope so ENG-152's layer takes it. Add criteria: a tech-lead stub that exits
     non-zero, one that sleeps past `CODE_FACTORY_DRIVER_SESSION_TIMEOUT=2`, one writing no report, and one printing the
     usage-limit text each leave the stub called exactly once, the row `tested`, and one `error` line.

4. **Scope 3 OPENED path - order and atomicity after the irreversible PR open are tested only by end state (item 16,
   hotspot).**
   The criteria check the final row, `headSha`, and origin tip. None fails if the record is written in a different order,
   if the `checkpoint.json` write is torn by a crash, or if a failing `graph.sh set` after the PR is open leaves the PR
   recorded nowhere. ENG-152 Scope 14's driver-exception path writes a handoff for "work in flight" and does not name
   the PR.
   - Fix: state the order (the `openPRs` entry first, then the row, then `checkout.sh task`); require the file be
     written to a temp file in the same directory and renamed over `checkpoint.json`; and require that a failure of the
     row write (or of the checkpoint write) after `OPENED` writes an `error` handoff line whose why names `#<n>` and the
     `<sha>`. Add criteria: a fake `graph.sh` that fails the `in_review` set leaves `openPRs.<n>.headSha` recorded and
     writes that `error` line; a failing checkpoint write (a read-only `checkpoint.json` directory) writes the `error`
     line and leaves the file unchanged.

5. **Scope 2 FAIL routing - the Rework `Source:` line for a suite bounce is unspecified.**
   ENG-152 Scope 10 defines `passed tips` as review's tip (when acceptance-test bounced) plus the previous Source line's
   gates, and `bounced tip` as the bouncing gate's `tip:`. The suite has `sha:`, not `tip:`, and neither review's nor
   acceptance-test's passed tip is recoverable here: at `tested` the row's `branchTip` is acceptance-test's tests tip,
   not review's, and a `low` or Chore row skipped acceptance-test. The implementer would guess, and Stage 3 reads this
   line to choose delta or full runs after the rework.
   - Fix: pick one and state it. Suggested, because it needs no recovered tip and is safe: a suite bounce writes
     `passed tips: none` (review and acceptance-test rerun in full), `bounced tip:` the suite report's `sha:`. Add a
     criterion that asserts the written `Source:` line for an `impl-defect` suite FAIL.

6. **Scope 4 - the CI wait kill must leave no process (common.md Processes).**
   `ci-wait.sh` runs `gh pr checks --watch` as a child. Killing only the `ci-wait.sh` shell leaves `gh` running, holding
   the lock and the port-less watch. The timeout criterion asserts only the `ci` line.
   - Fix: Scope starts it in its own session or process group and kills the group; the timeout criterion also asserts
     the stub `gh`'s PID is gone after the run.

7. **Criteria wording - mechanical.**
   - Criterion 2 pins "suite otherwise runs on `haiku`". That is today's frontmatter value and goes stale. Rewrite to the
     model in `agents/suite.md` frontmatter. The `sonnet` for tech-lead comes from `batch-risk.sh`'s table; keep it,
     phrased as `batch-risk.sh`'s `tech-lead:` line.
   - Scope 1's `why` tokens (`batch of <n>`, `has PR`, `dependency <id>`, `simplify`, `batch-risk exit <n>`,
     `foreign task <x>`) have no design source. No criterion asserts them, so require only that the `why` names the
     failing condition and the first failing one wins; do not fix the strings.
   - Criterion 1 asserts a byte-identical 2-space `checkpoint.json`. State that the fixture's file is written in that
     layout (the fixture's `checkpoint.json` and this project's both use it), so the test can fail only for a rewrite
     bug.

## Checked, no gap

- Lint clean; 170 LOC is under the limit; diagram present; Open questions `none`; Decisions (g)-(j) agree with the body
  (the one-row restriction matches (i) and design Stage groups 4); On merge `none` is right.
- Risk `high` is right. Invariants "Merging stays gated" and "Rules agree across agents" are listed; no others have
  matching `Paths:`.
- Suite and tech-lead verdict keys (`sha:`, `fail:`, `environment:`, `pr:`, `### <task id>` groups) match design/M4.md
  Contracts and ENG-151. `batch-risk.sh` exits 0 or 2 only, so the "exits non-zero" case is the malformed-call branch;
  a stub still tests it. `ci-wait.sh <host/repo> <pr>` matches. The suite's `checkout.sh scratch ... <tip> <top branch>`
  resolves a listed task branch tip (the Unverified assumption lists it).
- `ci` and `auto-merge` line shapes match ENG-152 Scope 13 and ENG-155's validator rules.
- No new rule exceptions (item 17), no new trust-boundary structure (item 12), no throwaway work against open tickets
  (ENG-152's `tested, awaiting Batch gate` line is replaced by design; Scope 8 handles its tests).

## Notes

- ENG-155's ticket quotes "ENG-153 Scope 3: after a batch tech-lead `OPENED` whose `pr:` lines do not cover every row"
  (a several-row case). With one-row batches that case is gone; reword it on ENG-155 when convenient.
- With `autoMerge.maxMergeRisk: high` in this repo's `REPO.md`, every opened PR ends in an `auto-merge` handoff and exit
  10, so the saving is the suite and tech-lead sessions only. Per the design; not blocking.
- Criterion 4 case "`environmental` ... leaves the row `tested`" is the manager's rerun-once route; the `return` line
  carrying word `FAIL` and why `environmental` is enough for the manager. ENG-155 should say so.
