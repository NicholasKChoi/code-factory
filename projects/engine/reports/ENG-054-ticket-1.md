# ENG-054 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-054-auto-merge-callers-not-auto-merged-line.md (lint clean)

Bug, commands, standalone, Priority standard, Risk high (adjacent invariants "Merging stays gated" and "Rules agree across agents"; it changes what blocks a merge). About 25 lines of prose in commands/manage.md, no dependencies.

Cause: Auto-merge lists three callers but fixes the decline line form only in the open-PR pass step 5. Batch gate step 5 and babysit GREEN log free-form. The open rule closes only stale-body lines, so their lines stay open and the open-PR pass never re-checks the PR.

Fix: one `needs-you: #<n> not auto-merged: <reason>` rule under Auto-merge for all callers. That line is never open, which answers the backlog's "is it ever open" as "never". Human-stops, stale-body lines, and owner-decision lines keep blocking.

The fix is prose only, so the criteria are three input scenarios plus an implementer record of the base and changed prose.

Diagrams: none. Open questions: none. No overlap with open tickets; ENG-049 is integrated, and this extends its open-PR pass rule to the other callers.

Scratch checkout: none was made.
