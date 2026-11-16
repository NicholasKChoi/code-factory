ENG-049 implementer 5 (Rework 4, text only). Branch eng-049-retro-pick-reconciles-open-prs. Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-049-retro-pick-reconciles-open-prs
Fixes: scripts/checks-evidence.sh header line (it was at line 14 in the file, exit 1 line) replaced with the exact text; commands/manage.md checks bullet now says "1 no current head or a failed or missing check", paragraph re-wrapped. Boxes ticked in the ticket.
Checks: bash -n and shellcheck -S warning clean on checks-evidence.sh; tests/acceptance test_checks_evidence.py 7 tests OK. Full lint command not run (text-only change).
Status: needs_review
