# ENG-141 acceptance-test 13 (tip eb0613be)

Result: FAIL (1 impl-defect). No tests written (prose-only diff, no wording tests). No commit.

Ran full `python3 -m unittest discover -s tests/acceptance` in the task checkout: 616 tests, 1 failure (~285s).

Failure: tests/acceptance/test_allow_coverage.py:199 test_every_prompt_call_is_allowed_or_exempt.
Expected [] problems; observed 3 x "bash code-repo.sh: no allow.sh rule matches and the script is not exempt".
Classification: impl-defect. The diff (agents/spec-gate.md, agents/ticket.md, a third site) rewrites the ticket-lint call from `--spec "$(bash .../code-repo.sh ...)"` to a standalone `bash "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh" "$PROJECT_DIR"` call. That is now a scanned call, and code-repo.sh has neither an allow.sh rule nor an EXEMPT entry. The same test passes at /home/choin/git/code-factory (15/15), so the diff causes it. Fix: add a code-repo.sh rule to scripts/allow.sh (preferred, since the new prose makes it a standalone allow-listed call) or exempt it, in the same change.

Mutation checks: none (no tests written). Criteria not expressible: all prompt-prose criteria (no wording tests).
