# ENG-198: Resolve a conflicting base-behind standalone PR without the owner

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 80 (commands/manage.md Rebases base-behind exits and Rework in place Rebase kind ~35; agents/rebase.md standalone input and report ~20; agents/implementer.md and agents/docs.md rebase-rework merge step ~16; docs/guide.md, README.md, and run-step 0.5 and other statements ~9; prose only, no script)
- **Depends on**: ENG-184
- **On merge**: none
- **Source**: BACKLOG.md item "Resolve a conflicting base-behind standalone PR without the owner" (owner via session, 2026-11-29; replaces the milestone item of the same name)

## Context

A standalone open PR that conflicts with `baseBranch` (rebase.sh exit 3 from the base-behind caller, `run` step 0.5) is put under Needs you with "A conflict (3) stays with the owner" in `commands/manage.md` Rebases, although most such conflicts are mechanical and the rest are a normal implementer fix. The base-behind caller serves both standalone and docs PRs (manage.md Rebases intro, `run` step 0.5's `milestone=none` selection), and a Docs row runs `code-factory:docs` wherever another row runs the implementer (`pipelines/docs.md` delivery; manage.md Gate order, the `ready, rework` row). The owner decided (2026-11-29) that exit 3 launches the rebase agent for mechanical conflicts and sends a semantic one to implementer rework (for a Docs row, the docs agent in the implementer's place); the change is prose only (manage.md, agents, docs), with no script or code a test can run: `rebase.sh` keeps its exit codes and behavior, and the existing `tests/acceptance/test_rebase.py` fork-form conflict case already pins "exit 3, nothing pushed, scratch removed".

Docs: `docs/guide.md` (the `PR` row naming Rebases for a standalone PR that fell behind the base and the rebase agent's role), `README.md` (the elided-agents sentence on the rebase script and agent), `commands/manage.md` Rebases (the base-behind exit bullets, the babysitting-step paragraph) and Rework in place (the Rebase kind)

## Scope

ENG-184 (not yet integrated) edits the same Rebases section (the reconcile caller, the exit list, the Auto-merge-and-reconcile wording); write against its end state, hence `Depends on`.

- `commands/manage.md` Rebases, the base-behind exit bullets (the paragraph that says that caller "launches no rebase agent on any exit"): exit 3 now launches `code-factory:rebase` for the one PR, passing the parent `baseBranch`, the child branch, and the script's output; no old tip is passed (the fork form never knew it as a SHA), so the agent derives it as it does for a whole-stack launch. Exit 0, 1, 4, and any other exit keep their handling (exit 0's task re-sync with the own-commit check; the rest under Needs you). Fix the sentence "A conflict (3) stays with the owner" and the intro sentence that says the base-behind caller launches no agent on any exit.
- Outcomes of that launch, stated in the same bullet group:
  - Agent resolved and pushed (force-with-lease, as for stacks): record the reported tip as the PR's `headSha`, then the exit 0 handling: re-sync the task with `checkout.sh task` and the own-commit check, row stays `in_review`, no gate re-run, no babysitting start (the open-PR pass re-checks the row as for exit 0).
  - Agent aborted (semantic or uncertain conflict, nothing pushed for the PR): the task goes to a rework of kind `(rebase)` (Rework in place), through the Rework steps. (respec 2) The rework launches the agent Gate order's `ready, rework` row names for the row: the implementer, or `code-factory:docs` for a Docs ticket; a Docs row takes this route too, not Needs you. The Required-fixes checklist says to merge `origin/<baseBranch>` into the branch as a merge commit, resolve the conflicts, fix what the base change broke, and run tests; the rework then re-enters at review and ends in tech-lead's plain update push, so no force-push is involved. It is not a human-stop. `reworkCount` is unchanged (the Rebase kind), the third `(rebase)` rework of a task stays the cap's human-stop, and Needs you only when the implementer (or docs agent) escalates (a `bounced`, `blocked`, or `needs_spec` report, handled as for any rework) or that cap is reached.
  - Agent failed or reported no outcome for the PR (no tip, no abort): Needs you with the script's output and the agent's report, as for the other exits.
  - The `behind:` log line records the exit code of `rebase.sh` as today, so a PR whose latest line at the current base tip is non-zero is not called again at that tip; a task in `rework` is not `in_review`, so step 0.5 does not select it.
- `commands/manage.md` Rework in place, the Rebase kind, and Rebases' last paragraph ("A branch with an open PR the rebase agent aborted goes to the human, or to a `(rebase)` rework only when the fix is a new commit on top of `origin/<branch>`"): the statements say a branch with an open PR that fell behind goes through Rebases, never to an implementer, and that the implementer never rebases a branch with an open PR. Update them so a standalone or docs PR the rebase agent aborted on a base-behind conflict goes to a `(rebase)` rework whose fix is a merge of the base into the branch (a new commit on top of `origin/<branch>`), run by the implementer or, for a Docs ticket, the docs agent (respec 2); the opening sentence of the Rebase kind ("caused only by rebasing onto a sibling") and "goes through Rebases, never to an implementer" are among the statements to update. The implementer and the docs agent still never rebase or force-pushes a branch with an open PR, and "only `rebase.sh` and the rebase agent force-push" stays true. Stack children the agent aborted keep their current routing. Check the other statements of the Rebases route for a standalone PR: `run` step 0.5 (Behind PRs) and the drive-pass sentence that lists the Rebases callers ("a standalone PR behind the base"); they stay true unless they say the route ends only in Rebases or Needs you. `pipelines/docs.md` delivery ("At the implementer gate, launch `code-factory:docs` instead") already covers the rework launch and stays as it is.
- `agents/rebase.md`: a new input case for the base-behind conflict (a single standalone PR, rebase.sh exit 3, nothing pushed): run the Cascade for that one child onto `origin/<baseBranch>`, taking its old parent tip as the whole-stack case does. For this case "resolve only to match the parent's own resolution" has no parent resolution to match, so state the rule: resolve only conflicts that are mechanical (resolvable with no judgment about behavior, such as adjacent edits, import or list ordering, whitespace, or a regenerable file), minimally; anything semantic or uncertain: `git rebase --abort`, push nothing, report it as aborted with the conflict class and the files. Push only with `--force-with-lease` through `push.sh`, as in the Cascade. Skip the stack-footer Bookkeeping for a single PR with no stack. Update the front-matter `description`, which lists only stack conflicts, base mismatches, and after-Auto-merge bookkeeping, and Report back so an abort of the standalone PR is distinguishable to the manager from a pushed one.
- `agents/implementer.md`: a corrective pass whose newest Rework is `(rebase)` from a base-behind conflict: merge `origin/<baseBranch>` into the branch in the task checkout (never rebase, never force-push), resolve, fix, and test as usual; the merge commit stays on top of `origin/<branch>` for tech-lead's plain push. Add it where the corrective pass is described, not as a new section.
- (respec 2) `agents/docs.md`: the same merge step for a Docs ticket's corrective pass whose newest Rework is `(rebase)` from a base-behind conflict: merge `origin/<baseBranch>` into the branch in the task checkout (never rebase, never force-push), resolve each conflict so the ticket's docs stay true of the code at the merged tip, and run the doc checks of Clean before handoff; the merge commit stays on top of `origin/<branch>` for tech-lead's plain push. A conflict whose resolution needs a code change or a doc claim the ticket does not name ends the pass as `needs_spec`, as Load the task's existing rule does. Add it where Load the task describes the Rework pass, or in Checkout and branch, not as a new section. "Changes no code" stays true: the merge brings in the base's code unchanged, and the branch's diff against the base still holds only docs.
- `docs/guide.md`: the `PR` row says Rebases' standalone case and `agents/rebase.md` stop only for stack conflicts; update it so a conflicting standalone or docs PR is resolved by the rebase agent when mechanical and by an implementer (or docs agent) rework otherwise. `commands/init.md` (permissions text) and `commands/upgrade.md` describe `rebase.sh` by purpose only and say nothing about who resolves a conflict; they stay as they are.
- (respec 2) `README.md`, the elided-agents sentence: "the rebase agent steps in on a stack conflict" becomes incomplete once the agent also resolves a standalone PR's base-behind conflict; update it to cover both.
- `docs/guide.md` (respec 1): the agents table row for `rebase` says the agent "finishes a stack rebase that `scripts/rebase.sh` stopped (a conflict or a base mismatch) or could not run"; that becomes untrue once the agent also resolves a standalone PR's base-behind conflict. Update the row to cover it too.
- Existing tests: none depend on the prose; `tests/acceptance/test_rebase.py` keeps every assertion (no `rebase.sh` behavior changes).

**Out of scope:** `rebase.sh` behavior or exit codes; stack children (milestone tasks); a conflict on a PR whose row is not `milestone=none` and `in_review`; the rebase agent resolving a conflict it cannot call mechanical; Auto-merge changes; any new script.

## Diagrams

```mermaid
flowchart TD
  R[run 0.5: PR DIRTY or BEHIND, row none and in_review] -->|fork form| S[rebase.sh]
  S -->|exit 0| OK[task re-sync, stays in_review]
  S -->|exit 3 conflict, nothing pushed| A[rebase agent]
  A -->|mechanical: force-with-lease push, tip| OK
  A -->|semantic or uncertain: aborted, nothing pushed| W[rework kind rebase]
  W -->|merge base, fix, test| I[implementer, or docs agent for a Docs row]
  I --> RV[review, then gates]
  RV --> T[tech-lead plain update push]
  I -->|bounced, blocked, needs_spec| N[Needs you]
  S -->|exit 1, 4, other| N
  A -->|no outcome| N
```

## Acceptance criteria

All criteria are review-checked text (prompt prose; no script changes), under the prose-only Bug rule: the implementer's report quotes the base prose (file and base SHA) and the changed prose for each scenario.

- [ ] Scenario A, mechanical conflict: a `milestone=none` `in_review` PR reads `DIRTY`, `rebase.sh` exits 3 with nothing pushed, and the conflict is two adjacent line edits. The corrected `commands/manage.md` Rebases launches `code-factory:rebase` for that PR (base prose: no agent on any exit, Needs you), `agents/rebase.md` resolves it and pushes with `--force-with-lease`, and the manager records the reported tip as `headSha` and leaves the row `in_review` with no gate re-run.
- [ ] Scenario B, semantic conflict: same PR, but both sides changed the same function's behavior. The agent aborts and pushes nothing; the corrected prose sets a `(rebase)` rework (no `reworkCount` bump, no human-stop, no Needs you item) whose Required fixes say to merge `origin/<baseBranch>` into the branch, resolve, fix, and test; the base prose gave Needs you. The path then reads: implementer, review, tech-lead plain update push, with no force-push by the implementer or tech-lead.
- [ ] (respec 2) Scenario B for a Docs row: same as Scenario B, but the row's ticket is `Type: Docs`. The corrected `commands/manage.md` sends it to the same `(rebase)` rework, not Needs you, and the rework launches `code-factory:docs`, not the implementer; the corrected `agents/docs.md` merges `origin/<baseBranch>` into the branch (no rebase, no force-push), resolves so the ticket's docs stay true of the merged code, and reports `needs_review`, or `needs_spec` when the resolution needs a code change or a doc claim the ticket does not name. The base prose gave Needs you and `agents/docs.md` had no merge step.
- [ ] Scenario C, escalation and cap: the implementer (or the docs agent on a Docs row) reports `bounced`, `blocked`, or `needs_spec` on that rework, or the task already has two `(rebase)` reworks. The corrected prose puts it under Needs you (the only owner-facing outcomes of this path), and no statement in `commands/manage.md`, `agents/rebase.md`, `agents/implementer.md`, `agents/docs.md`, or `docs/guide.md` still says a base-behind conflict stays with the owner or that an implementer never receives a conflicting base-behind standalone PR.
- [ ] Scenario D, unchanged exits: `rebase.sh` exit 0, 1, 4, or another exit from the base-behind caller is handled as before (exit 0 re-sync and own-commit check; the rest under Needs you), and a stack child's conflict still launches the agent through the existing Cascade rules with its footer Bookkeeping.
- [ ] The statements of the rule "a branch with an open PR is never rebased by an implementer; only `rebase.sh` and the rebase agent force-push" (`commands/manage.md` Rework in place Rebase kind, `commands/manage.md` Rebases last paragraph, `agents/implementer.md`, and (respec 2) `agents/docs.md`) agree with the new route: the implementer, and the docs agent on a Docs row, merges, never rebases or force-pushes.
- [ ] (respec 2) `docs/guide.md` `PR` row, the `docs/guide.md` agents-table `rebase` row, the `README.md` elided-agents sentence, and the `rebase` agent's front-matter `description` describe the standalone conflict handling; no doc in `docs/`, `README.md`, `commands/`, or `agents/` states that a standalone conflict always goes to the owner.
- [ ] Pre-existing `tests/acceptance/test_rebase.py` assertions are unchanged and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: Scope named only the guide `PR` row, leaving the agents-table `rebase` row stale (spec-gate-2, mechanical).
- Changed: Scope lists the `rebase` row; the docs criterion covers it.
- Existing branch work: none yet; nothing else changes.

## Re-spec 2 - 2026-11-29

- Underspecified: the base-behind caller also serves docs PRs, whose rework runs the docs agent, but Scope routed an aborted conflict only to the implementer and edited only `agents/implementer.md` (spec-gate-4); the README elided-agents sentence ("steps in on a stack conflict") was also missed.
- Changed: a Docs row takes the same `(rebase)` rework, launched as `code-factory:docs`; `agents/docs.md` gets the merge step; Scope names the Rebase-kind sentences to update and the README sentence; a Docs-row scenario criterion was added and the docs and rule criteria cover the new files.
- Existing branch work: none yet.
