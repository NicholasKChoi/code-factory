# ENG-084 spec-gate 2

**Verdict: READY**

Checked at origin/main.

- Grounded: `agents/designer.md` has the Write bullet (line 34-37) and the Check before reporting line (80-81). `agents/planner.md:38` and `templates/DESIGN.md:37-38` restate the list. `agents/spec-gate.md` and `references/common.md` do not restate it, so Scope's "where they restate" clause correctly leaves them untouched.
- Tests: grep of `tests/` and `bot/tests/` finds no reader of designer.md, planner.md, DESIGN.md or "Behavior rules". The existing-tests statement is a rule, not a list.
- Invariants: "Rules agree across agents" (Paths agents/**, commands/**, pipelines/**, references/**) is named and the criteria support it.
- Risk standard: no criticalPaths entry or strong-model trigger touched. Prose only, so no untested-hotspot item applies.
- No open questions. Dependency none. ENG-090 depends on this ticket and edits the same file, so there is no throwaway overlap.
- On merge none; CHANGELOG criterion present; no input validation or unverified assumptions apply.

## Notes (non-blocking)
- `templates/DESIGN.md:37-38` restates the checklist in a comment but is not named in the Scope bullet or in the acceptance criterion 3 (which lists agents, commands, pipelines, references). Scope's grep instruction covers it. The implementer should update it too so the template comment matches.
- Scope does not list `CHANGELOG.md` as a file; only the criteria do. The implementer adds it per CLAUDE.md.
