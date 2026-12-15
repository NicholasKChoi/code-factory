# ENG-234: Retry Auto-merge for milestone PRs the Batch gate never judged

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: `gh pr view <pr> --json baseRefName` returns the PR's current base branch name, and reflects a `gh pr edit --base` (the Rebases retarget step, `scripts/pr.sh base`) made earlier in the same pass
- **LOC estimate**: ~45 (`scripts/next.py` `read_graph` candidate selection and module header; `scripts/merge.sh` `run` base check and usage header; the rest is prompt and doc prose plus test rows)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md (standalone bug) "Milestone PRs that miss the Batch gate Auto-merge ... are never reconsidered" (owner via session, 2026-12-15)

## Context

When a pass ends on the context cap right after tech-lead opens a milestone's PRs, Batch gate step 5 never judges them, and nothing revisits them: `scripts/next.py` `read_graph` collects merge candidates only from rows with milestone `none`, and the manager's open-PR pass names milestone rows "never candidates". Green, clean milestone PRs then sit unmerged under `maxMergeRisk: high` while their dependents stay blocked, and the drive ends drained saying they wait on a human merge. Milestone PRs stack, so widening the retry must keep a child PR (based on its parent's branch) from merging before its parent; today that rests only on manager prose.

### Cause

- `scripts/next.py` `read_graph`: the loop that fills `state.retry` tests `r[mi] == "none"`, so a milestone row never reaches `declines.fires` or the `unconsidered` check and the `merge` rule never fires for it.
- `commands/manage.md` Mode: `drive`, Open-PR pass: "Candidates are the graph rows with `milestone=none` ... Milestone rows are never candidates, so this pass never auto-merges a milestone PR." Mode `merge` step 3 reuses that pass's steps 2 to 5, and step 4 says "No Rebases step follows, since no PR stacks on a standalone or docs PR", which is false for a milestone PR.
- Not caught: `tests/acceptance/test_next.py` `MergePickTest.test_declines_that_cannot_change_on_a_retry_keep_the_base_pick` pins the milestone row as non-firing, and the model in `tests/acceptance/test_next_property.py` computes `firing` only for `ms == "none"`, so the tests encode the defect.
- Adjacent gap the fix must close: the Auto-merge `stack` condition ("every PR below it in the stack is merged") is judged only in prose, and `scripts/merge.sh` `run` merges whatever PR it is given, so a child whose base is still its parent's branch (a misjudged stack, or a Rebases retarget step that failed and "the run goes on") would merge into the parent's branch, which a revert on the base does not undo.

Other sites with the same defect: every statement that the retry or the open-PR pass covers only "standalone and docs" PRs (listed in Scope). `scripts/declines.py` and `scripts/checks-evidence.sh` take a PR number, not a milestone, and need no change. A search of `README.md`, `agents/`, `references/`, `commands/` other than `manage.md`, and the comments of `scripts/next.sh`, `scripts/drive-loop.sh`, and `scripts/run-pass.py` found no such statement; the base-behind statements in `agents/rebase.md` and `docs/guide.md` (the `PR` row of the state table, the rebase agent row) stay true. The tests that set `maxMergeRisk` besides the two above (`tests/acceptance/test_drive_loop.py`, `test_run_pass.py`, `test_required_checks*`) use `milestone=none` rows or no graph row.

Docs: `docs/guide.md` Fresh-session loop, `pipelines/retro.md` Intake

## Scope

- `scripts/next.py` `read_graph`: a candidate for the merge rule is any row, whatever its milestone, whose status is `in_review` or `awaiting_merge`, whose `pr` cell is a positive integer, and (respec 1) none of whose `dependsOn` ids (the cell split on commas and whitespace) names a graph row whose status is not `integrated`. A `dependsOn` id with no row in the graph (an archived row; `graph.sh archive` refuses a row a live row depends on) does not hold the candidate back; with no `dependsOn` column, no row is held back. A held-back row is simply not a candidate: it is never named on `why:`, so a child waits until a later pass after its parent turns `integrated`, and no two named candidates stack on each other (that is what makes the `why:` order safe). Decline and `unconsidered` handling, the `maxMergeRisk` gate, and the `why:` text are otherwise unchanged, in the plain and the `lean` form. The `ready`/`regate` selection is not changed. Update the module header's description of the candidates (it says "milestone `none`" in the paragraph on `merge`) to state the new set and the `dependsOn` rule.
- (respec 1) `scripts/merge.sh` `run`: before `gh pr ready`, read the PR's base branch from GitHub (`gh pr view <pr> --repo <repo> --json baseRefName`) and REPO.md `baseBranch` from the state dir that holds `<project-dir>` (`<project-dir>/../../REPO.md`, the location `next.py` reads REPO.md from; a column-0 `baseBranch:` frontmatter line, quotes and a ` #` comment dropped). When the base read fails, `baseBranch` is missing or empty, or the two differ, the script runs neither `gh pr ready` nor `gh pr merge`, prints the existing `declined #<pr> merge-failed: <detail>` line with a detail naming what failed (the PR's base and `baseBranch` when they differ), runs `merge-message.sh clean`, and exits 3, so every caller handles it as the Failed merge it already handles. Update the usage header's `run` paragraph (the steps it lists and the `<detail>` forms) to match. This guard covers every Auto-merge caller (Batch gate step 5, babysit GREEN, the open-PR pass, Mode `merge`).
- `tests/acceptance/test_merge.py` `MergeRunTest` (respec 1): its fake `gh` and its setup gain the base read and a REPO.md, so every existing case keeps its assertions with a base equal to `baseBranch`; new cases per the criteria below.
- `commands/manage.md`: edit every statement that limits the merge retry or the open-PR pass to standalone and docs PRs or to `milestone=none` rows, to cover milestone rows too. Sites found (base text quoted): Mode `next` step 2's merge bullet ("a standalone row (`milestone=none`) `in_review` or `awaiting_merge`"), Mode `merge`'s opening paragraph ("open standalone and docs PRs"), the drive paragraph after the Mode `drive` table (only the clause that says a declined PR "is retried by a `merge` pick" and the open-PR pass clause; its "reconciled by every `run` and `merge` pick" claim stays limited to standalone and docs PRs, since reconcile's Behind PRs stays `milestone=none`), Open-PR pass candidates ("Milestone rows are never candidates"), the pass's step 3 stack bullet ("a standalone or docs PR never stacks"), step 4 ("No Rebases step follows"), and Auto-merge's callers paragraph ("for open standalone and docs PRs"). For the `merge.sh` guard: Auto-merge's sentence listing the steps `merge.sh run` takes, and Decline line's `merge-failed` bullet ("its preparation, `gh pr ready`, or `gh pr merge` failed").
- (respec 1) `commands/manage.md`, the same pass, how a milestone candidate is judged and what follows its merge:
  - Open-PR pass step 3 considers candidates bottom-up (a candidate after every candidate its `dependsOn` names); the stack bullet reads the `stack` condition from the graph (every row the candidate's `dependsOn` names is `integrated`) and says `merge.sh run` refuses a PR not based on `baseBranch`.
  - Step 4: a merged candidate with open PRs above it runs Rebases, the Auto-merge caller (retarget step, `rebase.sh --merged`, and the rebase-agent launches that caller's exits name). The pass's "Launch no babysitter and run no gate" and Mode `merge` step 3's "launch no agent beyond what the Rebases base-behind caller launches" both allow exactly those rebase-agent launches. Tips are recorded as Rebases says. A child the rebase agent aborted follows Rebases' existing rule for an aborted stack child (to the human, or a `(rebase)` rework when the fix is a new commit on top of `origin/<branch>`), and a `(rebase)` rework set here waits for a later gate pass, as step 1's does.
  - A rebased child merges in the same pass only when it is itself a candidate of that pass, considered after its parent; its checks condition and pin then come from its own step 3 `checks-evidence.sh` call with its rebased head as the recorded head, never from the parent's evidence or the pre-rebase head. Auto-merge's exit 0 bullet ("wait on the next PR's checks before merging it; its pin is the `openPRs.<PR>.headSha` Rebases recorded") applies to Batch gate step 5; say that the open-PR pass and Mode `merge` use step 3's call instead. Mode `merge` never merges a child in that pass, since `next.py` never names a child whose parent is not `integrated`.
  - Mode `merge` reconcile 0.5 "Behind PRs" selection (`milestone=none` only) is NOT changed, nor are the Behind-PR statements of Mode `run` 0.4 and 0.5, Rebases' base-behind caller, Rework in place, and the Babysitting step's base-behind clause; they stay true under Out of scope.
- `commands/manage.md` byte budget (respec 1): the file is capped by `tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`, which is never raised and is lowered whenever the file shrinks (its comment). Open tickets that add prose to `manage.md` count on the headroom at the base, so this ticket's edits replace sentences and do not grow the file at all: its size after the change is at or under its size at the base. When it ends smaller, lower `MANAGE_LIMIT` to the new size in the same change. No open ticket edits `MANAGE_LIMIT` (ENG-233 keeps it unchanged), so the one-line edit is disjoint from theirs; if a merged sibling changed the file first, the rebase recomputes the constant from the rebased file's size.
- `docs/guide.md` and `pipelines/retro.md` (respec 1, sites found by search): `docs/guide.md` Fresh-session loop, the sentence "An open standalone or docs PR whose auto-merge decline a retry can change ... makes it print `pick: merge`" and the sentence "It stops when a milestone closes (retro), after merging the open standalone and docs PRs that qualify"; `pipelines/retro.md` Intake, "in a drive with open standalone or docs PRs, the pass first reconciles them and ... auto-merges those that qualify". Each becomes untrue for milestone PRs. No other file needs a doc edit (the search in Context found none); the base-behind statements stay as they are.
- Tests: `tests/acceptance/test_next.py` `MergePickTest` (the "milestone row" row of the non-firing table becomes a firing case; add milestone rows to the firing table; add the `dependsOn` rows of the criteria) and `tests/acceptance/test_next_property.py` (the model's `firing` expectation drops the `ms == "none"` restriction; its generated rows carry no `dependsOn`, so the hold-back rule needs no model change unless the implementer adds dependencies to the generator). Any other test that pins milestone rows as non-candidates gets the new expectation; tests of unrelated behavior keep their assertions. The search found no other such test (Context).

**Dependencies with open tickets** (respec 1): ENG-224, 225, 226, 227, 228, and 233 also edit `commands/manage.md` and `docs/guide.md`, both REPO.md `hubFiles`, so no `Depends on` is set for them (their conflicts are mechanical; the rebase agent resolves them), and none edits the sections listed above. None of them edits `scripts/next.py`, `scripts/merge.sh`, `pipelines/retro.md`, `tests/acceptance/test_next*.py`, `tests/acceptance/test_merge.py`, or `MANAGE_LIMIT`. A `Depends on` the other way would also stall them, since ENG-225 and ENG-228 are milestone PRs this bug strands. ENG-236 and ENG-237 depend on this ticket.

**Out of scope:** the Mode `merge` / open-PR-pass "Behind PRs" rebase of milestone PRs (ENG-237); the `checks-failed` decline retry (`scripts/declines.py`, ENG-236); `agents/babysitter.md` wording; any change to Auto-merge's qualification conditions beyond the `merge.sh` base guard; a new decline class (the guard's decline is `merge-failed`); the order of `RULES` (the `milestone record` rule still precedes `merge`).

## Diagrams

Changes a core control loop (the `next.py` pick rules) and the merge path. Read, act, record:

```mermaid
flowchart LR
  subgraph read
    G[TASK-GRAPH rows: any milestone, in_review or awaiting_merge, numeric pr] --> H{every dependsOn row in the graph integrated?}
    H -->|no| X[not a candidate this pass]
    H -->|yes| D[latest decline line + recorded headSha, or unconsidered]
    D --> M[maxMergeRisk set?]
  end
  subgraph act
    M -->|yes and fires| P[pick: merge, then: next pick]
    P --> A[Mode merge: Auto-merge each named PR]
    A --> B{merge.sh run: PR base == REPO.md baseBranch?}
    B -->|no or unreadable| F[declined merge-failed, exit 3, no ready, no merge]
    B -->|yes| R[gh pr ready, gh pr merge at pin]
  end
  subgraph record
    F --> L[decline line]
    R --> I[row integrated + openPRs removed + Rebases Auto-merge caller for PRs above]
  end
```

## Acceptance criteria

- [ ] A graph row of a named milestone (not `none`), `in_review` or `awaiting_merge`, with a numeric `pr`, no `dependsOn`, and no decline or `resolved:` line in any run log, makes `next.sh` print `pick: merge` with `why:` naming `#<pr> unconsidered` when `autoMerge.maxMergeRisk` is set; the same row with `maxMergeRisk` empty or absent does not. Regression test in `tests/acceptance/test_next.py`; it fails at the base, which prints a non-merge pick.
- [ ] A milestone row whose PR's latest decline is retryable (`checks-pending`, `merge-failed`, `stack`), or final (`risk`, `gate`, `stale-body`) at a head different from the recorded `openPRs.<PR>.headSha`, fires exactly as a `milestone=none` row does; a milestone row whose latest decline cannot change (final at the same head, `checks-failed`, `no-head`, resolved merged or closed) does not fire. A test fails if milestone rows are treated differently from standalone rows in either direction.
- [ ] The same milestone candidate also fires in the `lean` form, with `then:` the pick the state gives without the merge rule (`drained` or `run`).
- [ ] A milestone row with a non-integer `pr` cell, or with a status other than `in_review` or `awaiting_merge`, never fires.
- [ ] (respec 1) A candidate whose `dependsOn` names a row that is in the graph and not `integrated` (for example `in_review` with its own PR) is not named on `why:`, and with no other candidate the pick is not `merge`; the same child is named once that row is `integrated`; a `dependsOn` id with no graph row does not hold it back. With a parent and its child both open and the parent firing, `why:` names the parent and not the child. Tests in `MergePickTest`; a test fails if the `dependsOn` check is dropped (the child is named while its parent is open) or inverted.
- [ ] (respec 1) `merge.sh run` on a PR whose base (as `gh pr view` reports it) differs from REPO.md `baseBranch` exits 3 with a `declined #<pr> merge-failed:` line whose detail names both branches, makes no `gh pr ready` and no `gh pr merge` call, and leaves no merge-body file; the same holds when the base read fails and when REPO.md has no `baseBranch`. A PR based on `baseBranch` merges as before (every existing `MergeRunTest` case passes with its assertions unchanged). Regression test in `tests/acceptance/test_merge.py`; it fails at the base, which merges the PR.
- [ ] The property test's model agrees with `next.py` for milestone rows (a row set with only a milestone-`M1` PR row in `in_review` and `maxMergeRisk` high is expected to fire).
- [ ] (respec 1) The edited `commands/manage.md` states that the open-PR pass and the `merge` retry cover milestone PRs, that the open-PR pass considers candidates bottom-up and judges `stack` from `dependsOn`, that a merged candidate's PRs above it are rebased by the Auto-merge Rebases caller (with the rebase-agent launches that caller names allowed in that pass and in Mode `merge`, an aborted child handled per Rebases, and a `(rebase)` rework waiting for a gate pass), that a child merged in the same open-PR pass is judged and pinned by its own step 3 `checks-evidence.sh` call at its rebased head, and that `merge.sh run` refuses a PR not based on `baseBranch`. Review reads every site Scope lists in `manage.md`, `docs/guide.md`, and `pipelines/retro.md`, and no section of those files, `README.md`, `agents/`, `references/`, or the header comments of `scripts/next.py`, `scripts/next.sh`, `scripts/drive-loop.sh`, and `scripts/run-pass.py` says a milestone PR is never a merge candidate or that the retry covers only standalone or docs PRs (no match count). The reconcile and Behind-PR statements Scope keeps stay limited to `milestone=none`.
- [ ] (respec 1) `commands/manage.md` is no larger than at the base, and `tests/acceptance/test_load_budget.py` passes; when the file shrank, `MANAGE_LIMIT` equals its new size.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Underspecified: the `stack` condition that keeps a stacked milestone child from merging before its parent lived only in prose, with no tested guard and no candidate order; the Rebases caller's agent launches, abort handling, and the child's pin were left contradicting Mode `merge` step 3 and open-PR pass step 4; overlaps with ENG-224..228/233 on `manage.md`, `docs/guide.md`, and `MANAGE_LIMIT` were not resolved; the docs criterion did not name the searched sites.
- Changed: `next.py` holds back a candidate with an un-integrated `dependsOn` row; `merge.sh run` refuses a PR not based on `baseBranch` (new tests in `test_next.py` and `test_merge.py`); Scope states the open-PR pass order, the rebase-agent allowance, abort handling, and the child's own `checks-evidence.sh` pin; `manage.md` must not grow; doc sites are named and the search scope stated; dependencies are stated as hubFiles or disjoint.
- Branch work: none; the ticket has no branch.
