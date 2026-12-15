# ENG-237: Rebase a milestone PR that fell behind or conflicts with the base

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: ~5 (scripts/rebase.sh fork-form graph-row check; the rest is prompt and doc prose plus test rows)
- **Depends on**: ENG-234
- **On merge**: none
- **Source**: BACKLOG.md (standalone bug) "Drive never rebases a conflicting milestone PR" (owner via session, 2026-12-15)

## Context

A milestone PR (#314, row ENG-228, milestone M5) went `DIRTY` against the base and was never brought up to date, so its CI never ran. The base-behind step logged "#314 exit 4 failed at main (... milestone=M5, not a standalone row; not a candidate)" and left it. Rebasing a lone PR that fell behind the base is the same operation for a milestone PR as for a standalone one, and the force push stays gated by the row being `in_review`.

### Cause

- `scripts/rebase.sh`, fork-form graph-row check (the block after the stack check that reads `graph.sh ... list branch milestone status`): `[[ $row_milestone == none ]] || stop base-mismatch 4 ...` refuses any row whose milestone is not `none`. That is the exit 4 the log shows.
- `commands/manage.md` Mode `run` step 0.5 "Behind PRs" and Mode `merge` reconcile (which reuses 0.5) select only rows with `milestone=none`; the Rebases base-behind caller bullet repeats "graph row is not `milestone` `none` and `in_review`". The selection and the script agree, so a milestone PR is never even tried unless the manager ignores the pre-filter, as the incident shows.
- Not caught: `tests/acceptance/test_rebase.py` `ForkTest.test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed` pins the `milestone` case as a base mismatch, so the test encodes the defect.

Other sites with the same defect: every statement that base-behind rebasing covers only standalone or docs PRs (listed in Scope). The `rebase` agent's conflict and merge handling does not read the row's milestone and needs no logic change.

Docs: `docs/guide.md` (PR row of the file table, the `rebase` row of the agents table), `README.md` (the rebase script sentence)

## Scope

- `scripts/rebase.sh` fork-form graph-row check: accept a row of any milestone; keep requiring exactly one row for the branch and status `in_review`, and keep the `DIRTY`/`BEHIND` merge-state check and every stack-check rule (a milestone PR with a PR based on it, or whose base is not the base branch, is still a base mismatch, exit 4). Update the script header's description of that check (it says "milestone `none`").
- `commands/manage.md`: edit every statement that limits base-behind rebasing to standalone or docs PRs or to `milestone=none` rows, to cover a milestone PR whose row is `in_review`. Sites found (examples; fix every one the search over the file finds): Mode `run` step 0.5 selection, Mode `merge` reconcile step 1 (its restatement of the 0.5 selection), the Rebases opening paragraph ("a standalone or docs PR falls behind"), the Rebases base-behind caller bullet (the row refusal sentence), the aborted-rework sentence at the end of Rebases ("A standalone or docs PR it aborted on a base-behind conflict"), the babysitting-step paragraph ("whose `milestone=none` row the open-PR pass re-checks"), `run` step 0.2's reconcile summary ("rebases standalone PRs behind the base"), the item near the `(rebase)` rework text in Gate order ("by a base-behind conflict the rebase agent aborted on a standalone or docs PR"), and the exit-handling paragraph near the first reconcile mention ("a standalone PR behind the base"). `awaiting_merge` rows stay unselected. A milestone PR that is aborted on a conflict takes the same `(rebase)` rework path as a standalone PR. `manage.md` is under a byte budget (`tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`, never raised): replace sentences rather than append, and lower the constant if the file shrinks.
- `agents/rebase.md` (description, the base-behind conflict and base-behind merge bullets), `docs/guide.md` (the PR and `rebase` rows), `README.md`, `commands/init.md`, `commands/upgrade.md`, and the header comments of `scripts/allow.sh`: fix each statement that the base-behind rebase or merge covers only standalone or docs PRs. Also search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and the comments of `scripts/pass-context.sh` and `scripts/drive-loop.sh` for the same claim and fix each hit. A permission statement ("a standalone PR that fell behind") describes what the script may push, so it must name milestone PRs too.
- Tests: `tests/acceptance/test_rebase.py` `ForkTest`: the `milestone` row of the refusal table becomes an accepted case (the PR is rebased and pushed); the other refusal rows keep their expectations. Add a case that a milestone row whose status is `awaiting_merge`, whose merge state is `CLEAN`, or whose PR has another open PR based on it still pushes nothing. Any other test that pins milestone rows as refused gets the new expectation; tests of unrelated behavior keep their assertions.

**Out of scope:** the merge retry for milestone PRs (ENG-234); the `checks-failed` retry; `agents/babysitter.md`; a milestone PR that is the bottom of a stack with open PRs above it (it stays a base mismatch; rebasing a stack is the existing stack callers' job); any change to which rows the rebase agent resolves conflicts for beyond naming milestone PRs; selecting `awaiting_merge` rows.

## Diagrams

Changes a core control loop (reconcile's Behind PRs step). Read, act, record:

```mermaid
flowchart LR
  subgraph read
    R[batched gh pr list: open PR, DIRTY or BEHIND] --> S[graph row: any milestone, in_review]
    S --> D[behind: dedupe at current base tip]
  end
  subgraph act
    D --> F[rebase.sh fork form: re-checks row, merge state, stack shape]
    F -->|exit 0| P[force-push with lease]
    F -->|exit 3 or merge form| A[rebase agent: resolve mechanical conflict or abort]
  end
  subgraph record
    P --> L[behind: line with result, headSha recorded]
    A --> L
    A -->|aborted| W[row to rework, rebase rework]
  end
```

## Acceptance criteria

- [ ] `scripts/rebase.sh` in the fork form pushes a PR whose graph row has a named milestone (not `none`) and status `in_review` when its PR reads `DIRTY` or `BEHIND` and the stack check passes: the branch lands on the new base tip with its own commits kept. Regression test in `tests/acceptance/test_rebase.py` `ForkTest`; it fails at the base, which exits 4 with a base mismatch naming the milestone.
- [ ] A milestone row whose status is not `in_review`, whose PR does not read `DIRTY` or `BEHIND`, whose branch has no row or more than one row, or whose PR has another open PR based on it pushes nothing and exits with a base mismatch, as the same cases do for a `milestone=none` row; a test fails if the milestone row is treated differently from a standalone row in either direction.
- [ ] A conflicting milestone PR (exit 3) is reported by the script exactly as a standalone one is, so the manager's existing conflict path applies (test on the script's output and exit code).
- [ ] The edited `manage.md`, `agents/rebase.md`, `docs/guide.md`, `README.md`, `commands/init.md`, `commands/upgrade.md`, and `scripts/allow.sh` header state that base-behind rebasing covers a milestone PR whose row is `in_review`, and no statement in them says a milestone PR is never selected or is refused by it (review reads the doc and prompt paths; no match count).
- [ ] `tests/acceptance/test_load_budget.py` passes (`manage.md` at or under `MANAGE_LIMIT`).
- [ ] No INVARIANTS.md regressions

## Open questions

none
