# ENG-322 re-spec report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-322-next-py-surface-answered-board-items.md

Both mechanical gaps from spec-gate-2 are folded in:
1. The `scripts/next.py` docstring item in Scope now also names the `merge` `forced: no` sentence and the lean pass-for `forced: no` sentence.
2. The existing-tests list in Scope adds `tests/acceptance/test_next_chat.py` row "answered handoff", the `test_next_property.py` `oracle()` (forced term includes "an answered board item exists"), the `test_next.py` rows "answered board item" and "lean with an answered item", and `tests/acceptance/models/drive-loop.json` state `idle`.

Also folded in, from the spec-gate note: `notes()` does not repeat ids the lean `why:` already names.

Changes to the ticket: a criterion on the docstring statements and a new criterion on the property oracle, both tagged `(respec 1)`, plus a `## Re-spec 1` section. ticket-lint exits 0. BACKLOG.md untouched.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-322-next-py-surface-answered-board-items.md
risk: standard
questions: 0
