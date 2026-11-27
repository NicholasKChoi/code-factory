# triage-research-5: GitHub issue #218 backlog triage (frame depth)

Question: how to file the untagged backlog item "route state-dir-only docs items to a state commit instead of a ticket and PR".
Source: discovery/standalone-2026-11-26-1.md item 4 (not read at frame depth; taken from manager's text).

## Options
- A) standalone bug - treat as a defect in docs intake - it is not a defect; it is a requested behavior change.
- B) standalone chore - small fix - touches manage.md intake and the docs agent contract, so larger than a chore.
- C) debug: cause unknown - n/a, cause is known.
- D) milestone - plan as workflow change - cost: a milestone for a low-priority item; fits scope (two prompt files, a contract).
- E) docs - it is about docs items, not a docs change itself.
- F) drop - saves cost; loses a real overhead reduction (ticket+PR for state-only edits).

## Recommendation
D) milestone (scanner agrees): it changes the docs agent's contract and manage.md intake, a workflow change. Priority low, blocks nothing.

## Unknowns
Source item and files not opened (frame depth). Whether a standalone chore would suffice is unverified.

## Board item

## Q?: File "state-dir-only docs go to a state commit" as a milestone?
kind: decision
blocks: nothing
options:
A) Milestone: plan it as a workflow change, priority low (recommended)
B) Standalone chore: just do it as one small ticket
C) Drop it: not worth the work
body:
- Why you: only you can say whether this is worth planning work; nothing waits on it.
- Idea (GitHub issue #218): when a docs request only edits project notes outside the code repo, commit it directly instead of opening a ticket and PR. Saves a ticket and PR per such item.
- It changes how the manager takes in docs requests and what the docs agent is allowed to do, so it is a workflow change, not a bug fix.
- Recommendation: A, priority low. B is cheaper but under-scopes a contract change.
- If you do not answer, it stays on the backlog untagged.
