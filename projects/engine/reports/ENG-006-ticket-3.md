# ENG-006 ticket report 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-006-rewrite-checkout-statements.md

Summary: ENG-006 "Rewrite every checkout statement in the prompts and docs for clone-based checkouts" (Chore, agents, M1, ~150 changed lines of prompt text across ~20 files, depends on ENG-003, ENG-004, ENG-005). Re-spec 2 applies only the design/M1.md amendment to the manage.md Prompt-statements row. A `checkout.sh` exit 5 or a migration 005 `normal-shell:` line is now a handoff to the owner that names both `/code-factory:upgrade` and a `checkout.sh convert` rerun. The rerun is the fix for a legacy worktree that `convert` skipped after the state reached version 5, where an upgrade alone has nothing left to do. Changed:
- Scope item 2's legacy note.
- Scope item 2's `legacy worktree` kept-reason sentence ("same handoff as exit 5").
- Scope item 2's leftover-remove exit-5 wording ("the legacy handoff below").
- The manage.md Checkouts criterion, now tagged `(respec 2)`.

Nothing else changed. The common.md scope and criterion are unchanged ("blocked with its message, 5 pointing at upgrade") because the design's common.md row is unchanged, and the exit 5 message itself names both commands. A `## Re-spec 2 - 2026-11-14` section was appended. ticket-lint passes with no errors.

Diagrams: unchanged (component flowchart and checkout lifecycle state diagram).

Open questions: none.

Overlap: none new.
