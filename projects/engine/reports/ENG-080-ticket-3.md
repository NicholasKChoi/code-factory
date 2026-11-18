# ENG-080 ticket report (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-080-backlog-intake-dedupe.md

ENG-080 "Match new backlog findings to existing items by file and symbol": a standalone Chore in the commands component, Risk low, about 30 lines of prose, no dependencies, On merge none. Lint passes (exit 0). All three spec-gate-2 gaps are folded in:

1. Invariants is now `Rules agree across agents`. A new criterion (respec 1) requires every statement of the backlog or discovery cover test under agents/, commands/, pipelines/, and references/ to agree with the Backlog intake rule.
2. agents/discovery.md (the opening paragraph, "skip anything they already cover") is in Scope.
   - It points at the Backlog intake match rule and reads the open tickets' title and Scope, not titles only.
   - QUESTIONS.md stays a separate skip source for the discovery agent only, compared by the same rule. Backlog intake does not read QUESTIONS.md.
   - The grep in Scope and criterion 3 now searches for "already cover" and "covers it". Unrelated "covers it" hits at the base (agents/acceptance-test.md, agents/suite.md, agents/tech-lead.md) are named as examples to leave alone.
3. The match rule is now a list of cases, and criterion 2 restates the outcome of each:
   - Same file and at least one shared symbol, with several symbols allowed: match.
   - Same file with no shared symbol: filed.
   - A finding that names a symbol against an item that names only the file: filed.
   - A finding that names only the file against an item that names a symbol in it: filed.
   - Both name only the same file: match.
   - No shared file, or the finding names no file: filed.
   - Items that name several files are compared file by file; a match on any one file is enough.
   
   The compared text is the whole bullet for a backlog bullet, the title and Scope for a ticket, and the title and body for a board item. Following the gate's note, the "add evidence" edit applies only to BACKLOG.md bullets; tickets and board items are never edited.

Grep check at origin/main: "already cover" matches commands/manage.md Backlog intake, pipelines/discovery.md step 2, and agents/discovery.md, which matches what Scope expects before the change.

Diagrams: none (the change stays in one component and outside the core control loop).

Open questions: none.

Overlap: none found. No branch exists yet, so no branch work is affected.
