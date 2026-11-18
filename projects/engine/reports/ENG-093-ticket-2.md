# ENG-093 ticket report 2

Wrote `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-093-proof-check-skipped-on-stopped-batch.md`. Lint passes.

Chore, component commands, Milestone none, Priority low, Risk low, about 10 lines of prose, no dependencies, On merge none. Scope: add to `commands/manage.md` Batch gate step 2, Proof check, that a batch stopped by a failed simplify rebase (or a failed fetch or rebase in the relaunch) runs no proof check, so stop wins over `relaunch`; add one CHANGELOG `## Unreleased` bullet. Criteria: Chore with no script or test changes, the manage.md statement without contradicting Exit 3 and Exit 4, the CHANGELOG bullet.

Invariants: "Rules agree across agents" (matched by lint on `commands/manage.md`).
Diagrams: none (single-component line). Open questions: none.
Overlap: none with ENG-092, ENG-094 (scripts/simplify-proof.sh, kept out of scope), or ENG-095. The existing ticket-1 report for this id concerned a different item and wrote no ticket.
