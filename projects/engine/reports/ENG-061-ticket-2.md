# ENG-061 ticket-2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-061-checks-evidence-qualified-at-test.md

Folded in spec-gate 1: Scope now states the extraction rule (qualified only if the line matches `^#<pr>: qualified at (\S+)`). Exit-0 cases assert the capture equals the stub head. Non-zero cases assert no match and that the line contains `not qualified at <head>`. Exit 124 is named as test_7_checks_pending_at_the_bound_exit_124_and_leave_no_process (slow, HANG stub), separate from test_decisions. Criteria 1 and 2 tagged (respec 1). Re-spec 1 section appended. ticket-lint.py passed with no errors.

No diagrams. No open questions. No overlap with other tickets. Unchanged: Type Chore, Risk low, On merge none.
