# ENG-031: Batch a reworked stacked task whose lower PR is already open

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated (adjacent: commands/manage.md, agents/tech-lead.md)
- **Unverified assumptions**: none
- **LOC estimate**: 45 (prose edits in commands/manage.md Batch gate steps 1, 2, 4, Mode: `run` step 5, and the Checkouts table's tech-lead row, and agents/tech-lead.md description, Load, the low-risk check, Untested hotspots, and push steps 1 to 3; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Stacked rework updates never reach their PR" (found by the ENG-011 implementer)

## Context

A reworked upper task of an open stack never reaches its PR: the rework commits stay local and the PR stays at its old head. This is the update path ENG-011 added; it works only when the lower task is also in the batch.

### Cause

`commands/manage.md` Batch gate step 1 batches `tested` tasks "whose dependencies are all in the batch or `integrated`". A lower task whose PR is open is `in_review` (or `awaiting_merge`), and when its branch tip equals the PR's recorded head the same step skips it, so it is not in the batch either. The reworked upper task (`tested`, tip differs from its PR head) therefore has a dependency that is neither in the batch nor `integrated`, and no batch forms. `run` step 5 ("dependency-closed batch") and `agents/tech-lead.md` (description: "dependency-closed batch") use the same definition. Tech-lead's Load also assumes every branch it needs is a batch member: it fetches "each task branch" of the batch into its scratch, and a task's base is "its local branch name", which an out-of-batch base would not have.

### Evidence

Reported by the ENG-011 implementer while building the update path: its own scenario (lower `in_review`, upper reworked) cannot reach tech-lead. Why nothing caught it: the batch rule is prose run by a model; no test reads it, and the update path's examples all put the lower task in the batch.

## Scope

- **Batch eligibility** (`commands/manage.md` Batch gate step 1, and Mode: `run` step 5's "dependency-closed" wording) (respec 1):
  - A dependency of a `tested` task is satisfied when it is in the batch or `integrated`, as today.
  - It is also satisfied, as a **base-only** dependency, only when all of these hold: the `tested` task is itself an **update** (its row has an open PR and its tip differs from that PR's recorded head); the dependency's row is `in_review` or `awaiting_merge` with an open PR; the dependency's branch tip equals that PR's recorded head; and none of the dependency's own dependencies is in the batch (a base-only branch sits below every batch member and never moves in this run).
  - A dependency row whose PR's recorded head is absent gets it filled from `gh pr view <n> --json headRefOid` before step 1 decides, by the existing Recorded PR head rule, which the prose states also covers a dependency that is not itself a batch candidate.
  - A **new** task (no PR) whose dependency is not in the batch and not `integrated` stays unbatched, whatever the dependency's status. It waits until the dependency is `integrated`; its PR then bases on the base branch. This matches the Graph rule (`spec_ready` to `ready` only when each dependency is `integrated` or in the same batch), which is not edited; step 1 says so where it states the base-only rule.
  - A dependency in any other state leaves the task unbatched this pass: any status other than those above (`rework`, `in_progress`, `needs_review`, `blocked`, ...), or an `in_review` or `awaiting_merge` row whose tip differs from its recorded head (an unsettled branch, not an update, since it is not `tested`). No new handling is added for that unsettled case.
  - A base-only branch is not a batch member: it is not simplified, not suite-tested on its own, not pushed, gets no PR created or edited, is not re-marked new or update, and is not counted in the batch name `<first id>-<last id>`. The standalone/milestone split and the skip rule for an unchanged tip stay as they are.
- **Downstream steps** (same Batch gate, steps 2 to 4) (respec 1): say how a base-only branch flows through each. Simplify (step 2) does not touch it and rebases nothing onto it (it does not move in this run); its upper task is simplified as usual. Suite (step 3) is unchanged (it tests the top-of-stack SHA, which contains the base). Tech-lead (step 4) gets the base-only branch in its task-to-branch-to-base list with the marker `**base** (open PR #<n>, not pushed)`, written verbatim with the PR number filled in; the risk list covers batch members only; and the manager records only pushed heads as before.
- **Checkouts table** (`commands/manage.md` Checkouts, the tech-lead row's "task branches listed" cell, which reads "every branch in the batch") (respec 1): becomes untrue, since the scratch also lists each base-only branch. Fix that cell.
- **Tech-lead** (`agents/tech-lead.md`) (respec 1):
  - Description: reword "dependency-closed batch" to match the manager's rule.
  - Load item 2: name the base-only entry, using the same marker `**base** (open PR #<n>, not pushed)` verbatim, beside new and update.
  - Load item 3: list each base-only branch in the scratch checkout's branch list (bottom up, with the members), so a member's dependency base resolves as a local branch. The combined diff and the "stack has no commits ahead" check start from the batch's bottom base: the base-only branch when the bottom member has one, else `merge-base origin/<baseBranch> <top>` as today. Per-task diffs are taken for batch members only.
  - Flags, the reduced check for an all-`low` batch, and Untested hotspots cover batch members' diffs only; a base-only branch carries no risk value and does not affect the all-`low` determination.
  - Push steps: the stack check (step 1) skips the base-only branch's own diff and requires its tip to be an ancestor of the member above it, else the stack needs linearizing as today; step 2's "a branch with an open PR is an update" does not apply to a base-only branch; step 3 never pushes it; steps 4 and 5 never create or edit its PR. Step 6 (stack footer) is unchanged: it already reads every open PR in the stack from the graph rows, base-only included. The report lists no base-only branch as opened, updated, or pushed.
- Fix every other statement the change makes untrue: grep `commands/manage.md`, `agents/`, `pipelines/`, `references/`, `docs/guide.md`, and README.md for "dependency-closed", "in the batch or `integrated`", "all in the batch", "every branch in the batch", and "each task branch". Known at the base: the manager Batch gate step 1, `run` step 5, the Checkouts table's tech-lead row, tech-lead's description and Load item 3. Scope names the statements; the implementer writes the replacement.
- Add an entry under CHANGELOG.md `## Unreleased`.

**Out of scope:** letting a new (no-PR) task stack on an unintegrated `in_review` or `awaiting_merge` dependency (it waits for `integrated`, per the Graph rules); a base-only branch above a batch member (a dependency whose own dependency is in the batch); handling a dependency whose open-PR row has a tip that differs from its recorded head; the separate backlog items on a `tested` task whose tip equals its recorded head, and on update PRs pushed before a non-fast-forward rejection; the rebase agent and Rebases section.

## Diagrams

Changes a core control loop (the batch gate).

```mermaid
flowchart LR
  subgraph read
    T[tested task U] --> D{each dependency of U}
    D -->|in batch or integrated| OK[satisfied]
    D -->|U is an update; dep in_review/awaiting_merge, tip == recorded head, no dep of it in batch| BASE[satisfied as base only]
    D -->|U is new and dep not integrated or in batch| WAIT[U not batched]
    D -->|any other status, or dep tip != recorded head| WAIT
  end
  subgraph act
    OK --> B[batch members: simplify, suite, tech-lead]
    BASE -->|listed as base, diff starts at its tip; never simplified, pushed, or PR-edited| B
    B -->|plain push of U| PR[U's open PR updated]
  end
  subgraph record
    PR --> H[headSha of U's PR recorded, row in_review]
  end
```

## Acceptance criteria

- [ ] (respec 1) Batch gate step 1, read against the scenario "lower `in_review` with tip equal to its recorded head, upper `tested` update with tip different from its PR head", yields a batch of the upper task alone with the lower as a base-only branch; the same scenario with the lower in any other non-`integrated` status, or with the lower's tip differing from its recorded head, yields no batch.
- [ ] (respec 1) Batch gate step 1 states that a new `tested` task whose dependency is neither in the batch nor `integrated` stays unbatched, also when that dependency is `in_review` or `awaiting_merge`, and that the Graph rule for `spec_ready` to `ready` is unchanged.
- [ ] (respec 1) Batch gate step 1 states that a dependency whose own dependency is in the batch is not base-only, and that a missing recorded head of a dependency's PR is filled from `gh pr view` before the decision.
- [ ] (respec 1) The prose states what a base-only branch is not subjected to: not simplified, nothing rebased onto it, not pushed, no PR created or edited, not recorded as pushed, not counted in the batch name or the risk list.
- [ ] (respec 1) The marker `**base** (open PR #<n>, not pushed)` appears verbatim in both Batch gate step 4 and tech-lead Load item 2.
- [ ] (respec 1) `agents/tech-lead.md` lists a base-only branch in its scratch checkout, never pushes it or touches its PR, starts the combined diff and the no-commits-ahead check at the base-only tip when the bottom member has one, excludes it from flags, the all-`low` check, and Untested hotspots, and fails the stack check when its tip is not an ancestor of the member above it.
- [ ] `run` step 5, Batch gate step 1, the Checkouts table's tech-lead row, and tech-lead's description and Load use one definition of an eligible batch and its base-only branches (a rule agreement check across `commands/`, `agents/`, `pipelines/`, and `references/`).
- [ ] No doc in `commands/manage.md`, `agents/`, `pipelines/`, `references/`, `docs/guide.md`, or README.md still says a task is batched only when each dependency is in the batch or `integrated`, or that tech-lead's scratch lists only batch members (a doc search scoped to those paths; no match count).
- [ ] (respec 1) Only batch text changes in `commands/manage.md`: a `git diff` against the base shows no hunk outside Batch gate, Mode: `run` step 5, and the Checkouts table's tech-lead row.
- [ ] `commands.lint` and `commands.unit` pass; CHANGELOG.md `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: whether new tasks get the base-only allowance, how tech-lead's combined diff, no-commits check, risk input, and stack check treat a base-only branch, one shared marker, the recorded-head fill and the unsettled-tip outcome, and the Checkouts table row that criterion 6 forbade editing.
- Changed: base-only applies to update tasks only and sits below every member; simplify no longer rebases onto it; tech-lead diffs start at its tip and it is excluded from risk and hotspots; marker `**base** (open PR #<n>, not pushed)` fixed; Checkouts row added to Scope and the diff criterion; Priority set to a template value (high).
- Branch work: none exists yet; no implementation has started.
