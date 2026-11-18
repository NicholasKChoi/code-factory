# ENG-099 implementer 5 (Rework 1)

- Branch: eng-099-auto-merge-gh-pr-ready-failure, tip 7cfb68ee495c3f9086061bf14daa8fd308e54d39
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-099-auto-merge-gh-pr-ready-failure
- Own-commit check: skipped (no origin/<branch> ref; tip unchanged by checkout.sh).

## Files touched
- commands/manage.md: Mode: babysit GREEN paragraph now reads "...if it does not or its commit message preparation, `gh pr ready`, or merge fails. Never merge or un-draft outside Auto-merge." (the rest of the paragraph is unchanged and matches the required text).
- tickets/ENG-099 file: Rework 1 Required-fixes box ticked.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: OK (exit 0). No test, script, or assertion changed; prose-only, so no mutation checks.
- Doc claim: the added "`gh pr ready`" in the GREEN paragraph agrees with the Auto-merge exit 0 bullet and Batch gate step 5 and Open-PR pass step 5 (reviewed in the prior pass).
- `git diff --stat HEAD~1`: 1 file, 1 insertion, 1 deletion.

Codegen/build/lint: not set for this repo (prose change); no bash scripts changed.
Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
