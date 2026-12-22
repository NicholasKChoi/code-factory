# ENG-292 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-292-port-agent-cap-guard.md`

Summary: "Port agent-cap-guard to Python", component scripts, Feature, M7, Risk standard (no criticalPaths file; the guard is a hook, not a listed symbol), about 70 LOC. Depends on ENG-264, ENG-266, ENG-268, ENG-271, ENG-291. Scope follows the port recipe: model plus model test on the live `.sh` (usage-over, context-over, both over, the eight denied agents with and without the `code-factory:` prefix, look-alike names allowed, fail-open inputs), the `.py` calling `usage-cap.py` and `pass-context` through `script_cmd`, and the caller switch: `commands/manage.md`, header comments in `drive-loop.sh`, `usage-cap.py`, and ENG-271's `agent-foreground-guard.py` docstring (the one ENG-271 left for this port), `test_agent_cap_guard.py`, and `test_drive_loop.py` `session_hooks`. Then delete the `.sh`. No output line or parser names the script (searched), so the Q1 rule needs no message edit. Criteria include a byte comparison of the deny line against the archived `.sh`, the usage-before-context order, and fail-open on callee errors.

Diagrams: none (single component, no core loop change).

Open questions: none.

Lint (`ticket-lint.py --graph ... --spec`):
- `depends: ENG-291 has no graph row`. ENG-291 is a plan edge (row AA, written in parallel), and the manager adds the row.
- Many `sibling-overlap` warnings stand: `commands/manage.md` and `commands/upgrade.md` are hub files (the plan's hub-conflict rule), and `drive-loop.sh` and `test_drive_loop.py` overlap other ports only in header comments or the `session_hooks` helper. Those are mechanical conflicts the rebase agent resolves. The ENG-271 edge covers the shared `session_hooks` and foreground-guard docstring, and the ENG-291 edge covers the `agent-cap-guard.sh` call line.

Overlaps with open tickets: no deleted-code overlap. This ticket edits ENG-271's `agent-foreground-guard.py` docstring and `session_hooks`, so it depends on ENG-271.

Scratch checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-292-port-agent-cap-guard.md
risk: standard
questions: 0
