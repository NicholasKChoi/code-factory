# Tech-lead gate: ENG-006

## Decision

NEEDS HUMAN REVIEW - no PRs opened

Nothing pushed. No PR created.

## Blockers

- `agents/discovery.md:69-75` (with `pipelines/discovery.md:29-31`) - invariant: rules agree across agents (inputs the launcher passes vs. what the agent uses) - The lint-drift scanner now runs `checkout.sh scratch "$PROJECT_DIR" discovery-lint ...` and `checkout.sh remove "$PROJECT_DIR" discovery-lint`, but the discover pipeline launches `code-factory:discovery` with `FACTORY_DIR` only (agents/discovery.md:12 says the same), never `PROJECT_DIR`. The agent has no value for it. Either `"$PROJECT_DIR"` is empty, so `checkout.sh` exits 2 (empty project slug) and the lint-drift check is skipped on every run, or the model invents a project dir, which common.md forbids. The skip shows up only in the discovery report under `$FACTORY_DIR/discovery/`, which almost nobody reads. Before this change the check needed no project. Review and the implementer flagged only that the name has no project scope, not the missing input. - Why a human must decide: discovery is repo-level by design (pipelines/discovery.md:17, "whichever project runs them"), but a scratch checkout belongs to a project (clean removes only this project's scratches). Choosing which project owns the repo-level scan's scratch is a design decision, and design/M1.md:152/442 does not make it. - Direction: pass the running project's `PROJECT_DIR` in pipelines/discovery.md step 1 and in agents/discovery.md's input list, so the manager that launches discovery owns the scratch and its `clean` removes it. Or keep lint drift outside the checkout model (a plain `git archive` of `origin/<baseBranch>` into the scratchpad). Then fix the manage.md names table to match.

## Untested hotspots

- ENG-006 - `commands/manage.md:736-744` (Simplify rebase-up brief) - How it could break: the upper branch is rebased with `git rebase --onto <lower> <old tip> <upper>`, where `<old tip>` is `refs/heads/<lower>` in the upper checkout before the fetch. That ref is the upper branch's fork point only if nothing re-fetched `<lower>` there after the upper branch was built. `checkout.sh task` force-refetches `<base>` on every call, so a rework of the upper task after the lower one moved changes it. If it is wrong, the rebase replays the lower branch's old commits as duplicates or conflicts, or drops the upper commits. No test runs the sequence. The `fetch` primitives are pinned (`tests/acceptance/test_checkout.py`: `test_fetch_replaces_a_stale_copy_after_the_source_is_rewritten`, `test_bare_base_is_refetched_forced_on_every_call_without_rebasing_the_branch`), but the prompt's ordering is not. - Test case to add: `tests/acceptance/test_checkout.py`, new case `test_simplify_rebase_up_sequence_keeps_upper_commits`. Input: task checkout `eng-1` from `origin/main` with one commit; task checkout `eng-2` with base `eng-1` and one commit of its own. Add a simplify commit to `eng-1`. In the `eng-2` checkout, run `rev-parse eng-1` (record it), `checkout.sh fetch <eng-2 path> eng-1`, then `git rebase --onto eng-1 <recorded> eng-2`. Expected: `git log eng-1..eng-2` in the eng-2 checkout lists exactly eng-2's one commit, and `eng-1` is an ancestor of `eng-2`. The break it must catch: taking the old tip after the fetch, which yields the new `eng-1` tip and a no-op rebase that leaves `eng-2` off the simplify commit. Add a second row where the `eng-2` checkout ran `checkout.sh task` again after `eng-1` moved, so the test pins whether the brief's old-tip source is still correct then. If that row fails, the brief should use `git merge-base` instead.

## What I would have rated

Merge risk **medium**: the diff changes `commands/manage.md`'s batch gate and run-start cleanup (the engine's control loop and a cross-agent contract). Every statement stays consistent with merged `checkout.sh`, and a revert undoes it (prompt text only, no migration, no state format change).

## Reviewed

- Commit range: `origin/main` (f3db81b)...`eng-006-rewrite-checkout-statements` (18c9748), commits 73ac991 and 18c9748.
- 19 files: CHANGELOG.md, agents/{acceptance-test,babysitter,debugger,discovery,docs,implementer,rebase,research,review,spec-gate,suite,tech-lead,ticket}.md, commands/{init,manage}.md, docs/guide.md, pipelines/debug.md, references/common.md. +286/-127, all prompt and doc text.
- Done in scratch checkout `tech-lead-ENG-006-batch`, made with `checkout.sh scratch` from `origin/main` with the branch listed. Its origin is the GitHub remote, so a scratch push would reach GitHub.
- Checked against INVARIANTS.md:
  - Rules agree: grep shows no stale `worktree`, `Worktree safety`, `stay local`, `push -u`, or force-push statements outside allowed uses. The one break found is the discovery blocker above.
  - Merging stays gated: no new `gh pr` calls. Tech-lead remains the only pusher of task branches, the debugger's `debug/<id>` push is unchanged, and only rebase force-pushes.
  - Plugin paths stay portable: every call uses `${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh`.
  - State upgrades: no template, migration, or state-format change.
- No secrets, permission widening, or irreversibility. `clean` at run start deletes checkouts only by `checkout.sh`'s tested rules.

## Non-blocking notes

- `references/common.md:80-81` gives "a task checkout" as an example of an exit-2 refusal. That holds for `scratch` and `fetch` but not for `remove`, which deletes a task checkout with exit 0. manage.md:452-454 lists the remove refusals correctly. Low stakes, because the text says "such as".
- Rebase cascade vs. task checkouts: after the rebase agent force-pushes an open PR's branch, the task checkout still holds the pre-rebase branch. A later scratch listing that branch fetches from the task checkout first (checkout.sh source order), so it sees stale commits until `checkout.sh task` reconciles. tech-lead's no-force rule turns this into a reported non-fast-forward rejection, not data loss. The question of who pushes rework to an open PR is already out of scope (design Q6, BACKLOG).
- The manager named this scratch `tech-lead-ENG-006-batch`, while the new tech-lead.md and manage.md say `<batch>` is `<first id>-<last id>` (`tech-lead-ENG-006-ENG-006`). Once this merges, the manager's launch prompt should use the same form.
