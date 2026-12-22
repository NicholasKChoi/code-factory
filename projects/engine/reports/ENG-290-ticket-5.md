# ENG-290 ticket report 5 (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-290-port-agent-phase.md

Folded in the one [mechanical] gap from spec-gate-4:
- Scope item 3 now names the `PluginUpdateTest` helpers in `tests/acceptance/test_drive_loop.py` (`script`, `make_missing`) and four tests (missing at start, removed during debounce, lock/guards in either form, per-session hook build). It states the stub rule: a resolved name whose live form is only `.py` writes its own `.sh` stub in the copy where it needs the `sh` form, and the expected `agent-phase` hook command is the `.py` form.
- New criterion `(respec 2)`: these tests pass with only `agent-phase.py` in the plugin copy.
- Appended `## Re-spec 2 - 2026-12-22`.

Lint: no errors. Warnings: many `sibling-overlap` with other M7 port tickets (rebase friction only, as spec-gate noted; they edit the same comment sites and test files, and each applies the same stub rule), and two `review-only` warnings on docstring and prose criteria (text, so review-checked is correct).

Diagrams: unchanged (one flowchart). Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-290-port-agent-phase.md
risk: standard
questions: 0
