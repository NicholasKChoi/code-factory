# ENG-234 spec-gate (report 2)

Read at `origin/main`. ticket-lint exited 0 with warnings only: 15 sibling-overlap warnings (ENG-224, 225, 226, 227, 228, 233) and a review-only warning on criterion 6. The criterion 6 warning is fine, because it is a doc criterion. No scratch checkout was made.

Checked and fine:
- Every named file and symbol exists: `next.py` `read_graph`, `MergePickTest`, and the property-test `firing` model at line 94.
- `merge.sh`, `declines.py`, and `checks-evidence.sh` need no change, as the ticket says.
- Cause quotes match the base: `r[mi] == "none"` at line 271, manage.md lines 1432-1433, and "No Rebases step follows" at line 1488.
- The manage.md sites in Scope match the stale statements at lines 1142, 1272, 1354, 1432, 1463, 1488, and 1822.
- Risk `high` is right.
- Open questions: none.
- Invariants are named.
- No throwaway overlap: ENG-236 and ENG-237 depend on this ticket.

## Notes
- manage.md line 1354 says open standalone and docs PRs are "reconciled by every `run` and `merge` pick". Reconcile includes Behind PRs, which stays `milestone=none` only. Edit only the retry and open-PR-pass clause there. Do not widen the reconcile claim.
- manage.md lines 1235, 1241, 1297, 1959, 2094, and 2101 are Behind-PR statements that stay true under the Out of scope clause. Leave them alone.
- Existing tests that set `maxMergeRisk` (`test_drive_loop.py`, `test_run_pass.py`, `test_required_checks*`) use `milestone=none` rows or no graph row. My search found none that pins a milestone row as a non-candidate besides the two sites the ticket names.

## Spec gaps
- Review focus and Acceptance criteria (untested hotspot, high risk) - the `stack` condition ("every PR below it merged") is the only thing that stops a stacked milestone child from merging. A child PR's base is its parent's branch, so merging it early merges into the parent branch and `git revert` does not undo it. The ticket leaves this judgment to manager prose, reading `dependsOn` and PR state in the open-PR pass step 3. `next.py` does not read `dependsOn`, and `merge.sh` has no base-branch guard. No criterion names a test that fails if that check breaks, and the ticket says `merge.sh` needs no change. The same gap covers the order candidates are considered in. The ticket's diagram says "bottom-up", but `read_graph` lists candidates in graph order, so a child can be judged before its parent. Each early `stack` decline is retryable, so `merge` is picked every pass while a parent waits on a human. - An implementer would guess where the stack check and ordering live. Proposed fix: move the decision into tested code. For example, `next.py` names a milestone candidate only when every row in its `dependsOn` chain that has a PR is `integrated`, and lists candidates bottom-up. Alternatively, `merge.sh run` refuses a PR whose base is not `baseBranch`. Add test rows to `MergePickTest`: a child whose parent is `in_review` is not named, the child is named once the parent is `integrated`, and a parent and child are named in dependency order. Then update the LOC estimate.
- Scope, `commands/manage.md` Mode `merge` step 3 - it says "Run no gate and launch no agent beyond what the Rebases base-behind caller launches", and open-PR pass step 3 says "Launch no babysitter". The ticket now has Mode `merge` run the Auto-merge exit 0 Rebases caller after a milestone PR merges. That caller can launch the rebase agent on a stack conflict and records new tips. It also sets the pin for the next PR from the rebased head. Neither the agent restriction nor the open-PR pass step 4 wording ("No Rebases step follows") says how the children's rebase, a rebase-agent abort, and a `(rebase)` rework behave in this pass. - Without a decision, the implementer must reconcile the contradiction. Proposed fix: have Scope say that the exception for the Auto-merge Rebases caller covers the rebase agent, say what step 4 does when the rebase aborts, and require the child's pin to come from its own `checks-evidence.sh` call at the rebased head.
- Dependencies - `commands/manage.md`, `docs/guide.md`, and `tests/acceptance/test_load_budget.py` (`MANAGE_LIMIT`, which Scope says to lower) are also in the Scope of ENG-224, 225, 226, 227, 228, and 233, and none depends on this ticket. Parallel edits of the same constant and the same manage.md paragraphs will conflict. The load budget is a hard limit. - Proposed fix: set `Depends on` for the overlapping tickets, or state that the Scope lines are disjoint and the later one rebases the constant. [mechanical]
- Acceptance criteria 6 - "no section of those docs says a milestone PR is never a candidate" cannot be proven for the extra search of `README.md`, `agents/`, `references/`, and the comments of `next.sh`, `drive-loop.sh`, and `run-pass.py`. Those sites are not named, and the criterion lists only three files. - Proposed fix: make the criterion cover every file Scope's search touched, and name the sites my search found beyond the manage.md list: `docs/guide.md` lines about the drive paragraph at about 493 and 508, `pipelines/retro.md` line 11, and the `scripts/next.py` header at line 26. My search found no hits in `README.md`, `agents/`, or `references/`. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 4 owner=0 mechanical=2
