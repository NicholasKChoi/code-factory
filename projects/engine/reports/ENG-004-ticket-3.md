# ENG-004 ticket 3 (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-004-checkout-sh-scratch-and-clean.md

## Summary

ENG-004 "Add scratch and clean to checkout.sh", component scripts, ~200 business-logic lines, Risk high, depends on ENG-003. I folded in the three blocking gaps and the notes from spec-gate 2. `ticket-lint.py` passes with no output.

- **Gap 1 (graph read failure):** Scope item 3 now says step 1 reads every graph and archive file before anything is removed. If `graph.sh` fails on any file, `clean` writes a `checkout.sh: ` message naming the file to stderr, exits 1, and removes nothing, tmp dirs included. A new `(respec 2)` criterion covers it: one project's TASK-GRAPH.md has no `| id |` header, and a removable task checkout plus an own-slug tmp dir both survive. I confirmed in `scripts/graph.sh` at origin/main that a file with no header fails with exit 1 ("no table header starting with | id |"). The clean flowchart gained that exit edge.
- **Gap 2 (`.git/worktrees`):** In every case the code repo's refs and config stay unchanged. Cases that build no legacy worktree also assert that `.git/worktrees` is absent. Legacy cases assert that the worktree's admin dir is unchanged and that no other entry appears there.
- **Gap 3 (argument order):** I dropped the "fetched in argument order" sentence. The exit-3 criterion already covers a listed branch that does not resolve.
- **Note (output shape):** Scope now states what `graph.sh list` prints: the id first, then tab-separated fields, with an empty cell kept as an empty field. It also warns that a `read` with a tab `IFS` collapses empty fields. In the empty-branch criterion, the test row has an empty branch and a live status, and a checkout whose path equals that status string. That checkout must print `kept (no graph row)`.
- **Note (archive status):** Scope says an archive row counts as retired whatever its status. The archive criterion adds the case of an archive row whose status is not a retired one.

## Diagrams

The scratch data-flow flowchart is unchanged. The clean read/act/record flowchart gained the graph-failure exit edge.

## Open questions

none

## Overlap

None with ENG-005 or ENG-006, per spec-gate 2.

## Not folded

The gate's notes on a missing `<root>`, the bare-local-branch exit code, and re-checking inline helpers once ENG-003 lands need no ticket change. The gate already says they are fine as written or should be re-checked when ENG-003 has a branch.
