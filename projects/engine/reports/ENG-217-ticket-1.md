# ENG-217 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-217-own-code-defects-block.md

Summary: Chore (type unchanged), component agents, standard risk, ~15 lines of prose, Depends on ENG-213. Adds a Bar paragraph to `agents/review.md` (a reproduced defect in a line the diff adds or changes is a blocking `correctness` finding; direction adds `criterion: new:`) and rewrites the `agents/implementer.md` Implement bullet and Out-of-scope findings report bullet (fix defects in own code with a test and list them; only untouched code is out of scope). Deviation from the issue text: the implementer does not add `(impl)`-tagged criteria, because ticket-lint accepts only `(rework|respec N)` tags; it reports the fix instead.

Depends on ENG-213 because it edits the same Bar and Report back sections of both files. ENG-216 touches only `agents/ticket.md`, no overlap.

Diagrams: none (single-component, one-line sentence). Open questions: 0.

Lint: one warning, `sibling-overlap` with ENG-214 on `commands/manage.md`. It stands: ENG-217 only names manage.md in the searched-sites line (it stays true, no edit), so the two can run in parallel.

Self-check (common.md): not run as the verdict block is the check below.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-217-own-code-defects-block.md
risk: standard
questions: 0
