# ENG-255 spec-gate (report 4)

Read at origin/main. ENG-246 is not integrated and has no branch tip, so `scripts/state.py` was judged from the ENG-246 ticket Scope. `ticket-lint.py` printed warnings only: sibling-overlap with ENG-251 to ENG-257. None of those tickets edits this ticket's manage.md sections, `acceptance_launch`, `choose_model`, or `create_log`, so there is no throwaway work. The overlap is textual merge conflict only.

All six gaps in report 2 are closed by Re-spec 1, which I checked against the code at origin/main:

- **Ticket input.** The ticket input is now `new|mechanical|other`. The `choose_model` mapping gives `mechanical_only=False` to `other` (opus), so `choose_model("ticket", ...)` still returns opus.
- **`log_name`.** `run-pass.py` keeps `log_name` importable.
- **Run-log create.** The importable create is header-free, and the driver keeps its own header (`mark_dirty`, `start_status`, `log_buffer`).
- **Diff target.** `gate-skip.py` diffs to the row's `branchTip`, with a test for HEAD differing from the tip.
- **Harness without a path.** A harness whose first token has no `/` gives `run default`, and rule 3 is a substring match.
- **Criteria 1 and 4.** Both cite the Scope table and the driver's behavior, with no function names.

## Notes

- Tests the change touches, as the ticket's "implementer lists every test it edits" rule already covers:
  - `tests/acceptance/test_run_pass.py` `test_skips` (skip log line).
  - The cases that reach an acceptance-test launch, which meet `no-harness` unless the scratch REPO.md pins `acceptanceHarness`.
  - `test_names_sort_by_second_then_counter` (calls `log_name` on the driver module).
  - The `choose_model` table test.
  - `test_every_name_taken_is_a_driver_error`.
- Docs sweep (item 11): every stale statement found is in Scope. These are `commands/manage.md` Gate order (about line 852), Lean (line 1105), the Risk and model choice, Owner answers, Re-spec route, and Run log sections, the `scripts/run-pass.py` docstring (line 74) and the skip log line (line 1053), and `docs/guide.md` line 260. `agents/`, `pipelines/`, `references/`, `templates/`, and `README.md` hold no stale statement.
- Item 17: the script contains the "never skip" exception, and the ticket points manage.md at it. No further statement of the rule exists in `agents/`, `commands/`, `pipelines/`, or `references/`.
- Item 16, hotspots, each with a failing test named in the criteria:
  - Gate order (criteria 5, 6, 7).
  - HEAD versus `branchTip` (criterion 8).
  - Override against flags (criterion 3).
  - Resume choice (criterion 10).
  - No-clobber create (criterion 11).
  - The driver's fail-toward-run on a decision error (criterion 12).
- Criterion 13 on the manage.md prose is review-checked. That is allowed because the text is not runnable. The byte-reduction criterion is a recorded measurement.

## Verdict
verdict: READY
