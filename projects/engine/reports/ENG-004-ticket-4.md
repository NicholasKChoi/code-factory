# ENG-004 ticket report 4 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-004-checkout-sh-scratch-and-clean.md

ENG-004 "Add scratch and clean to checkout.sh" (component scripts, ~200 business-logic lines, depends on ENG-003, Risk high) was re-specced to match the amended design/M1.md Contracts "Edge rules" and the `scratch` table's "listed task branch source" row. Scope item 2 now states that a listed task branch's source is `<root>/<branch>` only when that path is a `task`-tagged clone. A scratch clone, an untagged clone, a plain dir, a file, or a symlink at that path counts as absent, and the source falls through to `origin/<branch>`. A legacy worktree at that path for any listed branch exits 5. That check runs with the args before any change, so it comes before a leftover at `<root>/<name>` is judged or removed. Three criteria are tagged `(respec 3)`:
- the existing source criterion now says the clone must be tagged `task`
- a new criterion covers falling through to origin for each non-task kind (exit 3 when origin also lacks the branch, and no exit 2)
- a new criterion covers the legacy worktree exiting 5 before any change: an own-project leftover stays in place, no tmp dir is made, and the legacy branch is listed second

The flowchart edge label is updated, and a `## Re-spec 3` section is appended. Nothing else changed. `ticket-lint.py` reports no errors (rc 0).

- Diagrams: the existing crosses-components flowchart (one edge label updated) and the clean read/act/record flowchart (unchanged).
- Open questions: none.
- Overlap: none new. ENG-003 owns the shared source rule. This ticket reuses it, and ENG-003's ticket must hold the same rule for `fetch` and `task`'s `<base>` (not checked here, out of this delta).
