# batch-ENG-083-ENG-083 tech-lead

Decision: PASS - draft PR opened.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/130 - base `main` - new - head `ce4812bbc516b19fe92f56bfd67004bac163d285` (branch eng-083-ticket-lint-invariants-none)

## Merge risk
**medium** - adds an optional `--invariants` CLI argument and a new error to ticket-lint, which the ticket agent and manager run on every ticket; backward-compatible, and a revert undoes it

## Review focus
No hotspots: a read-only lint addition outside `criticalPaths`; the glob translation, Scope token rules, comment blanking, and state-dir lookup are each pinned by a case in `tests/acceptance/test_ticket_lint_invariants.py`, and a defect fails safe as a missed or extra lint error, never a lost write.

## Reviewed

- Range: `a5d6e8e...ce4812b` (2 commits: 25e0e27, ce4812b), base merge-base with origin/main.
- Files: scripts/ticket-lint.py (+77/-7), agents/ticket.md (+3/-1), CHANGELOG.md (+4), tests/acceptance/test_ticket_lint_invariants.py (+149).
- Reviewable LoC +84/-8 (tests excluded).
- Invariants checked: Merging stays gated (no gh call added), Rules agree across agents (agents/ticket.md Lint updated; commands/manage.md lines 683 and 719 only invoke the script, no list of checks to update). No irreversibility, concurrency, or security concerns.
- Stack check: single member on main, diff holds only this task. No existing PR for the branch before creation.
- Issue line: only ENG-083 names `GitHub issue #74`, so `Fixes #74`.

## Non-blocking notes

- `--invariants <missing file>` crashes with a FileNotFoundError traceback (exit 1) instead of a clean message; `--invariants` with no value raises StopIteration, same as the existing `--graph`.
- Rework-in-place and re-spec runs of ticket-lint (commands/manage.md:683, :719) on an older ticket with `Invariants: none` and a guarded Scope path will now error; that is the intended fix-on-touch behavior, not a sweep.
- The state-dir lookup walks four directory levels up from any ticket path, so a ticket linted from an unrelated location could pick up an unrelated INVARIANTS.md; harmless outside the factory layout.
