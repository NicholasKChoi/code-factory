# ENG-309 spec-gate report

Read at origin/main (fetched). `ticket-lint.py` printed two warnings and no errors:
- `sibling-overlap` with ENG-312: ENG-312 is `ready`, has no dependencies, and edits only the guide's "Where state lives" section. ENG-309 edits the flow diagram node, the "run it by hand" line, and the Lean bullet. The sections differ, so parallel work is fine. Only a text conflict at merge is possible.
- `loc`: 700 against the ~400 guideline. The estimate says why (one state machine) and stays under 800, so I accept it.

## Notes
- Item 4's rule already covers these sites, but they are not named:
  - `tests/acceptance/test_drive_end.py:51` (a comment naming `drive-loop.sh`).
  - `scripts/lock.sh` header lines (ENG-289 handles these in its own port).
  - `scripts/pass-context.sh` and `scripts/run-pass.py:58` (prose says "drive-loop", not `.sh`; run-pass.py needs no change).
  - `tests/acceptance/test_plugin_callers.py:317` (builds the `drive-loop` file name per form).
  - `tests/acceptance/modelcheck.py:27` (the script list, ENG-307's).
  Because the implementer re-runs the search, none of these is a blocker. Naming `test_drive_end.py` and `test_plugin_callers.py` would save a pass.
- Criterion 78 tests only SIGTERM during a session. Scope also promises SIGHUP and SIGINT; a table row per signal would cover it.
- ENG-307 is `needs_spec` and ENG-308 is `draft`. Both are listed in Depends-on, so ordering holds.
- Item 17 (rule exceptions): the ticket adds none against a rule stated elsewhere.
- Item 14 (throwaway work): no overlap with another open ticket.
- Item 12 (input validation): no new trust-boundary input.

## Spec gaps
- Unverified assumptions - the list omits the `claude` CLI behaviors the happy path relies on and tests can only fake: the stream-json event shapes that the three stream-summary functions and `add_cost` parse, and the usage-limit message text ("resets 3pm", "resets Dec 21, 3pm") that `limit_reset` reads. An implementer would treat the test stubs' stream format as ground truth - add both to Unverified assumptions (state the shapes and text the stubs mimic, taken from the `.sh` heredocs and `test_drive_loop.py`).
- Acceptance criteria 84 (restart) - the criterion checks that the flock is free at the re-exec but not that the manager lock is released before `os.execv`. Scope says the exec follows the manager-lock release, and a loop that execs while still holding the manager lock would start a second loop that can't acquire it. This is a high-risk hotspot that no test pins - add to criterion 84: at the moment the second run starts, the manager lock is free (the stub reads the `lock.py` state), and a mutation that execs before release fails. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1
