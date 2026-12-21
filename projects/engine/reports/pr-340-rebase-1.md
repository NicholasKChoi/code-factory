# PR 340 base-behind rebase

pushed 7235f412 (from 05c702be), onto origin/main 87bebda. PR base main, 4 own commits, no stack footer.

Conflict: commands/manage.md, Fresh-session loop paragraph (first commit). Main's 87bebda added usage-cap text there; the branch trims the paragraph to a pointer. Mechanical: drive-loop.sh's header already holds the usage cap contract, so the branch's trimmed version was kept. No merge commits in the PR. test_load_budget.py passed.
