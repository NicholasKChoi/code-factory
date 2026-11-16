# ENG-032 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-032-prune-merged-openprs.md (lint clean)

Summary: Chore, component commands, Milestone none, Priority low, Risk standard (not low: it edits
commands/manage.md, which the "Rules agree across agents" invariant guards). About 6 lines of prose in
manage.md run step 0.4 and the Recorded PR head paragraph, plus a CHANGELOG line. No code, script, or
migration (the optional `openPRs` key already exists; no format change). The ticket says step 0.4 removes
the `openPRs.<PR>` entry (`headSha`, `rerunTally`) of a PR found merged or closed. It also makes the
"fill absent headSha" rule skip merged PRs and has the implementer grep for other statements about
`openPRs`. The only other readers found were the milestone.md initial value and the historical migration 006; neither needs a change.

Closed-unmerged PRs are included with merged ones, since both leave `openPRs` stale. This extends the backlog item by a small step.

Diagrams: none (single-component, prose). Open questions: none. Overlap with other tickets: none found.
Not over 400 lines and needs no design.
