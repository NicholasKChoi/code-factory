# ENG-169 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-169-run-pass-log-name.md

Bug, component scripts, risk low, about 15 LOC, no dependencies, Milestone none. `scripts/run-pass.py` `mark_dirty` names the run log `run-<YYYYMMDD-HHMM>.md` and opens it in append mode. `commands/manage.md` Run log requires seconds, a no-clobber create, and a `_NN` suffix when the name is taken. The fix covers `mark_dirty` and the header docstring. The criteria cover:
- the seconds name;
- the `_01` and `_02` suffix with the existing log left untouched;
- the sort order of plain, suffixed, and next-second names;
- exhaustion past `_99` as a driver error;
- the docstring text;
- pre-existing tests keep their assertions.

Root cause: `mark_dirty` was written with the minute format and an append open. The existing tests in `tests/acceptance/test_run_pass.py` only match the `run-` prefix (`run_logs()`), so the name was never pinned. Other `run-*.md` readers (`merge.sh`, `stale-body.sh`, `checks-evidence.sh`) glob in name order and are unaffected.

Docs: `commands/manage.md` Run log. It already states the correct rule, so no doc item is proposed.

Diagrams: none (single component).
Open questions: none. Overlap with other tickets: none found.
Lint: `ticket-lint.py --spec` passes with no errors or warnings (Invariants field fixed after the first run). No scratch checkout was made. I did not run the criteria against the code, since they are all new tests.
