# ENG-143: Rebase an open PR that fell behind the base through rebase.sh, not an implementer rework

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `gh pr list --json mergeStateStatus` returns GitHub's merge state per PR, and `DIRTY` there means merging the head into the base conflicts; a draft PR reports its merge state like any other PR rather than `DRAFT` (observed on this repo's open draft PRs on 2026-11-22: `CLEAN`), so an `in_review` draft can read `DIRTY`; GitHub reports `BEHIND` only for a PR whose head lacks the base tip under a branch rule that requires up-to-date branches (otherwise such a PR reads `CLEAN` or similar and merges as is); right after the base moves GitHub may report `UNKNOWN` for a PR until it recomputes, and a later read returns the computed state
- **LOC estimate**: 120 (scripts/rebase.sh argument form, fork qualification checks, step-3 checks, header; scripts/checkout.sh decide_reconcile and header; scripts/allow.sh header line; commands/manage.md reconcile, Rebases, Rework in place, Batch gate sync, Open-PR pass prose; README.md, docs/guide.md, commands/init.md, commands/upgrade.md sentences; business logic only, tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "A reworked task rebased onto main has no role that can force-push it" (owner via session, 2026-11-22); run logs `reports/run-20261122-0825.md`, `reports/run-20261122-0848.md`

## Context

An open standalone PR whose branch fell behind `baseBranch` (or conflicts with it) has no path to a force-with-lease push: the manager sent PRs #190 and #191 (ENG-128, ENG-129) through a `(rebase)` rework, the implementer rebased the branch locally and could not push, and tech-lead only plain-pushes, so the owner got a handoff (Q143). `rebase.sh` is the one engine path that force-pushes with lease, but it takes an explicit `<old-tip>` the manager has no command to compute, so for a PR based on `baseBranch` the manager did not call it (a call at 09:12 for #194 used a wrong shape and exited 4).

### Cause (from the RCA)

Three gaps combine; none is a permission rule. (1) `commands/manage.md` "Rebases" lists callers only for a moved branch under a stack (tech-lead update push, babysitter FIXED, Auto-merge); a standalone or docs PR that is behind or conflicts with `baseBranch` is in no caller list, so the manager improvised: the 08:25 run line reads `rework: ENG-128, ENG-129 (rebase, PR conflicts) -> rework`. (2) The `## Rework N (rebase)` kind in manage.md "Rework in place" is defined as caused by "rebasing onto a sibling", with the implementer doing the rebase; `agents/implementer.md` commits locally and `agents/tech-lead.md` step 3 never force-pushes, so a rewritten branch has no pusher ("Tech-lead is the only agent that pushes a task's rework commits"). (3) `scripts/rebase.sh` requires `<old-tip>` to equal the merge base of `origin/<parent>` and `origin/<lowest child>` (step 3, last bullet) but offers no way to say "use that merge base", so a manager calling it for `<parent>` = `baseBranch` must compute the tip itself; it has no listed command for that.

A fourth gap shows once the push works: after any `rebase.sh` push rewrites `origin/<branch>`, the task checkout still holds the pre-rebase commits. When the rebase changed context lines next to the task's hunks, `git cherry` in `scripts/checkout.sh` `decide_reconcile` lists them as local-only, and `guard_replay` stops the next `checkout.sh task` call with exit 4 even though the checkout holds no commit that was not on origin.

### Evidence

- `reports/ENG-128-implementer-10.md`: "local only, not pushed", tip f374c61 vs remote 3559149; `reports/ENG-129-implementer-11.md`: "Not pushed", rebase clean, no conflicts (so `rebase.sh` would have succeeded: nothing needed resolving).
- `reports/run-20261122-0848.md` at 08:47: "force-with-lease push of rebased eng-128/eng-129 denied by the auto-mode classifier; batch gate stopped (replay guard exit 4), both stay tested"; at 09:12 "#194 merge declined (conflict after #193); rebase.sh exit 4 (not stacked)"; at 09:43 ENG-130 hit the same ("origin PR #192 still at fecb52e: update push needs force-with-lease").
- `reports/drive-20261122-0824.md` pass 1 and 2 headlines; `reports/run-20261122-1243.md` 13:54 "Q143 -> A, owner pushed ENG-128/ENG-129 rebases".
- The log does not record which role issued the denied push; it was a raw force push, not a `rebase.sh` call. The `rebase.sh` allow rule exists (`scripts/allow.sh --with-prs`) and `rebase.sh` pushes through `push.sh` inside the script.

### Ruled out

- A tech-lead refusal: step 3's "never force-push" matches what happened (the rewritten branch never reached it; the step 1 sync stopped on the replay guard first).
- A missing allow rule for `rebase.sh`: the rule is written by `allow.sh --with-prs`; the denied call was a bare force push.
- A defect in `rebase.sh` itself: its tests cover the stack and `--merged` paths; the gap is a missing caller and a missing way to name the fork point.

Docs: `docs/guide.md` PR row (the `rebase.sh` / rebase agent description); `README.md` (the rebase script sentence)

## Scope

Component `scripts` (the decisions land in `scripts/rebase.sh` and `scripts/checkout.sh`; the manager prose calls them).

- `scripts/rebase.sh`: add a fork form for one PR based on `<parent>` with no PR below or above it. Its argument order is fixed: `rebase.sh <project-dir> <parent> fork --expect <tip> <child>`, exactly one child.
  - `fork` in the `<old-tip>` position is resolved after the script's own fetch, in step 3, to the merge base of `origin/<parent>` and `origin/<child>`; every existing step-3 check then runs on it unchanged (no merge base, or a branch that already contains `origin/<parent>`'s tip, is a base mismatch, exit 4, as today). A criss-cross history yields one of several merge bases; the existing checks and verify still hold on it, and no extra handling is added.
  - `--expect <tip>` is required with `fork` and accepted only with it: step 3 checks, before any push, that `origin/<child>` as step 1 fetched it is the commit `<tip>` names, else base mismatch (exit 4, nothing pushed). The caller passes the task checkout's branch tip after syncing it (Rebases, below), so a branch with local commits origin lacks (an unpushed rework or update) is refused here instead of being overwritten in the factory's view. The lease push stays on the step-1 tip.
  - (respec 2) Fork-form qualification, checked by the script before any push, each failure a base mismatch (exit 4, nothing pushed) whose line names the failed condition: the child's PR (from the step-2 `gh pr list`, which also reads `mergeStateStatus` in the fork form) reads `mergeStateStatus` `DIRTY` or `BEHIND`; and `<project-dir>/TASK-GRAPH.md` has exactly one row whose `branch` is `<child>`, with `milestone` `none` and `status` `in_review`. A graph the script cannot read is a failure (exit 1, nothing pushed). Read the graph through `scripts/graph.sh` (`list`) rather than a second parser. This is what keeps a force push off a PR a human is reviewing (`awaiting_merge`), a milestone PR, and a PR GitHub does not report as conflicting or behind; the manager's own selection (below) is a pre-filter only. The explicit and `--merged` forms do not run these checks.
  - Usage errors (exit 2, before any checkout or gh call): `fork` without `--expect`; `--expect` with a hex `<old-tip>`; `fork` with `--merged` in any position; `fork --expect <tip>` followed by other than exactly one child; and a malformed `<tip>` (same rule as `<old-tip>`).
  - Update the header (Usage, the `<old-tip>` description, steps 2 and 3, exit 2 and exit 4 lists) and the usage text to state the form.
- `scripts/checkout.sh` `decide_reconcile` (and the `task` reconcile description in the header): when the local branch tip equals the `origin/<branch>` the checkout held before this call's fetch (no commit made since the last fetch) and the fetched `origin/<branch>` has diverged from it, reset to the fetched `origin/<branch>` instead of going through `git cherry` and `guard_replay`. Every other case (a local commit above that tip, no previous origin tip, uncommitted changes) behaves as today. This is what lets a task checkout take a tip `rebase.sh` or the rebase agent pushed.
- `commands/manage.md`, `run` step 0 (Reconcile):
  - 0.2 Merges: the batched `gh pr list` read for the tracked PRs (the one that runs when the base tip moved) also reads `mergeStateStatus`.
  - A new sub-step after 0.4, **Behind PRs**, run only when that batched read ran this pass: for each PR it reports open with `mergeStateStatus` `DIRTY` or `BEHIND` whose row is `milestone=none` and `in_review`, call the Rebases base-behind caller. A PR whose babysitting started in this session and has not returned is skipped; that skip only removes a PR from the selection and never adds one. A PR the script could not rebase is tried again only after the base moves again.
  - (respec 2) `UNKNOWN` retry: when that read reports `UNKNOWN` for an open `milestone=none` `in_review` row's PR, 0.4 leaves `checkpoint.json` `lastBaseSha` at its previous value (it still updates `openPRs`), so the next pass sees the base as moved, makes the batched read again, and re-reads that PR's state. The other 0.2 and 0.3 work that re-runs then is idempotent (merged rows are already `integrated` and untracked). `lastBaseSha` has no other reader at the base.
  - Open-PR pass step 1 names the reconcile sub-steps it runs; include the new one.
- `commands/manage.md` Rebases:
  - The opening sentence and caller list: add the base-behind caller. `<parent>` is `baseBranch`, `<old tip>` is `fork`, the one child is the PR's branch.
  - (respec 2) `--expect` source: before the call, run `checkout.sh task` on the task (it creates the checkout when absent), with the pre-call record and own-commit check of `references/common.md` Checkouts when the checkout existed, so a tip a babysitter FIXED push left only on origin is taken in. A non-zero exit or a failed check logs an `issue:` line, lists the task under Needs you, and makes no `rebase.sh` call for it. Then read the tip in its own Bash call (`git -C <task checkout> rev-parse <branch>`) and write the printed SHA literally into the `rebase.sh` call: no command substitution inside an allow-listed call (manage.md Plugin script calls).
  - Its exits: record each pushed tip as `headSha` before anything else, as for every caller. On exit 0, run `checkout.sh task` on the task again with the pre-call record and own-commit check; a non-zero exit or a failed check logs an `issue:` line with the message and lists it under Needs you for that task only, and is not a human-stop on the PR. The row stays `in_review` with no `rework`, gate, or `reworkCount` change. On exit 1, 3, 4, or any other, put the script's output under Needs you (a handoff item in a drive pass). This caller launches no rebase agent on any exit (`agents/rebase.md` stays stack-only).
  - State that a clean base-behind rebase re-runs no gate: the PR's next Auto-merge consideration judges it at the new head under the unchanged conditions, so with `requireChecks` true its checks on the new head gate the merge.
  - "Aborted branches go to rework or the human": a branch with an open PR the rebase agent aborted goes to the human, or to a `(rebase)` rework only when the fix is a new commit on top of `origin/<branch>` (below).
- `commands/manage.md` Rework in place, the `(rebase)` kind: a branch with an open PR that only fell behind the base or a sibling goes through Rebases, never to an implementer. A `(rebase)` rework on a branch with an open PR is only a fix the implementer commits on top of `origin/<branch>` as it stands (a test the sibling's change made stale), which tech-lead's plain update push can carry; the implementer never rebases a branch with an open PR. A branch with no open PR may still be rebased in its rework, as today. Only `rebase.sh` and the rebase agent force-push.
- Every other statement that `rebase.sh` serves stacks only, or that the Rebases step routes only stack moves, is updated to name the base-behind caller. Found at the base (examples): manage.md's pass-context paragraph ("at a Rebases step (each routes a push, a babysitter FIXED, or a merge ...)"); `commands/init.md` and `commands/upgrade.md` ("force-pushes the open PRs of a stack", and upgrade.md's "without the `rebase.sh` rule the manager's stack rebase is denied"); `scripts/allow.sh` header (the `--with-prs` description of `rebase.sh` as rebasing "the open PR branches of a stack"); `README.md` ("a rebase script keeps PR stacks current"); `docs/guide.md` PR row. The implementer greps `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `scripts/` (headers and usage text), and `README.md` for these and lists each edit. Statements that stay true and need no edit: "Do not run the script when there are no children" (the fork form always has one), the third-`(rebase)`-rework cap, `agents/rebase.md`, and `agents/tech-lead.md` (its statements that the rebase script is the only force-pusher stay true).
- manage.md Batch gate step 1 Sync lists how `checkout.sh task` meets a moved origin; add the new reset case.
- `CHANGELOG.md` `## Unreleased`.
- Tests: every pre-existing `tests/acceptance/test_rebase.py` and `tests/acceptance/test_checkout.py` case keeps its assertions; a case whose setup turns out to rely on the old guard stop for an unchanged local tip is a test of the changed behavior and gets the new expected value, listed in the report.

**Out of scope:** resolving a conflict on a branch with an open PR by any agent (a conflicting base-behind PR goes to the human; see Open questions); changing tech-lead's plain push; changing the auto-mode classifier or `allow.sh` rules; stacked-PR and milestone-PR callers of the fork form; `awaiting_merge` rows (the human reviewer's PR is left as is); a `checkpoint.json` field for the `UNKNOWN` retry (the held `lastBaseSha` carries it).

## Diagrams

```mermaid
flowchart LR
  R[manager reconcile run step 0] -- "gh pr list mergeStateStatus DIRTY/BEHIND, in_review standalone row (pre-filter)" --> K[checkout.sh task: sync task checkout]
  K -- "branch tip, read in its own call" --> R
  R -- "UNKNOWN: lastBaseSha held, re-read next pass" --> C[(checkpoint.json)]
  R -- "fork --expect tip" --> S[rebase.sh fork form]
  G[(TASK-GRAPH.md row)] -- "milestone none, in_review" --> S
  S -- "gh pr list mergeStateStatus DIRTY/BEHIND, origin tip == expect" --> S
  S -- "force-with-lease push via push.sh" --> O[(origin branch)]
  S -- "pushed line: new tip" --> R
  R -- "headSha" --> C
  R -- "checkout.sh task: reset to new origin tip" --> T[task checkout]
  S -- "exit 1/3/4 output" --> N[Needs you / handoff]
```

## Acceptance criteria

- [ ] A regression test in `tests/acceptance/test_rebase.py`: a standalone PR branch built on an older `main` tip, with `main` since advanced, its PR reading `DIRTY` and its graph row `milestone` `none` and `in_review`, run through the fork form with `--expect` set to the branch's origin tip, exits 0, prints the `pushed` line, and origin's branch then holds exactly the branch's own commits on top of the new `main` tip; at the base this call is a usage error (exit 2), so the test fails there. (respec 2)
- [ ] (respec 2) A table test covers fork-form qualification: a graph row that is `awaiting_merge`, a row with a milestone, no graph row for the branch, and a PR reading `CLEAN`, `UNKNOWN`, or `DRAFT` each exit 4 with a base-mismatch line and leave origin's branch unchanged, while an otherwise identical `BEHIND` row is pushed; the test fails if any of the refused rows is pushed. Its mutation record includes the realistic wrong selections: accepting `awaiting_merge` as well as `in_review`, and skipping the `mergeStateStatus` check.
- [ ] A test covers `--expect`: when the expected tip is not `origin/<child>` as the script fetched it (a local commit origin lacks), the script exits 4 with a base-mismatch line and origin's branch is unchanged; the test fails if the expectation is not checked. (respec 1)
- [ ] A test covers the lease: when the branch moves on origin after the script's fetch, the fork form's push is rejected (exit 1) and the moved tip is not overwritten; a test fails if the push drops the lease.
- [ ] A test covers the fork form when the branch already contains `origin/<parent>`'s tip (nothing to rebase): exit 4 with a base-mismatch line, nothing pushed.
- [ ] A table test covers the usage errors: `fork` without `--expect`, `--expect` with a hex old tip, `fork` with `--merged` before and after `--expect`, `fork` with two children, and a malformed `--expect` tip each exit 2 with no gh call and no checkout made. (respec 2)
- [ ] A test covers a conflicting standalone PR with the fork form: exit 3, rebase aborted, nothing pushed, the scratch removed.
- [ ] The scratch checkout is removed on every exit of the fork form, as for the explicit form.
- [ ] A regression test in `tests/acceptance/test_checkout.py`: a task checkout whose branch tip equals the origin tip it last fetched, after origin's branch is force-pushed to a rebase whose commits are not patch-identical to the old ones (a base change next to the hunks), takes `checkout.sh task` to exit 0 with the branch at the new origin tip; at the base the same call exits 4 from the replay guard, so the test fails there. A test also shows that the same setup with one local commit above the old origin tip still stops at the guard with exit 4 and nothing moved. The mutation record includes the realistic wrong implementation "reset whenever the fetched origin diverged, ignoring the pre-fetch tip", which the local-commit case must fail. (respec 2)
- [ ] Every pre-existing `test_rebase.py` and `test_checkout.py` case keeps its assertions and passes, except one the implementer shows depends on the changed reset case, which is listed in the report with its new expected value. (respec 1)
- [ ] `commands/manage.md` states, consistently across its sections: the reconcile reads `mergeStateStatus` and calls the base-behind caller only for open `in_review` standalone or docs rows reading `DIRTY` or `BEHIND`, only when the batched read ran; a row reading `UNKNOWN` holds `lastBaseSha` so the next pass reads it again; Rebases lists that caller with its arguments (`baseBranch`, `fork`, the PR's branch), syncs the task checkout with `checkout.sh task` before the call and takes `--expect` from it in a separate call written literally, records each pushed tip as `headSha`, syncs the task checkout after exit 0, sends every non-zero exit to Needs you, and launches no rebase agent; the `(rebase)` rework kind says an open-PR branch that only fell behind goes through Rebases and is never rebased by the implementer; and the "aborted branches" line agrees with that kind. (respec 2)
- [ ] Every prose statement Scope lists in `commands/`, `scripts/`, `README.md`, and `docs/` (and any other the implementer finds there or in `agents/`, `pipelines/`, `references/`) that describes the rebase script or the Rebases step as serving stacks only names the base-behind caller after the change; the report lists each file and statement edited. (respec 2)
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: A base-behind PR that conflicts (fork-form exit 3) goes to you under Needs you, since no agent may push a rewritten branch with an open PR. Should the factory get a way to resolve it unattended? Options: (A) keep it with the owner, as this ticket does; (B) let the implementer resolve by merging `baseBranch` into the task branch (a merge commit, so tech-lead's plain update push carries it; the squash merge drops it); (C) give tech-lead or the rebase agent a force-with-lease push for a branch the implementer rebased. B or C is a separate ticket.

## Re-spec 1 - 2026-11-22

- Underspecified: the manager-side caller (no trigger source, the rebase agent handed `fork`, a conflict path that still had no pusher, an assumed checkout reset, a qualification check left in prose) and the list of stale stack-only statements.
- Changed: the trigger is reconcile's `mergeStateStatus` read when the base moved; `--expect` moves the "no unpushed local commit" check into `rebase.sh`; `checkout.sh` resets a checkout with no new commit onto a rewritten origin; non-zero exits go to Needs you with no agent; the `(rebase)` kind no longer rebases an open-PR branch; doc criteria state required content; the force-pusher choice is an owner question.
- No branch work exists yet.

## Re-spec 2 - 2026-11-22

- Underspecified: the `--expect` source for a task checkout behind origin after a babysitter fix, a PR read as `UNKNOWN` in the one pass that saw the base move, the force-push qualification (status, milestone, merge state) left in untested prose, the `allow.sh` header, and the usage-error form.
- Changed: Rebases syncs the task checkout with `checkout.sh task` first and passes its tip in a separate literal call; an `UNKNOWN` row holds `lastBaseSha` for a re-read next pass; `rebase.sh` fork form checks the graph row and `mergeStateStatus` itself, with a table test; `scripts/` joins the stale-statement grep; the fork argument order is fixed and the usage table gains the malformed tip and `--merged` placements; the checkout test's mutation record names the realistic wrong reset.
- No branch work exists yet.
