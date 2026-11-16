# ENG-061 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-061-checks-evidence-qualified-at-test.md

Chore, component scripts, standalone, Priority low, Risk low, 0 business-logic lines (test-only), Depends on none. Adds assertions in tests/acceptance/test_checks_evidence.py that both exit-0 lines of scripts/checks-evidence.sh carry the current head right after `qualified at`, the way commands/manage.md Head pin reads it, and that non-zero lines are not read as qualified.

Finding: the non-zero line `not qualified at <sha>` contains the substring `qualified at`, so a bare-substring pin reader would take a SHA from a declined PR. A criterion covers keeping the two apart.

Criteria: wording mutation fails the test (scratch mutation check), not-qualified mutation fails, existing assertions kept, script and manage.md unchanged, acceptance passes. No diagram. Open questions: none. Overlap: none. Lint: clean. The mutation criterion was not run, because it targets a test the ticket adds.
