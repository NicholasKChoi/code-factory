# ENG-083 spec-gate report 2

**Verdict: READY**

Read at origin/main (fetched). No dependencies.

## Checks
- Grounded: `scripts/ticket-lint.py` (`Report`, `lint`, `main`, `--graph` handling, docstring), `agents/ticket.md` Lint section, `bot/tests/test_ticket_lint.py` (temp-dir tickets, no INVARIANTS.md), `tests/acceptance/fixture.py` `ScratchCase` all exist as described. INVARIANTS.md has the HTML-comment `Example:` with a `Paths:` line, entries without `Paths:` handling is specified, and the `**Out of scope:**` marker is specified. State-dir inference (tickets dir -> slug -> projects -> state) is correct.
- No other open ticket touches ticket-lint (TASK-GRAPH). Risk `standard` is right: ticket-lint.py is not in `criticalPaths`. Invariants field is right (`scripts/**`, `agents/**`). `schemaLibrary` is empty; input is a small text file, not a trust-boundary structure.
- Docs: only `agents/ticket.md` (Lint) lists the checks; `commands/manage.md` just runs the script. In Scope.
- `test_allow_coverage.py` pins the `python3` rule for ticket-lint.py with `None` subcommand; an added `--invariants` flag does not change it.

## Notes (non-blocking)
1. Criterion 2, "`scripts/*state*.sh` style globs match only the intended names", is loose. Rewrite as a rule: `scripts/*state*.sh` matches `scripts/foo-state-x.sh` and does not match `scripts/a/state.sh` or `scripts/state.txt`; `dir/**` matches `dir/a/b.md`. The Glob rule in Scope already fixes the semantics, so an implementer will not guess.
2. False-positive source: any backticked path in Scope counts, including a file the ticket only mentions as unchanged (this ticket itself names `bot/tests/test_ticket_lint.py`, which matches `bot/**`). Only the `**Out of scope:**` marker excludes paths. Acceptable; the author lists the invariant or moves the mention. Worth one sentence in `agents/ticket.md`.
3. Existing tickets with `Invariants: none` (26 in state) that name guarded paths will now error if linted explicitly; directory mode with `--graph` skips integrated ones. The Scope's existing-test rule covers unit tests only. Consider stating that old tickets are not retro-fixed.
4. Scope tokens such as `bash scripts/x.sh` (spaces) satisfy "contains `/`" but will not fullmatch a glob, so they are silent misses. Optionally take the last whitespace-free path-like word.
5. `templates/ticket.md` says the Invariants field lists entries the change is "adjacent to"; the lint enforces only the Paths-match subset. Consistent, no change needed.
