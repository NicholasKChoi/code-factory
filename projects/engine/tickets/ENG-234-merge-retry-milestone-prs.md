# ENG-234: Retry Auto-merge for milestone PRs the Batch gate never judged

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: `gh pr view <pr> --json baseRefName` returns the PR's current base branch name, and reflects a `gh pr edit --base` (the Rebases retarget step, `scripts/pr.sh base`) made earlier in the same pass
- **LOC estimate**: ~60 (`scripts/next.py`: one candidate helper shared by `read_graph` and a new `candidates` subcommand, argument check, usage and module header; `scripts/merge.sh` `run` base check and usage header; the rest is prompt and doc prose plus test rows)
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

**Choice for stacked PRs** (respec 2): no PR merges in the same pass as a PR below it. A pass decides its candidates once, before any merge, from tested code (`next.py`), and a candidate is only a row whose every `dependsOn` row is already `integrated`. A child freed by a merge in this pass is not a candidate of this pass and waits for the next one, where its own step 3 `checks-evidence.sh` call judges it at its rebased head like any other PR. So no child is judged in the pass that rebased it, and there is no same-pass evidence or pin for a child to get wrong. The other option (a script that prints the pin with the evidence for a same-pass child) was not taken: it adds a mode and tests to cover a path this rule removes.

- `scripts/next.py` (respec 2: one shared helper): a single function decides the merge candidates, and both the `merge` rule in `read_graph` and the new `candidates` subcommand call it. A candidate is any row, whatever its milestone, whose status is `in_review` or `awaiting_merge`, whose `pr` cell is a positive integer, and (respec 1) none of whose `dependsOn` ids (the cell split on commas and whitespace) names a graph row whose status is not `integrated`. A `dependsOn` id with no row in the graph (an archived row; `graph.sh archive` refuses a row a live row depends on) does not hold the candidate back. With no `dependsOn` column, no row is held back. A held-back row is not a candidate: it is never named on `why:`, so no two named candidates stack on each other. Decline and `unconsidered` handling, the `maxMergeRisk` gate, and the `why:` text are otherwise unchanged, in the plain and the `lean` form. The `ready`/`regate` selection is not changed.
- (respec 2) `scripts/next.py` `candidates` subcommand: `next.sh <PROJECT_DIR> candidates` prints each candidate's PR as `#<pr>`, one per line in graph row order, and nothing when there is none. It reads only TASK-GRAPH.md: no run log, decline line, checkpoint, REPO.md, or `maxMergeRisk`, so a candidate whose latest decline cannot change is still printed (the open-PR pass considers it, as today). Exit 0; exit 1 with stderr and empty stdout on the graph error the pick form already exits 1 for (a row whose cell count differs from its header's); exit 2 with stderr and empty stdout on an extra argument (`check_args`). The existing allow rule `Bash(bash $scripts/next.sh *)` already covers the call. Update `USAGE`, the module header's usage lines, and the header's description of the merge candidates (it says "milestone `none`" in the paragraph on `merge`) to state the new set, the `dependsOn` rule, and the subcommand.
- (respec 1) `scripts/merge.sh` `run`: before `gh pr ready`, read the PR's base branch from GitHub (`gh pr view <pr> --repo <repo> --json baseRefName`) and REPO.md `baseBranch` from the state dir that holds `<project-dir>` (`<project-dir>/../../REPO.md`, the location `next.py` reads REPO.md from; a column-0 `baseBranch:` frontmatter line, quotes and a ` #` comment dropped). When the base read fails, `baseBranch` is missing or empty, or the two differ, the script runs neither `gh pr ready` nor `gh pr merge`, prints the existing `declined #<pr> merge-failed: <detail>` line with a detail naming what failed (the PR's base and `baseBranch` when they differ), runs `merge-message.sh clean`, and exits 3, so every caller handles it as the Failed merge it already handles. Update the usage header's `run` paragraph (the steps it lists and the `<detail>` forms) to match. This guard covers every Auto-merge caller (Batch gate step 5, babysit GREEN, the open-PR pass, Mode `merge`).
- `tests/acceptance/test_merge.py` `MergeRunTest` (respec 1): its fake `gh` and its setup gain the base read and a REPO.md, so every existing case keeps its assertions with a base equal to `baseBranch`; new cases per the criteria below.
- `commands/manage.md`: edit every statement that limits the merge retry or the open-PR pass to standalone and docs PRs or to `milestone=none` rows, to cover milestone rows too. Sites found (base text quoted): Mode `next` step 2's merge bullet ("a standalone row (`milestone=none`) `in_review` or `awaiting_merge`"), Mode `merge`'s opening paragraph ("open standalone and docs PRs"), the drive paragraph after the Mode `drive` table (only the clause that says a declined PR "is retried by a `merge` pick" and the open-PR pass clause; its "reconciled by every `run` and `merge` pick" claim stays limited to standalone and docs PRs, since reconcile's Behind PRs stays `milestone=none`), Open-PR pass candidates ("Milestone rows are never candidates"), the pass's step 3 stack bullet ("a standalone or docs PR never stacks"), step 4 ("No Rebases step follows"), and Auto-merge's callers paragraph ("for open standalone and docs PRs"). For the `merge.sh` guard: Auto-merge's sentence listing the steps `merge.sh run` takes, and Decline line's `merge-failed` bullet ("its preparation, `gh pr ready`, or `gh pr merge` failed").
- (respec 2) `commands/manage.md`, the same pass, which candidates it takes and what follows a merge:
  - The open-PR pass's candidates are the PRs `next.sh "$PROJECT_DIR" candidates` prints, read once per pass right after the reconcile the pass follows and before any merge of the pass: after its own step 1, or after Mode `merge` step 1 for a pass that goes through Mode `merge` (Mode `merge` step 1 makes the call, and the open-PR pass reached through `then: continue` uses that list). A child whose parent merges later in the same pass is therefore not a candidate of that pass. This replaces the "Candidates are the graph rows with `milestone=none` ..." sentences. The step 3 stack bullet says the `stack` condition holds for every candidate on that list (each `dependsOn` row is `integrated`) and that `merge.sh run` refuses a PR not based on `baseBranch`.
  - Step 4: a merged candidate with open PRs above it runs Rebases, the Auto-merge caller (retarget step, `rebase.sh --merged`, and the rebase-agent launches that caller's exits name). The pass's "Launch no babysitter and run no gate" and Mode `merge` step 3's "launch no agent beyond what the Rebases base-behind caller launches" both allow exactly those rebase-agent launches. Tips are recorded as Rebases says. A child the rebase agent aborted follows Rebases' existing rule for an aborted stack child (to the human, or a `(rebase)` rework when the fix is a new commit on top of `origin/<branch>`), and a `(rebase)` rework set here waits for a later gate pass, as step 1's does. The rebased PR above is not waited on, judged, or merged in this pass; a later pass's candidate list includes it once its parent is `integrated`. Auto-merge's exit 0 bullet ("wait on the next PR's checks before merging it; its pin is the `openPRs.<PR>.headSha` Rebases recorded") must say that this wait and merge does not happen in the open-PR pass or Mode `merge`. The Babysitting step's sentence that the Auto-merge caller makes no `babysit-start.sh` call "since its exit 0 bullet already waits on the next PR's checks" must stay true for these two callers too (they make no call, and the child waits for a later pass).
  - Mode `merge` never merges a child in the pass that merged its parent: `next.py` names on `why:` only candidates, computed before any merge.
  - Mode `merge` reconcile 0.5 "Behind PRs" selection (`milestone=none` only) is NOT changed, nor are the Behind-PR statements of Mode `run` 0.4 and 0.5, Rebases' base-behind caller, Rework in place, and the Babysitting step's base-behind clause; they stay true under Out of scope.
- `commands/manage.md` byte budget (respec 1): the file is capped by `tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`, which is never raised and is lowered whenever the file shrinks (its comment). Open tickets that add prose to `manage.md` count on the headroom at the base, so this ticket's edits replace sentences and do not grow the file at all: its size after the change is at or under its size at the base. When it ends smaller, lower `MANAGE_LIMIT` to the new size in the same change. No open ticket edits `MANAGE_LIMIT` (ENG-233 keeps it unchanged), so the one-line edit is disjoint from theirs; if a merged sibling changed the file first, the rebase recomputes the constant from the rebased file's size.
- `docs/guide.md` and `pipelines/retro.md` (respec 1, sites found by search): `docs/guide.md` Fresh-session loop, the sentence "An open standalone or docs PR whose auto-merge decline a retry can change ... makes it print `pick: merge`" and the sentence "It stops when a milestone closes (retro), after merging the open standalone and docs PRs that qualify"; `pipelines/retro.md` Intake, "in a drive with open standalone or docs PRs, the pass first reconciles them and ... auto-merges those that qualify". Each becomes untrue for milestone PRs. No other file needs a doc edit (the search in Context found none; no doc outside `next.py` lists `next.sh`'s subcommands); the base-behind statements stay as they are.
- Tests: `tests/acceptance/test_next.py` `MergePickTest` (the "milestone row" row of the non-firing table becomes a firing case; add milestone rows to the firing table; add the `dependsOn` rows of the criteria), new cases for `candidates` (respec 2), and `NextTest.test_usage_errors_exit_2_with_empty_stdout` gains the `candidates` extra-argument row (respec 2). `tests/acceptance/test_next_property.py`: the model's `firing` expectation drops the `ms == "none"` restriction; its generated rows carry no `dependsOn`, so the hold-back rule needs no model change unless the implementer adds dependencies to the generator. Any other test that pins milestone rows as non-candidates gets the new expectation; tests of unrelated behavior keep their assertions. The search found no other such test (Context).

**Dependencies with open tickets** (respec 1): ENG-224, 225, 226, 227, 228, and 233 also edit `commands/manage.md` and `docs/guide.md`, both REPO.md `hubFiles`, so no `Depends on` is set for them (their conflicts are mechanical; the rebase agent resolves them), and none edits the sections listed above. None of them edits `scripts/next.py`, `scripts/merge.sh`, `pipelines/retro.md`, `tests/acceptance/test_next*.py`, `tests/acceptance/test_merge.py`, or `MANAGE_LIMIT`. A `Depends on` the other way would also stall them, since ENG-225 and ENG-228 are milestone PRs this bug strands. ENG-236 and ENG-237 depend on this ticket.

**Out of scope:** merging a stacked child in the pass that merged its parent (respec 2; it waits for the next pass); the Mode `merge` / open-PR-pass "Behind PRs" rebase of milestone PRs (ENG-237); the `checks-failed` decline retry (`scripts/declines.py`, ENG-236); `agents/babysitter.md` wording; any change to Auto-merge's qualification conditions beyond the `merge.sh` base guard; a new decline class (the guard's decline is `merge-failed`); the order of `RULES` (the `milestone record` rule still precedes `merge`).

## Diagrams

Changes a core control loop (the `next.py` pick rules and the open-PR pass) and the merge path. Read, act, record:

```mermaid
flowchart LR
  subgraph read
    G[TASK-GRAPH rows: any milestone, in_review or awaiting_merge, numeric pr] --> H{every dependsOn row in the graph integrated?}
    H -->|no| X[not a candidate this pass; waits for a later pass]
    H -->|yes| C[candidate: next.sh candidates list, read once before any merge]
    C --> D[latest decline line + recorded headSha, or unconsidered]
    D --> M[maxMergeRisk set?]
  end
  subgraph act
    M -->|yes and fires| P[pick: merge, then: next pick]
    P --> A[Mode merge / open-PR pass: Auto-merge each candidate, own checks-evidence call]
    A --> B{merge.sh run: PR base == REPO.md baseBranch?}
    B -->|no or unreadable| F[declined merge-failed, exit 3, no ready, no merge]
    B -->|yes| R[gh pr ready, gh pr merge at pin]
  end
  subgraph record
    F --> L[decline line]
    R --> I[row integrated + openPRs removed]
    I --> RB[Rebases Auto-merge caller retargets and rebases PRs above; they are not merged this pass]
  end
```

## Acceptance criteria

- [ ] A graph row of a named milestone (not `none`), `in_review` or `awaiting_merge`, with a numeric `pr`, no `dependsOn`, and no decline or `resolved:` line in any run log, makes `next.sh` print `pick: merge` with `why:` naming `#<pr> unconsidered` when `autoMerge.maxMergeRisk` is set; the same row with `maxMergeRisk` empty or absent does not. Regression test in `tests/acceptance/test_next.py`; it fails at the base, which prints a non-merge pick.
- [ ] A milestone row whose PR's latest decline is retryable (`checks-pending`, `merge-failed`, `stack`), or final (`risk`, `gate`, `stale-body`) at a head different from the recorded `openPRs.<PR>.headSha`, fires exactly as a `milestone=none` row does; a milestone row whose latest decline cannot change (final at the same head, `checks-failed`, `no-head`, resolved merged or closed) does not fire. A test fails if milestone rows are treated differently from standalone rows in either direction.
- [ ] The same milestone candidate also fires in the `lean` form, with `then:` the pick the state gives without the merge rule (`drained` or `run`).
- [ ] A milestone row with a non-integer `pr` cell, or with a status other than `in_review` or `awaiting_merge`, never fires.
- [ ] (respec 1) A candidate whose `dependsOn` names a row that is in the graph and not `integrated` (for example `in_review` with its own PR) is not named on `why:`, and with no other candidate the pick is not `merge`; the same child is named once that row is `integrated`; a `dependsOn` id with no graph row does not hold it back. With a parent and its child both open and the parent firing, `why:` names the parent and not the child. Tests in `MergePickTest`; a test fails if the `dependsOn` check is dropped (the child is named while its parent is open) or inverted.
- [ ] (respec 2) `next.sh <PROJECT_DIR> candidates` prints `#<pr>` for each `in_review` or `awaiting_merge` row with a positive-integer `pr`, of a named milestone and of milestone `none`, including one whose latest decline cannot change and with `maxMergeRisk` empty; it does not print a row held back by a `dependsOn` row that is in the graph and not `integrated`, prints that row once the parent row is `integrated`, does not let a `dependsOn` id with no graph row hold a row back, and prints nothing with exit 0 when no row qualifies. An extra argument exits 2 with empty stdout, and a graph row with the wrong cell count exits 1 with empty stdout. Tests in `tests/acceptance/test_next.py`; they fail at the base, which has no `candidates` subcommand, and a test fails if the subcommand drops the `dependsOn` check or the milestone rows.
- [ ] (respec 2) On the same state, every PR the `merge` rule names on `why:` is printed by `candidates`. A test in `test_next.py` or `test_next_property.py` over states with milestone rows, `dependsOn` parents both open and `integrated`, and mixed statuses fails if the merge rule and `candidates` select from different row sets.
- [ ] (respec 1) `merge.sh run` on a PR whose base (as `gh pr view` reports it) differs from REPO.md `baseBranch` exits 3 with a `declined #<pr> merge-failed:` line whose detail names both branches, makes no `gh pr ready` and no `gh pr merge` call, and leaves no merge-body file; the same holds when the base read fails and when REPO.md has no `baseBranch`. A PR based on `baseBranch` merges as before (every existing `MergeRunTest` case passes with its assertions unchanged). Regression test in `tests/acceptance/test_merge.py`; it fails at the base, which merges the PR.
- [ ] The property test's model agrees with `next.py` for milestone rows (a row set with only a milestone-`M1` PR row in `in_review` and `maxMergeRisk` high is expected to fire).
- [ ] (respec 2) The edited `commands/manage.md` states: the open-PR pass and the `merge` retry cover milestone PRs; the open-PR pass's candidates are the `next.sh candidates` list read once after the reconcile it follows (Mode `merge` step 1 for a pass through Mode `merge`) and before any merge, so a child freed by a same-pass merge waits for a later pass; the `stack` condition holds for that list and `merge.sh run` refuses a PR not based on `baseBranch`; a merged candidate's PRs above it are rebased by the Auto-merge Rebases caller, with the rebase-agent launches that caller names allowed in that pass and in Mode `merge`, an aborted child handled per Rebases, and a `(rebase)` rework waiting for a gate pass; and Auto-merge's exit 0 wait-and-merge of the next PR does not happen in the open-PR pass or Mode `merge`. Review reads every site Scope lists in `manage.md`, `docs/guide.md`, and `pipelines/retro.md`, and no section of those files, `README.md`, `agents/`, `references/`, or the header comments of `scripts/next.py`, `scripts/next.sh`, `scripts/drive-loop.sh`, and `scripts/run-pass.py` says a milestone PR is never a merge candidate or that the retry covers only standalone or docs PRs (no match count). The reconcile and Behind-PR statements Scope keeps stay limited to `milestone=none`.
- [ ] (respec 1) `commands/manage.md` is no larger than at the base, and `tests/acceptance/test_load_budget.py` passes; when the file shrank, `MANAGE_LIMIT` equals its new size.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Underspecified: the `stack` condition that keeps a stacked milestone child from merging before its parent lived only in prose, with no tested guard and no candidate order; the Rebases caller's agent launches, abort handling, and the child's pin were left contradicting Mode `merge` step 3 and open-PR pass step 4; overlaps with ENG-224..228/233 on `manage.md`, `docs/guide.md`, and `MANAGE_LIMIT` were not resolved; the docs criterion did not name the searched sites.
- Changed: `next.py` holds back a candidate with an un-integrated `dependsOn` row; `merge.sh run` refuses a PR not based on `baseBranch` (new tests in `test_next.py` and `test_merge.py`); Scope states the open-PR pass order, the rebase-agent allowance, abort handling, and the child's own `checks-evidence.sh` pin; `manage.md` must not grow; doc sites are named and the search scope stated; dependencies are stated as hubFiles or disjoint.
- Branch work: none; the ticket has no branch.

## Re-spec 2 - 2026-12-16

- Underspecified: a stacked child merged in the same open-PR pass as its parent was judged and pinned only by manage.md prose (call `checks-evidence.sh` at the rebased head, pin that head), an untested hotspot on a high-risk merge path; the open-PR pass's candidate set and bottom-up order were also prose only.
- Changed: narrowed so no child merges in the pass that merged its parent; `next.py` gains a `candidates` subcommand sharing one tested candidate helper with the `merge` rule, and the open-PR pass reads that list once before any merge; the bottom-up order and same-pass child paragraph are removed, and Auto-merge's exit 0 wait-and-merge is excluded for the open-PR pass and Mode `merge`; new criteria for the subcommand and its agreement with the merge rule.
- Branch work: none; the ticket has no branch.

## Rework 1 - 2026-12-16 (review)

Source: reports/ENG-234-review-8.md; passed tips: none; bounced tip: ea46bb42b5cbabc0102c1481cd9f72955c3f65e2

### Findings
- `commands/manage.md:1485`: the new open-PR pass line "Launch no babysitter, no agent but step 4's, and run no gate from this pass." contradicts step 1, whose reconcile (0.1 to 0.5) can launch the rebase agent.
- `tests/acceptance/test_load_budget.py:8`: `MANAGE_LIMIT` must match the new `manage.md` size.

### Required fixes
- [x] commands/manage.md:1485 - (text) Replace "Launch no babysitter, no agent but step 4's, and run no gate from this pass." with "Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass."
- [x] tests/acceptance/test_load_budget.py:8 - Set `MANAGE_LIMIT` to the byte size of `commands/manage.md` after the fix above (175132 with that text). It must stay at or under the base file size of 175139.
