# ENG-123 ticket author (report 5, re-spec 2)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-123-rebase-script-agent-on-conflict.md`

## Summary

"Rebase open PRs with a script and launch the rebase agent only on a conflict" (Chore, scripts, Milestone none, Risk high, LOC about 250, Depends on none). I read the code at origin/main 9920532. This pass folds in both gaps and the notes from spec-gate report 4. The ticket was already rewritten to the Re-spec 2 end state when this pass started; the ticket file is newer than the spec-gate report. I checked that state against the report and against origin/main, and kept it.

- **Gap 1 (old tip hotspot)**:
  - (a) When `openPRs.<PR>.headSha` is absent, the manager does not call the script. It launches the agent for the whole stack.
  - (b) A stronger rule than the one proposed: off the Auto-merge path, the old tip must equal the merge base of the new parent tip and `origin/<lowest child>`. Both callers move the parent by a plain push. I confirmed this at the base: tech-lead.md never force-pushes, and babysitter.md pushes with `push.sh` and no force. So the merge base is always the right old tip. This rule rejects three cases with the base-mismatch exit and nothing pushed: an unrelated old tip, a stale one that is still an ancestor of the child, and one equal to the new tip.
  - (c) A new hotspot criterion on `tests/acceptance/test_rebase.py` covers all three cases. On the Auto-merge path the ancestor rule and the PR base rule remain the check, because a squash merge leaves no merge base to compare.
- **Gap 2 (unlisted PR above the stack)**: the stack check now rejects an open PR, other than the next listed child, whose base is a listed child below the top. It also rejects any open PR whose base is the top child. Siblings of the lowest child on the parent or merged branch are out of the check, and Scope and Out of scope say so. The criterion 5 table gains both rows and a sibling row that must not trigger.
- **Notes**:
  - With zero children the manager does not call the script.
  - Any agent launch comes only after the script returns.
  - The `test_allow_coverage.py` handling stays as a rule with that test given as an example.
- **This pass**: ticket-lint flagged a missing invariant (`Plugin paths stay portable`, Paths `commands/**`, `agents/**`). I added it to Invariants.

Criteria cover:
- the clean stack
- the squash-merged Auto-merge path
- a patch-identical drop
- a conflict
- base-mismatch rows (PR base, no PR, old tip not an ancestor, no own commits, an unlisted PR above, a sibling that must not trigger)
- the old-tip hotspot
- a verify failure
- a non-lease push rejection
- a lease rejection
- scratch removal on every exit
- distinct exit codes and usage errors
- the `allow.sh` split
- the manage.md wiring per caller
- pre-existing tests

## Diagrams

- A component flowchart: manager, REPO.md, script, scratch checkout, GitHub, origin, and agent.
- A read/act/record flowchart of the order of operations and every exit.

## Lint

`ticket-lint.py --graph ... --spec ... origin/main`: one error on the first run, a missing invariant (fixed). On the second run it printed nothing and exited 0. This is a high ticket, so the spec-gate checklist pass is skipped and spec-gate runs.

## Open questions

none

## Overlap

ENG-122 edits the Subagents launch-rule paragraph of `commands/manage.md`. This ticket edits Rebases and its cross-references only, so there is no dependency (unchanged from re-spec 1).

## Branch work

None exists; nothing to keep.
