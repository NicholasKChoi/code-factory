# ENG-117 implementer 18 (Rework 1)
Branch eng-117-lock-sh-wait, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-117-lock-sh-wait.
Replaced scripts/lock.sh header lines 23-24 with the exact text from the ticket. Comment-only change.
Checks: bash -n ok; shellcheck -S warning clean; tests/acceptance/test_lock.py (via unittest discover -p test_lock.py) 35 tests OK.
Doc claim: yield-requested exit 2 prints usage/error on stderr; stated per review's finding, text supplied verbatim by the ticket.
Status: needs_review. Tip SHA in the handback message.
