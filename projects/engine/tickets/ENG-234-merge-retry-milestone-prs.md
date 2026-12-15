# ENG-234: Retry Auto-merge for milestone PRs the Batch gate never judged

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: ~30 (scripts/next.py `read_graph` candidate selection and header; the rest of the change is prompt and doc prose plus test rows)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md (standalone bug) "Milestone PRs that miss the Batch gate Auto-merge ... are never reconsidered" (owner via session, 2026-12-15)

## Context

When a pass ends on the context cap right after tech-lead opens a milestone's PRs, Batch gate step 5 never judges them, and nothing revisits them: `scripts/next.py` `read_graph` collects merge candidates only from rows with milestone `none`, and the manager's open-PR pass names milestone rows "never candidates". Green, clean milestone PRs then sit unmerged under `maxMergeRisk: high` while their dependents stay blocked, and the drive ends drained saying they wait on a human merge.

### Cause

- `scripts/next.py` `read_graph`: the loop that fills `state.retry` tests `r[mi] == "none"`, so a milestone row never reaches `declines.fires` or the `unconsidered` check and the `merge` rule never fires for it.
- `commands/manage.md` Mode: `drive`, Open-PR pass: "Candidates are the graph rows with `milestone=none` ... Milestone rows are never candidates, so this pass never auto-merges a milestone PR." Mode `merge` step 3 reuses that pass's steps 2 to 5, and step 4 says "No Rebases step follows, since no PR stacks on a standalone or docs PR", which is false for a milestone PR.
- Not caught: `tests/acceptance/test_next.py` `MergePickTest.test_declines_that_cannot_change_on_a_retry_keep_the_base_pick` pins the milestone row as non-firing, and the model in `tests/acceptance/test_next_property.py` computes `firing` only for `ms == "none"`, so the tests encode the defect.

Other sites with the same defect: every statement that the retry or the open-PR pass covers only "standalone and docs" PRs (listed in Scope). `scripts/merge.sh`, `scripts/declines.py`, and `scripts/checks-evidence.sh` take a PR number, not a milestone, and need no change.

Docs: `docs/guide.md` Fresh-session loop (the drive paragraph on `pick: merge` and milestone close), `pipelines/retro.md`

## Scope

- `scripts/next.py` `read_graph`: a candidate for the merge rule is any row, whatever its milestone, whose status is `in_review` or `awaiting_merge` and whose `pr` cell is a positive integer. Decline and `unconsidered` handling, the `maxMergeRisk` gate, and the `why:` text are unchanged. This holds in the plain and the `lean` form (the merge launches no model agent). Update the module header's description of the candidates (it says "milestone `none`") and, where it lists the `then:` or lean behavior, keep it consistent. The `ready`/`regate` selection (standalone or low-risk rows) is not changed.
- `commands/manage.md`: edit every statement that limits the merge retry or the open-PR pass to standalone and docs PRs or to `milestone=none` rows, to cover milestone rows too. Sites found: `next` step 2's merge bullet ("a standalone row (`milestone=none`) `in_review` or `awaiting_merge`"), Mode `merge`'s opening paragraph, the retro-trigger paragraph ("open standalone and docs PRs are reconciled by every `run` and `merge` pick"), Open-PR pass candidates ("Milestone rows are never candidates"), the pass's step 3 stack bullet ("a standalone or docs PR never stacks"), step 4 ("No Rebases step follows"), and Auto-merge's callers paragraph. Judging a milestone candidate is unchanged: its `stack` condition (every PR below it merged) is read from the graph's `dependsOn` and the PRs' state, and when a candidate merges and PRs sit above it, the Auto-merge exit 0 Rebases caller runs. Mode `merge` reconcile 0.5 "Behind PRs" selection (`milestone=none` only) is NOT changed here. `manage.md` is under a byte budget (`tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`, never raised): the edits must not grow the file past it, so replace sentences rather than append, and lower the constant if the file shrinks.
- `docs/guide.md` and `pipelines/retro.md`: fix each statement that the retry, `pick: merge`, or the retro-time open-PR pass covers only standalone or docs PRs (examples: the drive paragraph in Fresh-session loop, the "stops when a milestone closes" sentence, `pipelines/retro.md` Intake). Also search `README.md`, `agents/`, `commands/`, `references/`, and the comments of `scripts/next.sh`, `scripts/drive-loop.sh`, and `scripts/run-pass.py` for the same claim and fix each hit.
- Tests: `tests/acceptance/test_next.py` `MergePickTest` (the "milestone row" row of the non-firing table becomes a firing case; add milestone rows to the firing table) and `tests/acceptance/test_next_property.py` (the model's `firing` expectation drops the `ms == "none"` restriction). Any other test that pins milestone rows as non-candidates gets the new expectation; tests of unrelated behavior keep their assertions.

**Out of scope:** the Mode `merge` / open-PR-pass "Behind PRs" rebase of milestone PRs (a later ticket); the `checks-failed` decline retry (`scripts/declines.py`); `agents/babysitter.md` wording; any change to Auto-merge's qualification conditions; the order of `RULES` (the `milestone record` rule still precedes `merge`).

## Diagrams

Changes a core control loop (the `next.py` pick rules). Read, act, record:

```mermaid
flowchart LR
  subgraph read
    G[TASK-GRAPH rows: any milestone, in_review or awaiting_merge, numeric pr] --> D[latest decline line + recorded headSha, or unconsidered]
    D --> M[maxMergeRisk set?]
  end
  subgraph act
    M -->|yes and fires| P[pick: merge, then: next pick]
    P --> A[Mode merge: Auto-merge each named PR bottom-up]
  end
  subgraph record
    A --> L[merge.sh decline line, or row integrated + openPRs removed + Rebases for PRs above]
  end
```

## Acceptance criteria

- [ ] A graph row of a named milestone (not `none`), `in_review` or `awaiting_merge`, with a numeric `pr` and no decline or `resolved:` line in any run log, makes `next.sh` print `pick: merge` with `why:` naming `#<pr> unconsidered` when `autoMerge.maxMergeRisk` is set; the same row with `maxMergeRisk` empty or absent does not. Regression test in `tests/acceptance/test_next.py`; it fails at the base, which prints a non-merge pick.
- [ ] A milestone row whose PR's latest decline is retryable (`checks-pending`, `merge-failed`, `stack`), or final (`risk`, `gate`, `stale-body`) at a head different from the recorded `openPRs.<PR>.headSha`, fires exactly as a `milestone=none` row does; a milestone row whose latest decline cannot change (final at the same head, `checks-failed`, `no-head`, resolved merged or closed) does not fire. A test fails if milestone rows are treated differently from standalone rows in either direction.
- [ ] The same milestone candidate also fires in the `lean` form, with `then:` the pick the state gives without the merge rule (`drained` or `run`).
- [ ] A milestone row with a non-integer `pr` cell, or with a status other than `in_review` or `awaiting_merge`, never fires.
- [ ] The property test's model agrees with `next.py` for milestone rows (a row set with only a milestone-`M1` PR row in `in_review` and `maxMergeRisk` high is expected to fire).
- [ ] The edited `manage.md`, `docs/guide.md`, and `pipelines/retro.md` state the open-PR pass and the `merge` retry cover milestone PRs, say a merged milestone PR's PRs above it are rebased (Auto-merge exit 0 caller), and no section of those docs says a milestone PR is never a candidate (review reads the doc paths; no match count).
- [ ] `tests/acceptance/test_load_budget.py` passes (`manage.md` at or under `MANAGE_LIMIT`).
- [ ] No INVARIANTS.md regressions

## Open questions

none
