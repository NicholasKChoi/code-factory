# ENG-255 ticket (report 3, re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-255-model-gate-skip-runlog-scripts.md`

Read at origin/main (2489f11). ENG-246 (`state.py`) is not integrated yet and has no branch, so its surface (`graph`, `run_logs`, `StateError`) comes from its ticket Scope.

## Summary

"Add model.py, gate-skip.py, and runlog.py; the manager and the pass driver share them". Component: scripts (plus `commands/manage.md` prose). Risk high, about 320 business-logic lines, depends on ENG-246. This re-spec folds in all six spec-gate-2 gaps:

1. The model function's ticket input now has three values, `new|mechanical|other` (sonnet, sonnet, opus). The CLI maps no `--respec` to `new`. `run-pass.py` `choose_model` keeps `mechanical_only`, mapping False to `other` and True to `mechanical`. So `choose_model("ticket", "standard")` still returns `("opus", False)`, and the existing table test stays unedited. I checked this against `choose_model` at the base and the `test_run_pass.py` table rows.
2. `run-pass.py` keeps `log_name` importable under that name, imported from `runlog`. I checked that `test_names_sort_by_second_then_counter` is the only test that calls a moved helper other than `choose_model`. [mechanical]
3. `runlog` now has two surfaces:
   - a header-free no-clobber create (returns the path and the handle, raises a typed error past `_99`), which the driver calls;
   - the CLI `open`, which builds on the create and writes the header.

   The driver keeps writing its own header in `mark_dirty`: `mode: run (driver)`, `questionBoard` from its config, the pass-start `start_status`, and `log_buffer`. It still wraps the past-`_99` error as a `DriverError`.
4. `gate-skip.py` diffs `<base>...<branchTip>` (the row's tip), not `HEAD`. It exits 2 when `branchTip` is empty or not a commit in the checkout. A new criterion covers a checkout `HEAD` that differs from `branchTip`.
5. When the first token of `acceptanceHarness` holds no `/`, there is no spec pattern, and every case rule 1 does not catch prints `run default`. Rule 2 matches the whole path, rule 3 a substring of the criterion text. A new criterion covers both.
6. Criterion 1 now takes its expected values from the Scope table cells. Criterion 4 now says the driver's model choice is unchanged, including its existing table test. [mechanical]

The run-log criterion now also requires the existing driver-log opening-line cases (`test_run_pass.py`, the `mode: run (driver)` / `questionBoard` assertion) to keep their assertions.

Diagrams: none. It is a single-component change outside the core control loop.

Open questions: none.

## Self-check and lint

This is a high-risk ticket, so spec-gate runs the item self-check. Searches:
- Tests that call moved helpers on the driver module: only `choose_model` and `log_name`. Both are kept importable from `run-pass.py`.
- This re-spec adds no new doc or prose claims. The docs sweep in spec-gate-2 still holds.

`ticket-lint.py --graph ... --spec` printed no errors. It printed only `sibling-overlap` warnings against ENG-247 to ENG-254, ENG-256, and ENG-257, the same set spec-gate-2 judged in its Notes. They stand for these reasons:
- None of those tickets edits this ticket's sections (`choose_model`, `acceptance_launch`, `create_log`/`log_name`, manage.md Gate order, Risk and model choice, Run log, and the model lines). So no work is thrown away, and the overlap is textual merge conflicts only, which a rebase handles.
- Several of the flagged files are only referenced by this ticket, not edited: `scripts/declines.py` and `tests/acceptance/test_lock.py` (shape exemplars), `scripts/batch-risk.sh` (its output is passed through), `templates/REPO.md` (kept unedited on purpose), and `scripts/state.py` (consumed).
- ENG-258 already depends on all of them.

## Overlap

None beyond the sibling-overlap warnings above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-255-model-gate-skip-runlog-scripts.md
risk: high
questions: 0
