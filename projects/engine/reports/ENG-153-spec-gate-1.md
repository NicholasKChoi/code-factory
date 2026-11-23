# ENG-153 spec gate 1

Verdict: NEEDS_SPEC

`ticket-lint.py --graph ... --spec` printed no errors or warnings. Read at `origin/main` (ENG-152 and
ENG-151 are drafts with no branch, so their tickets were read as the contract). No scratch checkout was made.

## Gaps

1. **Scope 2 (Suite, several rows) - the suite agent cannot resolve the SHA - the implementer would guess a workaround.**
   The driver builds a merge commit in its own `driver-batch` scratch and passes that SHA to the suite.
   `agents/suite.md` step 1 makes its own scratch with `checkout.sh scratch "$PROJECT_DIR" suite-<batch> <tip> <top branch>`.
   `checkout.sh scratch` resolves `<ref>` only as `origin/<x>`, a listed task branch, or a SHA reachable from a listed branch or
   origin. The merge commit is on none of them, so the suite returns BLOCKER for every multi-row batch.
   The design says only "Suite runs on the top SHA" (design/M4.md Stage groups 4); the merge scheme has no design source.
   Fix, pick one and state it:
   - (a) restrict the fast path to one `tested` row, with several rows handed off as `tested <why>`; or
   - (b) make the merge SHA resolvable (for example a local branch the suite scratch lists, which needs a `suite.md` change in
     ENG-150's territory and a design update).
   Under (b), criterion 2 must assert the suite session's recorded SHA resolves, not only that a merge happened.
   Under (a), drop criterion 2's suite half and the `driver-batch` text. Either way update design/M4.md Stage groups 4 in the
   same ticket (item 11).

2. **Criterion 1 - "tech-lead runs on `opus` for a `high` one" is unreachable.** `batch-risk.sh` prints `simplify: run` for any
   high member, and Scope 1 and criterion 3 hand a `high` row off, so a high row never reaches tech-lead. On the fast path
   `batch-risk.sh`'s `tech-lead:` line is always `sonnet`. Fix: drop the opus clause; assert instead that `REPO.md`
   `models: {tech-lead: haiku}` wins over the `batch-risk.sh` model (the stub's recorded `--model`), and that a `low` row also
   gets `sonnet`.

3. **Scope 2, 3 - launch inputs, model, report id, and handoff line fields are not stated.**
   - Suite prompt: `<first id>-<last id>`, the SHA, the top branch, and the batch's task ids with branches. The task ids are
     needed because the suite's `fail:` lines name them.
   - Suite model: Scope 2 gives none, while Scope 3 does for tech-lead. ENG-152 Scope 6 lists only agents with a table or a
     frontmatter model. Say suite uses its frontmatter model, with `REPO.md` `models` applied.
   - Report path: `next.sh report batch-<first id>-<last id> <agent>` for both (manage.md Files); ENG-152 Scope 5 only shows
     `<id>`.
   - Handoff line fields: design "Handoff file" is `<id> <agent> <report path> <verdict> <why>`.
     - Suite BLOCKER, `environmental`, and no-fixes lines, and tech-lead blocker lines, need the agent, path, and verdict word
       so the manager can route them "as if the agent had just returned". Scope 3 gives only "with the report path".
     - Suite BLOCKER and environmental are the manager's `blocked` and rerun-once routes (manage.md Batch gate 3). Say the
       handoff carries them so the manager applies those.
   - Fix: add these to Scope 2 and 3, and add suite and tech-lead to `LAUNCH_INPUTS` and the model table explicitly.

4. **Scope 4 - the `<host/owner/repo>` derivation is wrong.** It says "from the code repo's `origin` URL, as `code-repo.sh` and the
   manager derive it". `code-repo.sh` prints the code repo's path, not host/repo. The manager and common.md use `REPO.md`
   `host` and `repo` (`gh --repo <host>/<repo>`), and parsing an ssh or https origin URL is fragile.
   - **mechanical**: Scope 4 reads `<host>/<repo>` from `REPO.md` (`host`, `repo`), the same source the other `gh` calls use.
     Delete the origin-URL sentence.

5. **Scope 4 - only the lowest PR's CI is awaited.** manage.md Batch gate 4 awaits CI on each pushed head, walking up from the
   lowest. For two independent milestone rows the second PR's CI is never watched, and with `autoMerge.maxMergeRisk` unset
   nothing hands it to the babysitter.
   - Fix: run `ci-wait.sh` for each opened PR in ascending number order, stopping at the first non-zero exit, and write a
     `babysitter` handoff line for that PR and every opened PR after it. Add the criterion (the `gh` stub records which PR
     numbers were waited, in order).
   - Or state that the second PR is handed off for babysit, with a criterion.

6. **Acceptance criteria - risk `high` (item 16): Scope behavior with no failing test.** Each entry below is where a defect does
   the most damage (PRs are already open and a revert does not undo them, or a shared state file is rewritten) and no criterion
   names a test that fails when it breaks. Add one criterion or table row for each. All are Scope cases already stated, so this
   is **mechanical** (adding criteria):
   - Eligibility: a row with `pr` set but no `openPRs` entry; two different milestones; a `batch-risk.sh` non-zero exit. Each
     hands off with no launch. Criterion 3 lists only four cases, so dropping the `pr`-column check or the same-milestone check
     fails no test.
   - Order and partial recording after OPENED. Cover all four cases:
     - a batch row with no `pr:` line;
     - a `pr:` line with `update`;
     - a `pr:` line naming a task outside the batch;
     - `checkout.sh task` exiting non-zero or printing a tip other than `<sha>`.
     Each case's outcome: an `issue:` line and a handoff line, with the other rows still recorded. These are the paths after the
     irreversible PR open, and none is in the criteria.
   - `checkpoint.json` rewrite: every other key (`lastBaseSha`, `retro`, other `openPRs` entries and their fields) and the 2-space
     layout are unchanged byte for byte except the added entry.
   - Suite FAIL rows: `stale-test` writes a Rework; `spec-gap` sets `needs_spec`; a `fail:` for a task not in the batch, and a
     task with no fixes, hand off; a bump past `reworkCap` or to `respecThreshold` hands off with nothing written; rows not named
     stay `tested`. Criterion 4 covers only `impl-defect` and `environmental`.
   - Suite BLOCKER hands off every row; `environment: mismatch` on PASS writes an `issue:` and the stage continues.
   - Tech-lead `NEEDS_SPEC`, `NOT_LINEAR`, `EMPTY` take the same path as `NEEDS_HUMAN_REVIEW` (a table row each).
   - The scratch (if kept) is removed on every path: PASS, FAIL, conflict, exception.
   - `merge conflict` hands every row off (if multi-row stays).
   - Batch of two with `babysit` true: see gap 5.

7. **Scope 7 - existing tests.** ENG-152's `test_run_pass.py` cases that end with a `tested` row (APPROVE then acceptance PASS,
   the `low` row and Chore skips, the cap and threshold cases that reach `tested`, `--dry-run`, the usage-limit and exit-code
   cases) assert the `tested awaiting Batch gate` handoff line, exit 10, and no suite or tech-lead launch. With stage 4 in
   place they would launch an unstubbed suite and tech-lead (a missing report, a rerun, a handoff) and change `result`, `cost:`,
   and the `agent:` lines.
   - Scope names no rule for them, and the ticket does not say the ENG-152 tests are unaffected.
   - Fix: add a rule that existing `test_run_pass.py` cases keep their assertions by giving their `tested` rows a non-fast-path
     shape (a `tested` dependency, or a `high` row) or a stub suite and tech-lead report.
   - Add a criterion that the ENG-152 `tested awaiting Batch gate` assertion is replaced.
   - Name the rule, not today's test list. ENG-152 is a draft, so the exact tests cannot be listed here.

8. **Scope 3 - contradiction: "a non-zero exit ... writes an `issue:` line and a handoff line, and changes no row".**
   The same bullet sets the row `in_review` before that call, and manage.md's "changes no row state" means the earlier
   `in_review` and `openPRs` record stay.
   - **mechanical**: reword so it says the row stays `in_review` with its `pr` and `branchTip`, the recorded `openPRs` entry
     stays, and the failure only adds the `issue:` and handoff lines.

9. **Scope 2 - fixed scratch name `driver-batch`** (relevant only if multi-row stays). Every other batch scratch embeds the batch
   (`suite-<batch>`, `tech-lead-<batch>`), and `checkout.sh scratch` refuses another project's scratch at the same path, so
   two projects' drivers collide.
   - **mechanical**: name it `driver-<first id>-<last id>`.

## Checked, no gap

- Ticket lint clean; size 190 LOC is under the limit; the diagram is present; Open questions `none`; On merge `none` is right (no
  new command, harness or doc; the `run-pass.py` header and CHANGELOG are in Scope).
- Risk `high` is not understated (the driver opens PRs through tech-lead; Invariants "Merging stays gated" and "Rules agree
  across agents" are listed).
- Verdict keys (`fail:`, `pr:`, `sha:`, `environment:`, the `### <task id>` fix groups) match design/M4.md Contracts and the
  ENG-151 parser ticket. `graph.sh set` supports `pr=` and `branchTip=`.
- `checkout.sh scratch` syntax and `batch-risk.sh` arguments and lines match the ticket. `ci-wait.sh <host/owner/repo> <pr>`
  usage matches.
- Unverified assumptions list the headless tech-lead push and `ci-wait.sh` foreground. Add one for the suite agent resolving its
  SHA (gap 1) if multi-row stays.
- No new rule exceptions (item 17). The `environment: mismatch` "does not block" wording mirrors manage.md.
- Input validation (item 12): the `pr:` and `fail:` lines come through `verdict.py`, and `checkpoint.json` is stdlib `json`. No
  new boundary structure needs the schema library.

## Notes

- With `autoMerge.maxMergeRisk: high` set in this repo (REPO.md), every fast-path batch ends in an `auto-merge` handoff and exit
  10, so the driver never completes a pass alone for a PR-opening batch. This follows the design, but it limits the saving. Not
  blocking.
- ENG-152 Scope 9 writes a `tested awaiting Batch gate` handoff that this ticket removes. That is staged, not throwaway, but
  the ENG-152 implementer could leave Scope 9's last bullet as a single stub hook to keep the diff small.
- Usage-limit (ENG-152 Scope 11) mid-stage-4: the ticket is silent. State that no tech-lead launches after a limit stop from
  the suite and the rows go to the handoff.
- ci-wait runs in the foreground with no timeout in the ticket; a `gh pr checks --watch` that never settles blocks the pass
  and the lock. Consider a bounded wait with the same non-zero path (a `babysitter` handoff).
- design/M4.md Stage groups 4 ("Suite runs on the top SHA", "Green ends the gate") should match whatever gaps 1 and 5 settle
  on.
