# ENG-250 ticket report (7), Re-spec 3

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md

Folded in the two [mechanical] gaps from spec-gate report 6 as `(respec 3)` criteria:
- Unwritable sync-record path (for example `worktreeRoot` a plain file): `order` exits 2, empty stdout, stderr names the file, recording `gh` stub called zero times, and a later `members` exits 2 for lack of a record.
- A table-driven membership test: a row per path (new, update, skip) times each `leave` reason Scope gives it, plus one row for a base-only branch shared by two updates (a single `base-only` line) and one for an update whose `<base>` is its base-only dependency's branch.

Appended `## Re-spec 3`. No Scope change. Both criteria test cases that already differ from the base, since `batch.py` is new.

Lint: exit 0, no errors. Warnings left standing: sibling-overlap with ENG-249, 252 to 255 (hub files, accepted in spec-gate report 6; ENG-247 is covered by Depends on); LOC 430 (the estimate says why it is one unit); review-only on the two prose criteria (89 and 90), which are text no test can run.

Diagrams: unchanged (the control-loop flowchart). Open questions: 0.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-250-batch-py-batch-gate-step-1.md
risk: high
questions: 0
