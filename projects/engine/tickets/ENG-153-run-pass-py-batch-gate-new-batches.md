# ENG-153: Add run-pass.py's Batch gate for new, non-stacked batches

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/run-pass.py`; the driver opens PRs only through the tech-lead agent, keeps them draft, and never un-drafts or merges; Auto-merge hands off); Rules agree across agents (the batch selection, suite and tech-lead routing, `openPRs.<n>.headSha` recording, and the "Record origin's tip" step must match `commands/manage.md` Batch gate and its Recorded PR head rule)
- **Unverified assumptions**: a headless tech-lead session pushes and opens draft PRs as it does as a subagent and reports each in its `pr:` lines (ENG-150); `ci-wait.sh` blocks in the foreground until a PR's checks settle (the tests stub `gh`)
- **LOC estimate**: 190 (`scripts/run-pass.py`: batch selection ~50, suite launch and routing ~40, tech-lead launch and `pr:` recording ~60, ci-wait and the record-origin step ~40; tests and CHANGELOG excluded)
- **Depends on**: ENG-152
- **On merge**: none
- **Source**: MILESTONES.md M4.1 (suite, tech-lead, CI wait); design/M4.md Behavior rules "Stage groups" 4, Contracts "Verdict block" (suite, tech-lead), Owner decisions default (d); plans/M4.md outline D

## Context

ENG-152 hands every `tested` row to the manager. Most batches in this repo are one standalone task, or a
few independent milestone tasks, with no open PR and no simplify step; for those the Batch gate is a
fixed sequence (suite, tech-lead, record PRs, wait on CI) that needs no judgment. This ticket adds that
sequence to `scripts/run-pass.py` as stage 4 and keeps handing off every other batch.

## Scope

All in `scripts/run-pass.py` (new in ENG-152; its header gains stage 4), `tests/acceptance/test_run_pass.py` (new in ENG-152), and
`CHANGELOG.md`. Stage 4 runs after stage 3 and before the End step, using ENG-152's launch layer, model
table, run log, handoff, and headline.

1. **Fast-path batch** (design stage 4): the `tested` rows form one group (all `milestone` `none`, or all
   one milestone), none has a PR (`pr` empty and no `openPRs` entry naming it), every `dependsOn` of each
   is `integrated`, and `batch-risk.sh <branch> <risk> ...` (rows in graph order) prints `simplify: none`.
   Any other `tested` set (two groups, a row with a PR, a dependency not `integrated`, `simplify: run`,
   a `batch-risk.sh` error) writes one handoff line per row of kind `state` (ENG-152 Scope 13), and runs nothing.
   ENG-152's `awaiting Batch gate` line goes.
2. **Suite**: `code-factory:suite` on the top SHA: with one row its `branchTip`; with several, a scratch
   checkout from `checkout.sh scratch <PROJECT_DIR> driver-batch origin/<baseBranch> <branches>` in which
   the driver merges each branch in graph order (`git merge --no-edit`; a conflict writes one `error` line for the batch, why
   `merge conflict`), the SHA of that merge commit. The scratch is removed at the end of the stage.
   - `PASS`: go on. An `environment: mismatch` key also writes an `issue:` line (it does not block).
   - `FAIL`: for each `fail:` line, `stale-test` and `impl-defect` write that task's Rework from the
     fixes under its `### <task id>` group (ENG-152 Scope 10, gate `suite`), set `rework`, and bump
     `reworkCount` under the same cap and threshold checks; `spec-gap` sets `needs_spec`;
     `environmental`, a task with no fixes, or a `fail:` naming a task not in the batch makes the
     driver write one `return` line for the batch (agent `suite`, the report, word `FAIL`) and route no
     `fail:` line itself. Rows not named by a `fail:` stay `tested`. No tech-lead.
   - `BLOCKER`: one `return` line for the batch.
3. **Tech-lead**: one launch with the batch as `<first id>-<last id>`, each task marked new with its
   branch and base `<baseBranch>`, and each member's risk; model from `batch-risk.sh`'s `tech-lead:` line,
   then `REPO.md` `models` (`tech-lead`).
   - `OPENED`: for each `pr: <id> <n> <sha> new` line, set `openPRs.<n>.headSha` to `<sha>` in
     `checkpoint.json` (keys kept as they are, the file rewritten with the same 2-space JSON layout), set the
     row `in_review pr=<n> branchTip=<sha>`, then run `checkout.sh task <PROJECT_DIR> <branch>` (manage.md
     "Record origin's tip"); a non-zero exit, or a printed tip other than `<sha>`, writes an `issue:` line
     and an `error` line for that row, and changes no row. A batch row with no `pr:` line, or a `pr:` line
     with `update` or a task not in the batch, makes one `return` line for the batch (agent `tech-lead`,
     word `OPENED`) after the rows that did open are recorded.
   - `NEEDS_HUMAN_REVIEW`, `NEEDS_SPEC`, `NOT_LINEAR`, `EMPTY`: every row stays `tested`; one `return` line
     for the batch with the report path (the manager routes blockers and owner questions).
4. **CI wait**: with `REPO.md` `babysit` true and at least one PR opened, run `ci-wait.sh <host/owner/repo>
   <lowest opened PR>` in the foreground (`<host/owner/repo>` from the code repo's `origin` URL, as
   `code-repo.sh` and the manager derive it). Exit 0 logs `ci <n>: green`. Any other exit writes a `ci` line
   for that PR's row: agent `babysitter`, report `-`, word the exit, why `#<n>`.
5. **Auto-merge**: with `REPO.md` `autoMerge.maxMergeRisk` set, each opened PR writes an `auto-merge` line,
   why `#<n>` (design: the manager's Auto-merge decides it).
6. **Headline**: an opened row shows as `<id> in_review #<n>`.
7. **Tests**: new cases in `tests/acceptance/test_run_pass.py` with ENG-152's `claude` stub (suite and
   tech-lead reports by table; the tech-lead stub pushes the branch to the fixture's bare origin) and a
   `gh` stub for `ci-wait.sh`.
8. **CHANGELOG.md** `## Unreleased`: one entry.

**Out of scope:** simplify and its proof check, update batches, stacked batches, base-only branches, the
Sync and re-check of open PRs, Rebases, the babysitter, Auto-merge, and the Stale PR body steps (all hand
off); the second suite run manage.md allows after a moved top task (no task moves in a new batch).

## Diagrams

```mermaid
flowchart TD
  T[tested rows] --> Q{one group, no PR, deps integrated, simplify none}
  Q -->|no| H[handoff each row]
  Q -->|yes| S[suite on top SHA]
  S -->|FAIL| RW[Rework / needs_spec / handoff per fail line]
  S -->|BLOCKER| H
  S -->|PASS| TL[tech-lead on batch-risk model]
  TL -->|other word| H
  TL -->|OPENED| R[openPRs headSha, rows in_review, checkout.sh task]
  R --> CI{babysit}
  CI -->|true| W[ci-wait.sh lowest PR]
  W -->|non-zero| H
  R & W --> AM{maxMergeRisk set}
  AM -->|yes| H
```

## Acceptance criteria

- [ ] One standalone `tested` row with no PR: suite PASS then tech-lead OPENED with `pr: <id> 301 <sha>
  new` leaves the row `in_review` with `pr` 301 and `branchTip` `<sha>`, `checkpoint.json`
  `openPRs.301.headSha` equal to `<sha>`, the task checkout's `origin/<branch>` at `<sha>`, and headline
  `<id> in_review #301`; tech-lead runs on `sonnet` for a `standard` row and `opus` for a `high` one.
- [ ] Two independent milestone rows run one suite on a merge of both branches and one tech-lead whose
  prompt names both tasks as new.
- [ ] Each of these hands every `tested` row off, launches no suite or tech-lead, and keeps the rows
  `tested`: a standalone row with a milestone row; a row whose PR is in `openPRs`; a row with a
  `tested` dependency; a `high` row (`simplify: run`).
- [ ] Suite FAIL with `fail: <id> impl-defect` and a `### <id>` fix group writes that row's Rework
  (gate `suite`) and sets `rework`; `fail: <id> environmental` hands off; no tech-lead runs.
- [ ] tech-lead `NEEDS_HUMAN_REVIEW` keeps every row `tested`, records no PR, and hands off each row with
  the report path.
- [ ] With `babysit` true, a `gh` stub whose checks pass logs `ci <n>: green`; one whose checks fail
  writes a `babysitter` handoff line and the run exits 10. With `autoMerge.maxMergeRisk` set, each
  opened PR gets an `auto-merge` handoff line.
- [ ] No stub call or script call in any case runs `gh pr ready` or `gh pr merge`.
- [ ] `python3 -m py_compile scripts/run-pass.py` and the acceptance suite pass.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
