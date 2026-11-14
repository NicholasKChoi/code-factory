# ENG-002 ticket report 2 (re-spec 1)

File: tickets/ENG-002-acceptance-cases-lock-graph-discovery.md. Lint: clean.

- Gap 1 (docs case): Scope item 3 and the discovery criterion now say the test records a run, backdates `at` in `discovery.json` past the interval, asserts `docs` is absent while the base SHA equals `sha`, then advances origin and asserts `docs` is present. Each case asserts only its own scanner; the exit code is asserted only where the case controls every scanner.
- Gap 2 (env): Scope item 1 says to read `run`'s `env` handling at ENG-001's tip and pass `{**s.env, ...}` if it replaces; the no-owner case blanks both owner variables. New criterion: after an acquire, a lock file exists under the fixture's `XDG_STATE_HOME/code-factory`.
- Added `## Re-spec 1 - 2026-11-14`. No open questions, no diagrams, no overlap.
