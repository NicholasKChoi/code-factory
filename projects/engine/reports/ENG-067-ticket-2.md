# ENG-067 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-067-standalone-ticket-stage-same-file-serial.md

## Summary

ENG-067, "Write standalone and docs tickets that touch the same file one after another". Chore, component pipelines, Milestone none, Risk standard, about 40 lines of prose (pipelines/standalone.md, pipelines/docs.md, commands/manage.md, agents/ticket.md, CHANGELOG.md), Depends on none. All four spec-gate gaps and both notes are folded in, along with the manager's decisions:
1. Overlap found while exploring: the agent writes no ticket and the manager adds no row, then relaunches it after the sibling's agent finishes, passing the sibling's ticket path.
2. One order, stated the same way in both pipeline files: standalone items first, then docs items, each in BACKLOG.md order.
3. An item that names no file is a barrier. It waits for every item ahead of it, and every item behind it waits for it.
4. agents/ticket.md reads a draft sibling's ticket file (it has no branch), takes the changed code's end state from that ticket's Scope and everything else from origin/<base>, and sets Depends on when both tickets change the same section. That makes its task wait until the sibling is `integrated`.

Scope also makes manage.md's "Launch parallel agents together in one message" rule name the ticket stage's same-file ordering as its exception. There are 12 criteria; 7 are new or changed and tagged (respec 1). They cover these scenarios: same file, different files, standalone vs docs order, no-file barrier, overlap relaunch, sibling dependsOn, manage.md agreement plus the exception, the agents/ticket.md sibling read, and the unchanged milestone and debug pipelines, CHANGELOG, tests, and invariants.

## dependsOn and graph.sh

The ticket proposes that a later sibling's row gets `dependsOn=<sibling id>`. I checked this: origin/main scripts/graph.sh `add` does not validate dependsOn. In a scratch graph, adding a draft Milestone none row with dependsOn pointing to another draft none row worked. No script change is needed. standalone.md `## delivery` already holds such a task until the sibling is `integrated`.

## Checks run

- `git grep 'in parallel'` at origin/main over commands, pipelines, agents, and references finds the ticket-launch wording only in standalone.md and docs.md (plus milestone.md, which is out of scope). This matches Scope.
- ticket-lint: clean.

## Diagrams

None (single component, outside the core control loop).

## Open questions

None.

## Overlap

ENG-068 also edits agents/ticket.md (the Write section, a different section from this ticket's) and will depend on ENG-067. The ticket records this. Nothing is thrown away, but expect a small rebase.
