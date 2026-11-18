# ENG-090 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-090-designer-trace-caller-arguments.md

Summary: Chore, component agents, Milestone none, Priority medium, Risk standard (adjacent invariant "Rules agree across agents"), about 12 lines of prose. Depends on ENG-084 (same file). Adds to `agents/designer.md` a Write bullet (for each new or changed contract, list every caller and the inputs each has; a caller lacking one gets an optional-input rule or a named caller change; callers found by reading code, including pre-state paths) and a matching "Check before reporting" line. `agents/planner.md` and other restatements of the rule list are updated only if they restate it, in the wording ENG-084 leaves. CHANGELOG entry required. Criteria cover the rule, the check line, cross-agent agreement, generic wording, ENG-084 text left intact, tests and lint, changelog.

Diagrams: none (one-line "no diagram required").
Open questions: none.
Overlap: ENG-084 edits the same sections of `agents/designer.md` and possibly `agents/planner.md`; resolved via Depends on.
Notes: The discovery item cites "the Engine prompts check in REPO.md"; REPO.md has no such section, so the ticket does not touch it. The common.md `PROJECT_DIR` contradiction is already fixed at the base. Lint passed with no errors. No scratch checkout was made; read at origin/main after fetch. No runnable criteria commands, so none to check.
