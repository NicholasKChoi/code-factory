# ENG-044: Cover the stacked sync where both origin branches moved and carry local-only commits

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths: agents/**, commands/**, pipelines/**, references/**); Merging stays gated (Paths: scripts/**, commands/manage.md)
- **Unverified assumptions**: `git rebase --onto <lower> <fork point> <upper>` (default merge backend) drops a replayed upper commit whose change is already on `<lower>` ("patch contents already upstream"), both when its patch-id equals the lower commit's and when only its context lines differ; `git rebase --onto` exits non-zero on a conflicting copy and `git rebase --abort` puts the upper branch back at its pre-rebase tip (all three observed with git 2.43.0 in a read-only prototype of the Scope test at the base; the new test exercises them on the git the factory runs)
- **LOC estimate**: 40 (commands/manage.md Batch gate step 2: a few sentences; the rest is tests; no script logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG item "Stacked case uncovered by ENG-036", found by ENG-036 re-spec 2

## Context

Batch gate step 1 (`commands/manage.md`) syncs each `tested` stacked task bottom-up with `scripts/checkout.sh task`, which replays a task's local-only commits onto a moved `origin/<branch>` (`decide_reconcile`, `guard_replay`, `replay`). When the upper task checkout holds a copy of the lower checkout's unpushed rework commit (for example cherry-picked after `checkout.sh fetch` of the lower branch), that copy is one of the upper's local-only commits, and the upper replay carries it. Step 2 (Simplify) then rebases the upper with `git rebase --onto <lower> <fork point> <upper>`.

Step 1's own-commit check does not catch a copy that differs from the lower's commit: it compares each task's own-commit list only with that same task's pre-call list, never across tasks. A copy taken onto the upper's own changes near the hunk has a different patch-id from the start and keeps it through both syncs, and a lower rework amended after the upper copied it changes the lower's pre-call list before the sync records it. Both pass step 1 and reach step 2.

A read-only prototype at the base (git 2.43.0) built this stack (both origin branches moved, both syncs printing `updated`, the copy in the upper's `git cherry` `+` list) and ran step 2's rebase sequence: a patch-identical copy and a copy whose context lines differ are both dropped as "patch contents already upstream", leaving only the upper's own commit above the lower; a copy whose change differs from the amended lower commit on the same lines makes the rebase exit non-zero. Step 2 has no rule for that conflict today: it names a stop only for a non-zero `checkout.sh fetch`. A copy that differs from the lower commit but touches other lines applies cleanly and is a real change the upper carries; this ticket does not try to detect it.

## Scope

- `tests/acceptance/test_checkout.py`, next to `SimplifyRebaseUpTest` (or in it), using the existing `CheckoutCase` helpers (`origin_clone`, `push_from`, `task`, `fetch`, `p`, `head`, `ok`; examples): add a stacked case with three sub-cases (a table or `subTest`, following the file's style). Construction, which passes `guard_replay` in both checkouts: push a lower and an upper task branch (upper based on lower) to origin; create both task checkouts with `checkout.sh task`; commit a rework in the lower checkout; in the upper checkout, `checkout.sh fetch` the lower branch and cherry-pick that rework, so the copy is local-only in the upper and above its previously fetched origin tip; then move both origin branches (a new commit on the lower, the upper rebased onto it and force-pushed, as a rebase cascade does). Sub-cases:
  - **identical**: the copy's patch-id equals the lower rework's.
  - **context**: the upper's own commit changes lines next to the rework's hunk, so the copy's patch-id differs while its change is the same.
  - **conflict**: after the copy is taken, the lower checkout amends its rework to change the same lines differently.
  The test first asserts the data the case depends on: the copy is in the upper's `git cherry` `+` list against its origin tip, the copy's patch-id equals (identical) or differs from (context, conflict) the lower rework's, both syncs (`checkout.sh task` bottom-up) exit 0 printing `updated`, and each checkout's own-commit list (patch-ids of `origin/<branch>..<branch>`, as Batch gate step 1 defines it) is the same after its sync as before, so the case is one step 1 lets through. Then it runs step 2's sequence (`git merge-base <lower> <upper>` in the upper checkout for the fork point, `checkout.sh fetch` of the lower branch, `git rebase --onto`) and asserts the outcome per the criteria.
- `commands/manage.md` Batch gate step 2 (Simplify): add to the brief what simplify does when `git rebase --onto` exits non-zero: run `git -C <upper checkout> rebase --abort`, confirm the upper branch is back at its pre-rebase tip, simplify no further branch, and report the upper branch and the commit that did not apply. Add the manager's handling, matching the existing stop for a non-zero `checkout.sh fetch` in step 2: the batch stops, its tasks stay `tested`, nothing is pushed, and the cause goes under Needs you (filed on the board when `questionBoard` is true). Optionally one clause stating that the rebase drops a copy of a lower commit whose change is already on the lower branch; wording is the implementer's.
- `CHANGELOG.md`: add an entry under `## Unreleased`.
- Check the other statements of the simplify rebase and of `rebase --onto` for agreement with the new rule: `agents/rebase.md` (its `git rebase --onto` step) and the rest of `commands/manage.md` (step 4's re-check, Rebases), plus a grep of `commands/`, `agents/`, `pipelines/`, and `references/`; change any that contradicts it.

This Chore adds no new outcome for a working stack: a rebase conflict in step 2 already leaves nothing pushable, and the change only names the stop. No script, state format, or `REPO.md` field changes, so no migration. If the test shows the sync or `checkout.sh` itself misbehaving (not only the simplify rebase), report it as an out-of-scope finding instead of changing `scripts/checkout.sh` here.

**Out of scope:** changing `scripts/checkout.sh`; a step 2 check that tells a differing copy that applies cleanly from an upper's own change; the Step 4 re-check message and the own-commit check for agents' own `checkout.sh task` calls (other backlog items).

## Diagrams

Crosses components: the manager's Batch gate steps read and move the task checkouts through `checkout.sh`.

```mermaid
flowchart LR
  O[origin lower + upper, both moved] -->|fetch, replay local-only commits| S[step 1 sync: checkout.sh task, bottom-up]
  S -->|upper holds a copy of the lower rework| R[step 2: checkout.sh fetch lower, rebase --onto lower fork upper]
  R -->|copy's change already on lower: dropped| OK[upper above lower = own commits only]
  R -->|copy conflicts: rebase --abort| STOP[batch stops, tasks stay tested, nothing pushed, Needs you]
```

## Acceptance criteria

- [ ] (respec 1) A test in `tests/acceptance/test_checkout.py` builds the stack Scope describes and, before step 2, asserts that the upper's copy of the lower rework is in its `git cherry` `+` list, that both syncs exit 0 printing `updated`, and that each checkout's own-commit list is unchanged by its sync.
- [ ] (respec 1) In the identical and context sub-cases (the test asserts the copy's patch-id equals, respectively differs from, the lower rework's), after step 2's rebase sequence `<lower>..<upper>` in the upper checkout lists only the upper's own commits, with no copy of the lower rework; the test fails if the copy survives the rebase.
- [ ] (respec 1) In the conflict sub-case, `git rebase --onto` exits non-zero, and after `git rebase --abort` the upper branch is at its pre-rebase tip with no rebase in progress.
- [ ] (respec 1) `commands/manage.md` Batch gate step 2 tells simplify, on a non-zero `git rebase --onto`, to abort the rebase, leave the upper branch at its pre-rebase tip, simplify no further branch, and report the branch and the commit that did not apply; and it states that the batch then stops with its tasks `tested`, nothing pushed, and the cause under Needs you.
- [ ] (respec 1) `agents/rebase.md` and every other statement of the simplify rebase in `commands/`, `agents/`, `pipelines/`, and `references/` agree with the step 2 rule.
- [ ] A `CHANGELOG.md` entry under `## Unreleased` describes the step 2 stop and the new test.
- [ ] No script changes: `scripts/checkout.sh` is untouched, and existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the ticket claimed a differing-patch-id copy survives the rebase (git drops it when its change is already on the lower branch; only a conflicting copy fails), gave the step 2 check no operational rule or conflict handling, left the second case's outcome to the implementer, and gave no construction that passes `guard_replay`.
- Changed: Context explains why step 1 lets these copies through; the test has three sub-cases (identical, context, conflict) with a stated construction, data-precondition asserts, and fixed outcomes; step 2 gains an abort-and-stop rule for a conflicting rebase instead of an "own commits only" check; AC 5 names `agents/rebase.md`.
- No branch work exists yet.

## Rework 1 - 2026-11-15 (review)

Findings: tests/acceptance/test_checkout.py:1293-1296: the conflict test's "back at the pre-rebase tip" check reads only `refs/heads/eng-2`, which a conflicted `git rebase --onto` never moves, so it passes with or without `rebase --abort` (or with `--quit`). Details in reports/ENG-044-review-1.md. Tip reviewed: ead008d4ed2c3b553c909d55ce6227d7a2685b8c.

### Required fixes
- [ ] In `test_conflicting_copy_..._abort_restores_the_tip`: before the abort assert `self.head(up) != pre`; after the abort assert `self.head(up) == pre` and `git symbolic-ref HEAD` is `refs/heads/eng-2`; keep the `rebase-merge` check. Verify by mutation that `rebase --quit` in place of `--abort` fails the test.
- [ ] (non-blocking) manage.md:845 "confirm the upper branch is back at its pre-rebase tip": reword to check HEAD (the branch ref never moves in a conflicted rebase).
