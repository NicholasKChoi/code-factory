# ENG-032: Prune merged PRs from checkpoint.json openPRs

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 6 (prose in commands/manage.md, run step 0.2 Merges and the Recorded PR head paragraph; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Merged PRs keep their `checkpoint.json` `openPRs.<PR>` entry" (found by the ENG-011 implementer)

## Context

`commands/manage.md` Mode `run` step 0.4 says only "Update `checkpoint.json` (`lastBaseSha`, `openPRs`)". Nothing says
what happens to the `openPRs.<PR>` entry (`headSha`, `rerunTally`) of a merged PR, so the entry stays
after the PR is gone and `openPRs` grows with dead PRs. Nothing reads a merged PR's entry (babysit and
the Batch gate use only open PRs), so this is bookkeeping drift, not a wrong result. No code touches
`openPRs`: the manager, an LLM following `manage.md`, is the only writer.

A PR reaches `integrated` through run step 0.2 (**Merges**) on two paths:

- step 0.2 itself finds it merged through its batched `gh pr list` call, when the base tip moved past
  `lastBaseSha`;
- the factory merges it: the Auto-merge section (run step 5) says "reconcile the row per `run` step 0
  (Merges)" after each merge, and babysit mode merges on GREEN "if it qualifies under Auto-merge", so it
  follows the same reconcile.

With `autoMerge.maxMergeRisk` set, the second path is the main one. A rule placed only in step 0.4 never
runs for it: in the same pass step 0.4 has already run before step 5, and in the next pass the row is
already `integrated`, so step 0.2 does not find it merged again. The removal therefore belongs in step
0.2 Merges, next to "Merged → `integrated`", so every reconcile that cites Merges does it.

Step 0.2 has no handling for a PR closed without merging, so the rule covers merged PRs only.

Branch `eng-032-prune-merged-openprs` (tip fa21abd) already implements the step 0.4 version of this
rule; rework moves it to step 0.2 and fixes the wording below.

## Scope

This is a Chore: no behavior the owner sees changes, only what the manager records.

- `commands/manage.md`, Mode `run` step 0.2 (**Merges**): where a merged PR's row goes to
  `integrated`, state that its `openPRs` entry (with its `headSha` and `rerunTally`) is removed from
  `checkpoint.json`. (respec 2)
- `commands/manage.md`, Mode `run` step 0.4: it no longer owns the removal; it keeps its base wording
  (the branch's added removal sentence there is dropped). (respec 2)
- `commands/manage.md`, the Auto-merge section and babysit mode: they already reconcile per step 0
  (Merges) and inherit the removal; they need no change. Confirm no wording there contradicts it.
  (respec 2)
- `commands/manage.md`, the "Recorded PR head" paragraph: state that the fill-once rule applies to open
  PRs only and a merged PR's entry is never filled from `gh pr view`. The sentence must not claim a
  merged PR has no entry at a point where the rule has not removed it yet. Lines the change adds or
  rewraps match the paragraph's width (about 100 columns). (respec 2)
- The Batch gate, Rebases, and babysit `headSha`/`rerunTally` writes act only on open PRs and need no
  change. (respec 1)
- Grep `commands/`, `pipelines/`, `agents/`, `references/`, and `templates/` for other statements about
  what `openPRs` holds or when entries are written, and align any that the new rule makes untrue
  (found at the base: `pipelines/milestone.md` initial `{"openPRs": {}, ...}` needs no change;
  `migrations/006-pr-head-sha.md` is a historical migration and stays).
- `CHANGELOG.md`, `## Unreleased`: one entry. It names run step 0.2 (Merges) as where the removal
  happens and claims no more than the rule does; the branch's entry names step 0.4 and must be
  corrected. (respec 2)

**Out of scope:** PRs closed without merging (step 0.2 does not detect them; no new detection or
pruning for them) (respec 1); defining "tracked PRs" in step 0.2 or widening its `gh pr list` query
(respec 2); any script or migration (no field or file format changes: the key already exists and stays
optional); other `checkpoint.json` keys; the `lastBaseSha` early-exit logic; retiring graph rows.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 2) `commands/manage.md` run step 0.2 (Merges) says a merged PR's `openPRs` entry is removed when its row goes to `integrated`, and names `headSha` and `rerunTally` as what goes with it.
- [ ] (respec 2) Every path that marks a merged PR `integrated` reaches that rule: run step 0.2's own detection, the Auto-merge reconcile, and babysit's merge on GREEN, each through the step 0 (Merges) reference.
- [ ] (respec 2) `commands/manage.md` run step 0.4 states no removal rule of its own.
- [ ] (respec 2) `commands/manage.md` "Recorded PR head" says the fill-once rule applies to open PRs only and a merged PR's entry is never filled from `gh pr view`, without claiming a merged PR has no entry before step 0.2 removes it; the lines it adds or rewraps are no wider than the paragraph's other lines (about 100 columns).
- [ ] (respec 1) `commands/manage.md` adds no detection or handling of PRs closed without merging.
- [ ] Every other doc statement about when `openPRs` entries are written or kept agrees with the new rule; the `migrations/006-pr-head-sha.md` text is unchanged.
- [ ] (respec 2) `CHANGELOG.md` `## Unreleased` has one entry for the change, naming run step 0.2 (Merges) as where the entry is removed.
- [ ] The change touches only prose: `bash -n` and `shellcheck` surfaces and `commands.unit` and `commands.acceptance` results are unchanged, and no test assertion is edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: the rule said "merged or closed", but step 0.2 detects only merged PRs, so closed-unmerged pruning had no trigger.
- Changed: the rule is limited to merged PRs (owner decision); closed-unmerged PRs are out of scope; criterion 2 reworded to the no-refill rule; Batch gate, Rebases, and babysit passages named as unchanged.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-15

- Underspecified: the removal sat in step 0.4, which the Auto-merge and babysit merges never reach (they reconcile per step 0.2 Merges only), so most merged PRs kept their entry.
- Changed: the removal moves into step 0.2 Merges so every reconcile citing it inherits it; step 0.4 keeps its base wording; the Recorded PR head and CHANGELOG wording must match the new location, with lines wrapped to the paragraph's width.
- Branch `eng-032-prune-merged-openprs` (tip fa21abd) stands as the base for rework: its Recorded PR head no-refill rule and CHANGELOG entry stay in substance; the step 0.4 sentence moves to step 0.2 and the overclaiming wording is fixed.

## Rework 1 - 2026-11-15 (review)

Bounced by review at tip fa21abd (report reports/ENG-032-review-1.md): spec gap, re-specced (Re-spec 2) and spec-gate READY. No other gate had passed the task.

### Findings

- commands/manage.md run step 0.4 (spec gap): PRs merged by Auto-merge or babysit reconcile via step 0.2 only, so the prune never runs for them. The removal belongs in step 0.2 (Merges).
- CHANGELOG.md:5 (text): claims more than the change does; name step 0.2 (Merges), not 0.4.
- commands/manage.md:812 (text): "A merged PR has no entry" is untrue before step 0.2 removes it; use "Never fill it for a merged PR."
- commands/manage.md:812-813 (text): lines are 113 and 134 columns; wrap to the paragraph's ~100.

### Required fixes

- [ ] Move the `openPRs` entry removal (with `headSha` and `rerunTally`) from step 0.4 into step 0.2 (Merges), next to "Merged -> `integrated`"; restore step 0.4's original wording.
- [ ] Recorded PR head: replace "A merged PR has no entry" with "Never fill it for a merged PR"; keep lines within ~100 columns.
- [ ] CHANGELOG entry names step 0.2 (Merges) and claims no more than the rule does.
