# ENG-083 simplify pass 1

Verdict: no change. Tip stays ce4812b; nothing committed or pushed.

Reviewed the diff a5d6e8e..ce4812b (scripts/ticket-lint.py, agents/ticket.md, CHANGELOG.md,
tests/acceptance/test_ticket_lint_invariants.py) against the style sources (CLAUDE.md,
references/common.md, commands/upgrade.md) and the comment bar. blank_comments is already reused, the
helpers are small and each has a real reason, comments are short docstrings stating a constraint, and
the tests are table-driven. The one candidate, collapsing the nested dirname chain in find_invariants,
was not clearer, so it was left alone.

Ran `python3 -m unittest discover -s tests/acceptance -p "test_ticket_lint*.py"`: 7 tests, OK.
