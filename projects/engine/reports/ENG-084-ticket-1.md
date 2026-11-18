# ENG-084 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-084-designer-target-occupants.md

Summary: Chore, component agents, Milestone none, Priority medium, Risk standard (invariant-adjacent: Rules agree across agents). About 15 lines of prose. No dependencies. On merge: none. The ticket adds to `agents/designer.md` a rule that, for each name-addressed target, the design enumerates what can already be there (nothing, same-kind occupant, different kind or legacy layout, stale leftover, concurrent creator, name readable two ways) with a Behavior rules row each. A matching "Check before reporting" line is added. Other statements of the designer's checklist (`agents/planner.md` and any others found by grep) are aligned. Criteria cover the Write rule, the check, cross-agent consistency, generic wording, tests unchanged, and a CHANGELOG entry.

Evidence used: the cited re-specs are grounded in ENG-003 spec-gate 2 (gap 4: task path as file or symlink, source dir kinds, `origin/` ambiguity). The discovery report path named in the item is at `$FACTORY_DIR/discovery/standalone-2026-11-17-4.md`, not under `reports/`.

Diagrams: none (single-component, no diagram required).
Open questions: none.
Overlap: issue #42 (BACKLOG line 6) also edits `agents/designer.md`; kept out of scope here, so the two can merge in either order but touch nearby text.
Lint: `ticket-lint.py` passed with no output. No scratch checkout made.
