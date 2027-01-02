Re-spec 3 of ENG-333, tickets/ENG-333-drive-notices-digest.md. Mechanical re-spec.

Scope's Tests line now adds pass-cap and interrupted table cases to tests/acceptance/test_drive_end_sweep.py. Each holds a pause entry for the same log and runs on a clock that never flushes. A new `(respec 3)` criterion says each posts in its own sweep and the pending file no longer holds the log. The criterion also says the test fails if either class is dropped from the urgent set. I appended a `## Re-spec 3` section. The branch work stands.

ticket-lint shows two warnings, both there before this re-spec:
- sibling-overlap with ENG-335 on docs/guide.md. The two edit different sections, so they can run in parallel.
- A review-only warning on the docs/docstring criterion, which is text and stays review-checked.

Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-333-drive-notices-digest.md
risk: high
questions: 0
