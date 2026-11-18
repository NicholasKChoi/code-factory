# ENG-096: Open-PR pass step 5 names a failed merge and a failed preparation

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 6 (one step reworded in commands/manage.md, one CHANGELOG bullet; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-091 implementer report (finding on commands/manage.md Open-PR pass step 5)

## Context

The Open-PR pass step 5 ("Not qualified") covers only a candidate that does not qualify. Auto-merge
also declines a candidate whose commit message preparation fails (class `merge-failed`, the PR keeps
its state) or whose merge fails (Failed merge, the PR is already ready for review and open), and Batch
gate step 5 names both. The pass's wording leaves a reader to infer that those two outcomes fall under
step 5 and that "keeps its current state" holds for them. For a failed merge it does not, since
`gh pr ready` already ran. This is a prose-only wording alignment; no script or behavior changes.

## Scope

- `commands/manage.md`, `### Open-PR pass`, step 5 (**Not qualified**): reword so it covers a
  candidate that does not qualify, and one whose commit message preparation or merge fails, worded
  like `## Batch gate` step 5 (**Auto-merge**) does for the same cases. The step keeps stating that a
  non-qualifying or preparation-failed candidate keeps its current state (a draft stays a draft), and
  must not claim that for a failed merge, whose PR is ready for review and open per Auto-merge
  (Failed merge). Read Auto-merge (Decline line, Failed merge, and the preparation-failure bullet)
  first so the step agrees with them.
- `CHANGELOG.md`, `## Unreleased`: add one bullet stating that the Open-PR pass names a failed merge
  and a failed commit message preparation as declines alongside a PR that does not qualify.
- Check the other statements of this pass (step 3, step 4, the opening paragraph about
  `maxMergeRisk` empty skipping steps 2 to 5) still agree with the reworded step; edit only if one
  contradicts it.

**Out of scope:** the `### Auto-merge` section (a later ticket edits it), Batch gate step 5, any
change to `scripts/`, and any behavior change in how a decline is logged, listed, or handed off.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Open-PR pass step 5 states that a candidate whose commit message preparation fails and one whose merge fails are handled there too, as Batch gate step 5 states it, and each is logged and listed per Auto-merge (Decline line).
- [ ] Step 5 does not say a failed-merge PR keeps its current state; it agrees with Auto-merge (Failed merge) that the PR is ready for review and open. A non-qualifying or preparation-failed draft is still said to stay a draft.
- [ ] Chore: no behavior changes. Only `commands/manage.md` Open-PR pass step 5 (and any statement in that pass found to contradict it) and `CHANGELOG.md` change; `git diff --stat` shows no other file, and the existing acceptance tests keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet for this change.
- [ ] No INVARIANTS.md regressions
- [ ] `bash -n` and `shellcheck -S warning` pass over the scripts (unchanged, run as the CLAUDE.md check) and `python3 -m unittest discover -s tests/acceptance` passes.

## Open questions

none
