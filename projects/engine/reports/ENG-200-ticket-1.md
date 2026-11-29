# ENG-200 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-200-lint-bad-path-argument.md

Bug, component scripts, standard risk, about 30 LOC, Depends on ENG-194 (both edit `scripts/ticket-lint.py`, including the header docstring; ENG-194 is `reviewed`, not integrated). Root cause reproduced at origin/main: `main` passes each path and flag value straight to `open()`, and uses a bare `next(it)` for flag values. A missing ticket path, a missing `--graph`, `--invariants`, or `--repo-md` file ends in a `FileNotFoundError` traceback, and a flag with no value ends in `StopIteration`. Existing tests only pass freshly written paths. The fix is exit 2 with one stderr line, no traceback, and nothing linted when any argument is bad. Seven criteria cover the cases above (the missing path, each flag's missing file, each flag with no value, one bad argument among valid ones, a non-UTF-8 file, and unchanged behavior for valid input and for existing non-ticket files). Docs line is `scripts/ticket-lint.py` (module docstring); no other doc covers this, so no proposed docs item.

Diagrams: none (single component). Open questions: none. Overlap: ENG-194 only, handled by Depends on. Lint with `--graph` and `--spec` exits 0. Self-check not required (standard risk). No scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-200-lint-bad-path-argument.md
risk: standard
questions: 0
