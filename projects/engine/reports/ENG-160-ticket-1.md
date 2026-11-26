# ENG-160 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-160-run-pass-parallel-cap-test-deterministic.md

Chore, component scripts, Milestone none, Priority low, Risk low, about 0 business-logic lines (test-only), Depends on ENG-153. It reworks `LaunchTest.test_parallel_cap` in `tests/acceptance/test_run_pass.py` (read at the ENG-153 branch tip) so the cap is checked from concurrency the stub claude records at run time (peak concurrent launches, plus a `barrier`-style proof that the cap is reached), with no wall-clock span comparison and no sleep. Criteria: the test uses no time values; a mutation that ignores the cap and one that serializes launches both fail it; other tests keep their assertions; all four tickets end `ready`. Scope also says that a remaining intermittent failure points at the launch layer in `run-pass.py` and gets reported, not loosened.

Diagrams: none (single-component, outside the core loop).
Open questions: none.
Overlap: ENG-159 also edits `run-pass.py`/`test_run_pass.py` (a different test class); no conflict, no dependency needed. ENG-152's branch was force-updated on origin during my fetch; I read the test from the ENG-153 checkout.
Lint: ticket-lint with --spec passes after naming the "Merging stays gated" invariant and marking `run-pass.py` as new at the base.
