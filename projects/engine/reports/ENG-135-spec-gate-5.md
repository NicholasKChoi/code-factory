# ENG-135 spec-readiness gate (report 5)

Ticket: tickets/ENG-135-loop-start-discovery-drained.md (risk high, re-spec 2). Read at origin/main 31547f6.
ENG-133 (in_progress, not integrated) judged from its ticket text. `ticket-lint.py`: no errors, no warnings.

## Verdict: READY

## Checks of note

- Prior gaps closed: the discovery scanner group checkpoint and the `pass-context.sh` `discovery` unit are
  dropped (owner confirmed; design M3 row 342 does not list a discovery unit, so no design edit needed), so
  no cap-rule exception remains (item 17). Flock window, lock owner, `DRIVE_PASS`, manager lock release on
  three paths, and no pass-cap line after `noplugin` each have a failing-test criterion (item 16).
  "No owner answer is lost" is named as adjacent (item 4).
- Grounding verified at base: `next.sh` rule 4 and the lean `drained` and `wait` regexes behave as the
  ticket describes (`^- (?!\()` vs `TAG`); `pass-context.sh` lists `discovery` in its table, usage and
  accepted-unit check; `manage.md` lines 203-204 hold the unit; `test_pass_context.py` `UNITS` holds
  `discovery`; `LeanLoopTest.test_lean_loop_stops_after_one_unchanged_pass`, `assert_lock_free`, and
  `discovery_off` exist. `discovery.sh due` on a factory with no `REPO.md` exits 2 (run in a scratch copy).
- Existing tests: `test_lean_reads_a_non_leading_tag`, `test_lean_defers_milestone_record_and_debug`, and the
  other lean-drained tests keep `drained` under the new conditions (their bullets are tagged or absent).
  `test_rerun_handoff_releases_output` wraps `flock` and triggers on the first flock call after the counter
  reads 1; the discovery flock is taken before any pass, so it does not trip it.

## Notes (non-blocking)

- ENG-133 is not integrated; Scope depends on its `run_claude`, `summarize`, and stub. If ENG-133's tip
  changes those names, rebase this ticket's Scope text onto it.
- The implementer should confirm that `test_rerun_handoff_releases_output`'s flock stub still sees the
  loop's release as the first flock after pass 1 once the loop-start discovery flock is added (it should,
  as the discovery flock is released by fd close, not a `flock` call).
