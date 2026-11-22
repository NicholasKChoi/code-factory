# ENG-123 ticket author (report 3, re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-123-rebase-script-agent-on-conflict.md`

## Summary

"Rebase open PRs with a script and launch the rebase agent only on a conflict" (Chore, scripts, Milestone none, Risk now `high`, LOC about 230, Depends on none). I read the code at origin/main. This pass folds in every gap from spec-gate report 2. The new `scripts/rebase.sh` reads `host`, `repo`, `prAuthor`, and `baseBranch` from `REPO.md`, finding the factory dir from the project dir the way checkout.sh does. It makes its scratch checkout, which fetches, and then runs the agent's `gh pr list` query. It checks the whole stack before any push. Then it replays, verifies, and pushes each child bottom-up with a lease, and it removes the scratch checkout on every exit. Exit 0 means success. Conflict, base mismatch, and other failure each get their own documented non-zero code, separate from usage error 2, and manage.md must cite the same codes the header gives. The criteria cover:
- the clean stack
- a squash-merged parent on the Auto-merge path
- a commit that rebase drops because an identical patch is already on the new parent
- conflict
- the four base-mismatch cases
- a forced verify failure
- a push the remote rejects for a reason other than the lease
- a lease rejection, set up by a `gh` stub that moves the child during the query
- scratch removal on every exit, as one table
- missing REPO.md values
- the `allow.sh` split
- the manage.md caller wiring, plus a read-through check that no doc claims the agent force-pushes alone

Diagrams: a component flowchart (manager, REPO.md, script, scratch checkout, GitHub, origin, agent), and a read/act/record flowchart of the order of operations and every exit.

## Re-spec decisions (pre-approved; flag if the owner disagrees)

- **Replay base changed from `git cherry` to the parent's old tip.** After a squash merge, the merged parent's commits are not patch-identical to the squash commit. A replay base taken from cherry would replay them onto the base branch, and the agent's algorithm has the same defect today. The manager supplies the old tip for each caller:
  - update push: the PR's recorded `headSha` from before the push;
  - babysitter FIXED: the head recorded before the fix;
  - Auto-merge: the merge pin.
- **Auto-merge path**: the parent is `baseBranch`. For the lowest PR, a base naming either the merged branch or the base branch is a match. merge.sh does not delete head branches, so GitHub usually leaves the base naming the merged branch. After exit 0 on this path the manager still launches the agent, but for Bookkeeping only: it re-points that base and recomputes the stack footers, which list only open PRs. So the merge path still launches an agent, but it no longer does the git work.
- **A child with no open PR, or with no commits of its own above its old parent tip, is a base mismatch.** Nothing is pushed.
- On the other-failure exit the manager launches no agent and puts the output under Needs you.

## Spec-gate gaps folded in

1. Risk set to `high`.
2. Each untested hotspot now has a `(respec 1)` criterion: verify failure, a push rejected for a reason other than the lease, the replay base (squash and patch-identical cases, plus no own commits), scratch removal on every exit as a table, and the lease test hook (the `gh` call sits after the fetch).
3. Expected parent and base are defined for each caller, including Auto-merge.
4. `host`, `repo`, and `prAuthor` come from `REPO.md`, read through the agent's query. A branch with no open PR is a base mismatch.
5. `agents/tech-lead.md` is added to Scope: the push step's "the rebase agent is the only agent that force-pushes", and the later sentence about the cascade. `agents/babysitter.md` makes no such claim, which I checked.
6. Success is 0; the other three codes are named by outcome, and manage.md cites the header's numbers.

## Lint

`ticket-lint.py --graph --spec ... origin/main` printed no errors or warnings, after I marked the two later mentions of `scripts/rebase.sh` as new. The ticket is high risk, so I did not run the spec-gate items 1-15 self-check; spec-gate runs on it.

## Open questions

none. The Auto-merge Bookkeeping-only launch is a design choice the owner may want to revisit. The other option is to have the script re-point the base and leave the footers stale; the ticket currently keeps editing PRs out of the script.

## Overlap

ENG-122 edits the manage.md Subagents launch-rule paragraph. This ticket edits Rebases and its cross-references only, so there is no dependency.

No scratch checkout was made.
