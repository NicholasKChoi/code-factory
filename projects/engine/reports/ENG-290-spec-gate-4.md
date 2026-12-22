# ENG-290 spec-gate report 4

Read at `origin/main` (fetched). ENG-289 (a dependency) is not integrated and has no branch tip, so I read its ticket for the `agent-phase.sh` header and call edits it makes. Lint ran: no errors. Its warnings are sibling-overlap with other M7 port tickets (they edit the same comment sites, `test_allow_coverage.py`, and `test_drive_loop.py`, and rebase onto each other) and two review-only warnings on the docstring and prose criteria, which are text a test cannot run.

## Check

1. Grounded scope. `scripts/agent-phase.sh`, its heredoc, `drive-loop.sh` lines 29, 35, 157 and 249, `test_agent_phase.py` (`SCRIPT`, the `bash` call, `LOCK`), and `test_drive_loop.py` `session_hooks` all exist as described. `scripts/plugin.py` exists at the base, so the gap from report 2 is fixed.
2. Testable criteria. Every criterion names a test or a model. One test dependency is missing from Scope (gap below).
3. Open questions. None.
4. Invariants. Stated, with reasons.
5. Contracts. `script_cmd(name, *args)` raises `FileNotFoundError` and prefers `.py`. Both match `plugin.py` at the base.
6. Dependencies and size. About 40 LOC. ENG-265 is a transitive dependency through ENG-266.
7. Diagrams. Present.
8. Decisions. Match the M7 design.
9. On merge. `none`.
10. Risk. `standard` is right: `agent-phase` is not on `criticalPaths` and the hook is non-blocking.
11. Docs. Only the `drive-loop.sh` comments name `agent-phase.sh`, and Scope covers them.
12. Input validation. The payload has two read fields, so hand parsing is fine.
13. Correct as written. The heredoc quotes are right. `RecursionError` escapes the `except (ValueError, KeyError, TypeError)`, and the `.sh` then exits 0 through `|| exit 0`. Criterion 4 carries that over.
14. No throwaway work. ENG-309 ports `drive-loop.sh` later, but this ticket edits only its comments.
15. Unverified assumptions. Listed.
16. Hotspots. Does not apply (`standard`).
17. Rule exceptions. None added.

## Notes
- Many sibling M7 port tickets (ENG-291, 292, 293, 307, and others) edit the same `drive-loop.sh` comments and `test_drive_loop.py` guard sites. This is rebase friction, not a spec gap.
- The docstring criterion is reviewer-read. That is fine because the docstring is text.

## Spec gaps
- Scope item 3 (Tests) - the rule "every test that names `agent-phase.sh`" misses the `PluginUpdateTest` helpers in `tests/acceptance/test_drive_loop.py`, which build the file name from `GUARDS`/`RESOLVED` and `script(name)` (always `<name>.sh` for a resolved name) and do not name `agent-phase.sh`. Once the `.sh` is deleted these break:
  - `test_a_script_missing_at_start_stops_the_loop_loudly`: `make_missing("agent-phase")` does `os.remove` on a `.sh` that is not in the copy, so it raises `FileNotFoundError`.
  - `test_a_script_removed_during_the_debounce_runs_no_session`: it removes the `.sh` that does not exist, so the loop never sees a missing script.
  - `test_lock_and_guards_serve_in_either_form`: the `sh` and `neither` forms for `agent-phase` have no `.sh` to remove.
  - `test_guard_hooks_are_built_per_session`: `hooks()` expects `bash <script>.sh` for every guard but the swapped one, so the `agent-phase` command is wrong.

  An implementer would guess how these rows handle a resolved name that now has only a `.py`. The `lock` ports (ENG-289) and `agent-cap-guard` (ENG-292) hit the same helpers. Fix: add these four tests and the `script`/`make_missing` helpers to Scope item 3. State the rule: a row for a resolved name whose live form is only `.py` writes its own `.sh` stub in the copy (as `py_form` writes a `.py` stub) wherever it needs the `sh` form, and the expected `agent-phase` hook command is the `.py` form. Add a criterion that these tests pass with only `agent-phase.py` in the plugin copy. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
