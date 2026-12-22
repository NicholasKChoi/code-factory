# ENG-290 spec-gate report 6

Base: origin/main (fetched). Ticket: tickets/ENG-290-port-agent-phase.md. ticket-lint exits 0: only sibling-overlap warnings (rebase friction across M7 port tickets editing drive-loop.sh, test_drive_loop.py, and allow-coverage; each ticket edits different lines) and two review-only warnings on criteria 8 and 9, which are text (docstring, comments) and may be reviewer-confirmed.

## Check
1. Grounded scope. `scripts/agent-phase.sh`, `plugin.py` (`script_cmd`), `drive-loop.sh` comments (lines 29, 35, 249), and `test_drive_loop.py` `session_hooks` (line 1055), `GUARDS`, `script`, `py_form` and `make_missing` all exist. `agent-phase.py` and the model files are marked new.
2. Testable criteria. Each names a test or mutation. Re-spec 2 closed the earlier gap: the PluginUpdateTest helpers and four tests are named, with the stub rule and a criterion. I searched tests for `agent-phase` and found only `test_agent_phase.py`, `session_hooks`, and `GUARDS`/helpers, all covered. `modelcheck.py` `BASE_NAMES` lists the name for the model base and is unaffected.
3. Open questions. none.
4. Invariants. Listed and consistent.
5. Contracts. `script_cmd(name, *args)` and its `FileNotFoundError` behavior match `plugin.py` at the base.
6. Size. About 40 LOC, with ENG-289 as a dependency (lock.py).
7. Diagrams. Present.
8. Decisions. Agree with the M7 design.
9. On merge. `none`.
10. Risk. `standard` is right: non-blocking hook, no criticalPaths symbol.
11. Docs. Only the drive-loop.sh comments name the `.sh`, and Scope covers them. No prompt, doc, README, or bot site names it.
12. Input validation. Two fields are read; hand parsing is fine.
13. Correct as written. The quoted `.sh` behavior matches the heredoc (`-n` test, `except (ValueError, KeyError, TypeError)`, 120 cut, `|| exit 0`). The `RecursionError` case is real at the base.
14. No throwaway work. The later drive-loop port replaces the file, but this ticket edits only comments.
15. Unverified assumptions. Listed.
16. Hotspots. Does not apply (`standard`).
17. Rule exceptions. None added.

## Notes
- Dependency ENG-289 supplies the `lock.py` that the docstring and `test_agent_phase.py` LOCK helper rely on. It must integrate first; the Depends-on field says so.
- Sibling M7 port tickets touch the same `test_drive_loop.py` helpers; expect rebase friction, not a spec gap.

## Verdict
verdict: READY
