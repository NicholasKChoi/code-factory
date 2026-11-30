# ENG-198 review 8

Branch `eng-198-standalone-behind-conflict-resolve`, tip 949e5ad55a9a4744fcba631e98139bc80b458fe2, base `origin/main` (587b5b3). Full review (first review of this ticket). One commit, six prose files.

## Blocking findings

1. commands/manage.md:1984-1992 (with agents/implementer.md:18-21, agents/docs.md:16-21) - contract (spec gap) - The aborted route resolves the conflict with a merge commit of `origin/<baseBranch>` on the branch. The next time that PR reads `BEHIND` or `DIRTY`, reconcile 0.5 runs `rebase.sh` in fork form again. `<old tip>` is then the merge base, which is the base tip the merge brought in. `git rebase --onto` without `--rebase-merges` drops the merge commit and replays the branch's own commits onto the new base, so the conflict comes back. I reproduced this in a scratch repo (/tmp/claude/review-ENG-198/loop.sh prints `rebase conflict` after the merge resolved it). The result is exit 3 again, the rebase agent most likely aborts the same semantic conflict, and the task gets another `(rebase)` rework. Under the third-rework cap, a PR in a repo that requires up-to-date branches reaches a human-stop after a few unrelated base moves. The rebase agent's whole-stack derivation (`gh pr view --json commits`, agents/rebase.md:57-58) and verify step (rebase.md:65-67) also do not account for a merge commit in the PR's commits. Why it matters: the new route undoes itself, and the owner gets the stop this ticket was meant to remove. Direction: the spec must decide how a base-behind call treats a branch whose history already holds a merge of the base. Options include skipping `rebase.sh` and going straight to another merge rework, a merge-based resolution in the agent, or `--rebase-merges`, which is out of scope as a `rebase.sh` change.
2. commands/manage.md:1984-1986 vs 1273-1276, 1391-1393, 1067, 1072-1073 - invariant (Rules agree across agents) / spec gap - The aborted bullet says to set the `(rebase)` rework "launching the agent the Gate order `ready, rework` row names", and Rework in place step 2 relaunches the implementer. Both happen inside reconcile step 0.5. Four other statements contradict that:
   - Mode `merge` step 3, which this diff edited, still says the base-behind caller launches only "the rebase agent on a conflict".
   - Open-PR pass step 1 says its reconcile "runs no gate". The implementer and docs agent are gates (Gate order).
   - Lean says "reconcile and Auto-merge launch no model agent" and "Reconcile ... still runs over every row and PR, since it launches no agent". An implementer launched from reconcile on a non-`low` row in a lean pass also breaks Lean Rows ("only rows whose confirmed risk is `low` enter a gate").

   The ticket never decides when the rework's agent runs relative to reconcile. Why it matters: a merge-only pass or the milestone-close open-PR pass would launch an implementer and leave a gate chain half-run. A lean pass would run a gate on a standard or high row. Direction: the spec must decide whether the aborted outcome only appends the Rework and sets `rework`, with the pass's implementer step (run step 2, or the next gate pass) launching it, or launches the agent inside reconcile. It must also say how Mode `merge` step 3, Open-PR pass step 1, and the two Lean sentences read afterwards. The Lean sentences were already loose about the rebase agent before this diff (the reconcile caller's whole-stack launch); the implementer and docs launch is new.

## Acceptance criteria

1. Scenario A (mechanical): pass. manage.md:1978-1983 launches `code-factory:rebase` on exit 3, and the Pushed outcome records `headSha` and handles the PR as exit 0. rebase.md:26-28 and 74-78 give the base-behind input and the mechanical-only rule with a `push.sh` `--force-with-lease` push. Report back (rebase.md:100-101) separates pushed from aborted.
2. Scenario B (semantic): pass as written (manage.md:1984-1992; implementer.md:18-21), with no `reworkCount` bump, no human-stop, and a plain push. Finding 1 means the route does not stay resolved past the next base move.
3. Scenario B, Docs row: pass. manage.md:1985-1987 routes it to `code-factory:docs`. docs.md:16-21 merges, never rebases or force-pushes, and gives `needs_spec` for a code change or an unnamed claim. The `needs_review` report is implied by the docs agent's normal verdict.
4. Scenario C (escalation and cap): pass. manage.md:1990-1992 covers it, and grep finds no "stays with the owner" or "never to an implementer" left in commands/, agents/, pipelines/, references/, docs/, or README.md.
5. Scenario D (unchanged exits): pass. manage.md:1970-1977 keeps exit 0 and exits 1, 4, and other. The stack callers' exits (2001-2013) and the conflict and Bookkeeping cases in rebase.md are unchanged.
6. Rule statements agree (merge, never rebase or force-push): pass. manage.md:971-980 and 2018-2021, implementer.md:18-21, and docs.md:16-21 agree. "Only `rebase.sh` and the rebase agent force-push" is kept.
7. Docs (guide `PR` row, agents-table `rebase` row, README, rebase description): pass. guide.md:151 and 290, README.md:49, rebase.md:3. None says a standalone conflict always goes to the owner.
8. `tests/acceptance/test_rebase.py` unchanged and passing: pass on the evidence. The diff touches no test file. The implementer ran it (24 tests, OK); per my role I did not run it.
9. No INVARIANTS.md regressions: fail (finding 2).

Prose-only Bug record: present (implementer-7 quotes the base prose from manage.md at 587b5b3 and the changed prose). The base prose gives Needs you, which is the wrong behavior for scenarios A, B, and the Docs variant. The fix lands at the cause, Rebases' base-behind exit handling.

## Invariants

- Rules agree across agents: does not hold (finding 2).
- Merging stays gated: holds. No new `gh pr create`, `ready`, or `merge`. The rebase agent pushes only through `push.sh`, and the rework ends in tech-lead's update push.
- Plugin paths stay portable: holds. Only `${CLAUDE_PLUGIN_ROOT}` is added.

spec-checklist: Contracts (`openPRs.<PR>.headSha` named correctly), Scope, and Naming have no findings. Engine invariants: the agreement item fails (finding 2). Migration and Discord items do not apply. The gh-merge and plugin-path items hold.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## Non-blocking notes

- implementer-7 Mutation checks quote no `at` hash. `mutation-items.sh` prints `at 949e5ad... e3b0c44298fc1c14` and no items, so no row is missing. Next time, quote the line.
- rebase.md:26-28 reads "run the Cascade for that one child onto `origin/<baseBranch>`". The Cascade itself works out the new parent tip as `origin/<parent>`, and the two agree because the parent is `baseBranch`. That is fine.
- The Pushed outcome's "re-sync the task with the pre-call record" depends on the record taken before the first `checkout.sh task` of the base-behind caller (manage.md:1941-1943). This is consistent with exit 0.

## Coverage

Reviewed the full diff: README.md, agents/docs.md, agents/implementer.md, agents/rebase.md, commands/manage.md (Rework in place, Cap, Lean, Mode run step 0, Mode merge, Open-PR pass, Rebases), docs/guide.md. Also read scripts/rebase.sh (header and fork logic), agents/spec-gate.md (gap tags), and the implementer's Checkout section. Lint (`commands.lint`) exits 0 with no output. `mutation-items.sh` finds no items. No UI, so no inspection (`commands.preview` is empty). LSP not used (prose diff). REPO.md Review checklist: Every diff and Engine prompts applied. Scripts, Bot, and Hook do not apply. No REVIEW.md.

## Spec gaps

- Scope (base-behind exit 3, Aborted outcome): the merge-commit resolution is undone by the next fork-form `rebase.sh` run, because a linear rebase drops the merge and the branch's own commits re-conflict. Reproduced in a scratch repo. The spec must decide how a base-behind call, and the rebase agent's old-tip derivation and verify step, treat a branch that already holds a merge of the base. Examples: skip the rebase and go straight to a merge rework; have the agent merge instead of rebase; or accept the cap stop. `rebase.sh` changes are out of scope as written. Decided by the ticket agent with the owner, since the owner chose the merge route.
- Scope (Aborted outcome launch timing): say whether the rework's implementer or docs agent is launched inside reconcile step 0.5 or only set to `rework` for the pass's gate step. Then make Mode `merge` step 3 ("launch no agent beyond ... the rebase agent on a conflict"), Open-PR pass step 1 ("runs no gate"), and Lean's "reconcile and Auto-merge launch no model agent" and "since it launches no agent" (manage.md:1067, 1073) agree with it, including Lean's low-risk-only Rows rule. Decided by the ticket agent.

## Verdict
verdict: NEEDS_SPEC
tip: 949e5ad55a9a4744fcba631e98139bc80b458fe2
