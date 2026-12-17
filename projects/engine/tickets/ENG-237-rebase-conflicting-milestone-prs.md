# ENG-237: Rebase a milestone PR that fell behind or conflicts with the base

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: ~5 (scripts/rebase.sh fork-form graph-row check; the rest is prompt and doc prose plus test rows)
- **Depends on**: ENG-234, ENG-236, ENG-238
- **On merge**: none
- **Source**: BACKLOG.md (standalone bug) "Drive never rebases a conflicting milestone PR" (owner via session, 2026-12-15)

## Context

A milestone PR (#314, row ENG-228, milestone M5) went `DIRTY` against the base and was never brought up to date, so its CI never ran. The base-behind step logged "#314 exit 4 failed at main (... milestone=M5, not a standalone row; not a candidate)" and left it. Rebasing a lone PR that fell behind the base is the same operation for a milestone PR as for a standalone one, and the force push stays gated by the row being `in_review`.

### Cause

- `scripts/rebase.sh`, fork-form graph-row check (the block after the stack check that reads `graph.sh ... list branch milestone status`): `[[ $row_milestone == none ]] || stop base-mismatch 4 ...` refuses any row whose milestone is not `none`. That is the exit 4 the log shows.
- `commands/manage.md` Mode `run` step 0.5 "Behind PRs" and Mode `merge` reconcile (which reuses 0.5) select only rows with `milestone=none`; step 0.4's `UNKNOWN` rule and the Rebases base-behind caller bullet repeat the same restriction. The selection and the script agree, so a milestone PR is never even tried unless the manager ignores the pre-filter, as the incident shows.
- Not caught: `tests/acceptance/test_rebase.py` `ForkTest.test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed` pins the `milestone` case as a base mismatch, so the test encodes the defect.

Other sites with the same defect: every statement that base-behind rebasing covers only standalone or docs PRs (listed in Scope). The `rebase` agent's conflict and merge handling does not read the row's milestone and needs no logic change.

Docs: `docs/guide.md` (PR row of the file table, the `rebase` row of the agents table), `README.md` (the rebase script sentence)

## Scope

This ticket's base is after ENG-234, ENG-236, and ENG-238 integrate: read `commands/manage.md`, `docs/guide.md`, `README.md`, `scripts/allow.sh`, and `tests/acceptance/test_load_budget.py` as those tickets leave them (ENG-234 makes the open-PR pass and the `merge` retry cover milestone rows; ENG-236 adds a `merge.sh refresh` call to step 0.5 whose selection stays `milestone=none`; ENG-238 sets `MANAGE_LIMIT` with headroom above the file's size).

- `scripts/rebase.sh` fork-form graph-row check: accept a row of any milestone; keep requiring exactly one row for the branch and status `in_review`, and keep the `DIRTY`/`BEHIND` merge-state check and every stack-check rule (a milestone PR with a PR based on it, or whose base is not the base branch, is still a base mismatch, exit 4). Update the script header in both places that make the standalone-only claim: the opening sentence ("or one standalone open PR onto the base it fell behind") and the step 3 fork-form description of that check ("milestone `none`").
- `commands/manage.md`: edit every statement that limits base-behind rebasing to standalone or docs PRs or to `milestone=none` rows, to cover a milestone PR whose row is `in_review`. Sites found at `origin/main` (fix every one a search over the file finds at the task's base, including any a dependency adds): Mode `run` step 0.4's `UNKNOWN` rule (it holds `lastBaseSha` back only for an open PR "whose row is `milestone=none` and `in_review`"; a milestone PR reading `UNKNOWN` must hold it back too, so it is re-read and rebased on a later pass); Mode `run` step 0.5 Behind PRs selection; Mode `merge` reconcile step 1 (its restatement of the 0.5 selection); the Rebases opening paragraph ("a standalone or docs PR falls behind"); the Rebases base-behind caller bullet (the row refusal sentence "graph row is not `milestone` `none` and `in_review`"); the aborted-rework sentence at the end of Rebases ("A standalone or docs PR it aborted on a base-behind conflict"); the babysitting-step paragraph ("whose `milestone=none` row the open-PR pass re-checks"); Mode `next`'s `Otherwise: run` bullet ("rebases standalone PRs behind the base"); the item near the `(rebase)` rework text in Gate order ("by a base-behind conflict the rebase agent aborted on a standalone or docs PR"); and the context-check paragraph under Files that lists the routes of a Rebases step ("a standalone PR behind the base"). `awaiting_merge` rows stay unselected. ENG-236's `merge.sh refresh` selection in step 0.5 is not a base-behind rebase statement and keeps `milestone=none`. A milestone PR that is aborted on a conflict takes the same `(rebase)` rework path as a standalone PR.
- `manage.md` size: the edits leave `commands/manage.md` at or under `MANAGE_LIMIT` in `tests/acceptance/test_load_budget.py` as ENG-238 sets it. This ticket does not edit `MANAGE_LIMIT`; only a split or trim ticket changes it. Keep each edited statement short; when the file would exceed the limit, trim redundancy in the sentences this ticket edits instead of raising it.
- `agents/rebase.md` (description, the base-behind conflict and base-behind merge bullets), `docs/guide.md` (the PR row of the file table and the `rebase` row of the agents table), `README.md` (the rebase script sentence), `commands/init.md` (the `rebase.sh` permission sentence), `commands/upgrade.md` (the `--with-prs` sentence and the `rebase.sh` denial bullet), the header comments of `scripts/allow.sh` (the `rebase.sh` line) and `scripts/pass-context.sh` (the Rebases-step list naming "a standalone PR behind the base"): fix each statement that the base-behind rebase or merge covers only standalone or docs PRs. Also search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and the comments of `scripts/drive-loop.sh` for the same claim at the task's base and fix each hit. A permission statement ("a standalone PR that fell behind") describes what the script may push, so it must name milestone PRs too.
- Tests: `tests/acceptance/test_rebase.py` `ForkTest`: the `milestone` row of the refusal table becomes an accepted case (the PR is rebased and pushed); the other refusal rows keep their expectations. Every refusal case the table and the sibling `ForkTest` tests run for a `milestone=none` row also runs for a milestone row (e.g. `M1`): status `awaiting_merge`, merge state `CLEAN`, two graph rows for the branch, and an open PR stacked above; only the `no row` case, which has no milestone, is skipped for the milestone run. No `milestone != "none"` skip may remain, and a simplify pass must not drop these milestone cases. Each asserts exit 4, refs unchanged, and the same `base-mismatch <branch>:` cause as the `none` row. Any other test that pins milestone rows as refused gets the new expectation; tests of unrelated behavior keep their assertions.

**Out of scope:** the merge retry for milestone PRs (ENG-234); the `checks-failed` retry and the `merge.sh refresh` selection (ENG-236); `agents/babysitter.md`; a milestone PR that is the bottom of a stack with open PRs above it (it stays a base mismatch; rebasing a stack is the existing stack callers' job); any change to which rows the rebase agent resolves conflicts for beyond naming milestone PRs; selecting `awaiting_merge` rows.

## Diagrams

Changes a core control loop (reconcile's Behind PRs step). Read, act, record:

```mermaid
flowchart LR
  subgraph read
    R[batched gh pr list: open PR, DIRTY or BEHIND] --> S[graph row: any milestone, in_review]
    S --> D[behind: dedupe at current base tip]
    U[UNKNOWN on an in_review row of any milestone] --> K[lastBaseSha held back: re-read next pass]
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
- [ ] (respec 3) A milestone row whose status is not `in_review`, whose PR does not read `DIRTY` or `BEHIND`, whose branch has no row or more than one row, or whose PR has another open PR based on it pushes nothing and exits with a base mismatch, as the same cases do for a `milestone=none` row; each case is a test run for a milestone row, and a test fails if the status, merge-state, row-count, or stack check is skipped for milestone rows only.
- [ ] A conflicting milestone PR (exit 3) is reported by the script exactly as a standalone one is, so the manager's existing conflict path applies (test on the script's output and exit code).
- [ ] (respec 1) The edited `manage.md` (step 0.4's `UNKNOWN` rule, step 0.5, Mode `merge` step 1, and Rebases included), `agents/rebase.md`, `docs/guide.md`, `README.md`, `commands/init.md`, `commands/upgrade.md`, and the header comments of `scripts/rebase.sh`, `scripts/allow.sh`, and `scripts/pass-context.sh` state that base-behind rebasing (and the `UNKNOWN` hold-back that feeds it) covers a milestone PR whose row is `in_review`, and no statement in them says a milestone PR is never selected or is refused by it (review reads the doc, prompt, and comment paths; no match count).
- [ ] (respec 2) `tests/acceptance/test_load_budget.py` passes with `commands/manage.md` at or under `MANAGE_LIMIT`, and this ticket's diff does not change `MANAGE_LIMIT`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Underspecified: the `manage.md` site list missed step 0.4's `UNKNOWN` rule, the `rebase.sh` header scope missed its opening sentence, and the ticket set no order against ENG-236 and the M5 tickets that edit the same `manage.md`, `docs/guide.md`, and `MANAGE_LIMIT`.
- Changed: added step 0.4, the `rebase.sh` opening sentence, the second `commands/upgrade.md` site, and the `scripts/pass-context.sh` header to Scope and criterion 4; Depends on now orders this after ENG-236, the M5 tickets that edit those files, and ENG-233; the budget rule lowers `MANAGE_LIMIT` to the end-state size at this ticket's own base.
- No branch work exists yet.

## Re-spec 2 - 2026-12-16

- Underspecified: the budget rule assumed zero headroom (replace sentences, then lower `MANAGE_LIMIT` to the end-state size), and Depends on listed M5 tickets and ENG-233 only because they edit `manage.md` or `docs/guide.md`.
- Changed: applied the owner's headroom rule (stay at or under `MANAGE_LIMIT`, never edit it, Depends on ENG-238 which sets it); dropped the lowering rule and the spurious dependencies ENG-224 to ENG-228 and ENG-233, keeping ENG-234, ENG-236 (edits step 0.5), and ENG-238.
- No branch work exists yet.

## Re-spec 3 - 2026-12-17

- Underspecified: the tests Scope named only three milestone refusal cases and kept a `milestone != "none"` skip, so the two-rows and stacked-above checks could be skipped for milestone rows with no test failing.
- Changed: Tests scope and criterion 2 require every refusal case to run for a milestone row (only `no row` skipped) and forbid a simplify pass dropping them.
- Existing branch work stands; the tests need extending.
