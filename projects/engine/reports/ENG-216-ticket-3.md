# ENG-216 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-216-ticket-visual-criteria-name-property-and-mechanism.md

Fixed the spec-gate gap: Scope no longer claims `agents/spec-gate.md` states the visual-state rule. It names `agents/acceptance-test.md` and `agents/review.md` as the statements to check for agreement (edit only on disagreement; `references/common.md` unedited; spec-gate gets no rule). Criterion 4 tagged (respec 1). Re-spec 1 section appended.

Depends on: kept none. No open ticket touches `agents/ticket.md`; the graph row's ENG-213,ENG-214 came from a broad `agents/` match and should be dropped when ticket-deps.py reruns on the exact file names.

Lint (`--graph`, `--spec`): two sibling-overlap warnings stand, with ENG-217, on `agents/review.md` and `references/common.md`. This ticket only reads those files and edits one line only if it disagrees with the new rule; ENG-217's edits are separate prose, so they can run in parallel. Overlap with ENG-213/ENG-217 may still make the manager serialize them; the manager decides.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-216-ticket-visual-criteria-name-property-and-mechanism.md
risk: standard
questions: 0
