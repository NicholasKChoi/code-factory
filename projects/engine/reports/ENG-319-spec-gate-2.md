# ENG-319 spec-gate report

ticket-lint: no errors, no warnings (exit 0).

Checked against `origin/eng-288-port-serve` (serve.py not yet on main):

- Scope names `start`, `stop`, `status`, `listening`, `references/common.md` Processes. All exist on the dependency tip. The `listening` swallow of ValueError/OverflowError is as the ticket says. `common.md` on that tip already says `serve.py`, so the Scope 3 sentence exists to edit.
- The wrong-argument-count check sits ahead of the port use in `start` (inside `start`) and in `main` for `stop` and `status`. "Checked first" is implementable.
- The model claim holds. `modelcheck.py` runs the `sh` impl from `origin.commit`, and the model's inputs all use a numeric free port, so the model is unaffected and need not be edited.
- Existing `test_serve.py` cases all pass a numeric free port from `free_port()`, so none depends on the change.
- Docs: other `serve.py` mentions in agents, commands, pipelines, references, docs and README name `<port>` without a rule. `agents/review.md`, `commands/*.md` and the main-branch `common.md` still say `serve.sh`. That is ENG-288's change, not this ticket's. `serve.py`'s own usage and docstring name `<port>` with no rule, which is fine.
- Risk standard: the change touches no criticalPaths or strongModelTriggers entry.
- Criteria are testable and behavioral. Boundary values, a traversal plant, and the count-first order each have a failing case at base. No stale numbers or quoted code names.
- Item 17: the ticket adds no exception clause.
- Item 15: the ticket adds no external-service assumption.

Notes (non-blocking):
- A usage line or docstring in `serve.py` could say `<port>` is 1-65535. This is optional, since Scope 3 covers `common.md`.
- Criterion 2 checks boundaries only through `status`. `start` and `stop` share the helper, so this is enough.

## Verdict
verdict: READY
