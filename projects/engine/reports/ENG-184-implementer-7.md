# ENG-184 implementer 7 (Rework 1)

Branch eng-184-rebase-above-hand-merged-pr, tip 7d5c8ed72377e882510f305a288e2695293957a1.
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-184-rebase-above-hand-merged-pr

## Files touched
- commands/manage.md: line ~1033 double-rebase sentence replaced with the exact text; line 252 babysitting list now says "the push, FIXED, reconciled-merge, and directed ones end in its babysitting step".
- tests/acceptance/test_pr.py: renamed test to `test_a_branch_with_shell_characters_is_one_argument`; body unchanged.

## Rework checklist
All three ticked in effect (text applied verbatim, rename done).

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_pr.py`: 23 passed. No logic changed; the only test edit is a rename (a test name, no assertion). Mutation checks: no new or changed assertion, so none run (rename only; mutation-items.sh not run).

## Doc claims
- manage.md: "Auto-merge's reconcile of a PR it merged (Auto-merge exit 0) makes no reconcile call either, since its own Auto-merge caller rebases the PRs above." (wording given verbatim by the review).
- manage.md: "reconciled-merge" in the babysitting list (given verbatim).

## Not run
codegen, build, lint, and the full unit suite were not rerun for this prose and rename change. Only test_pr.py ran.

## Invariant check
No code behavior changed.

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: 7d5c8ed72377e882510f305a288e2695293957a1
