# ENG-081 implementer 5 (Rework 1)

- Branch: eng-081-mutation-check-tables-and-assertions, tip 633d561c50908c0487e48609a4471ea2f332de1f (was 3b617ff)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-081-mutation-check-tables-and-assertions
- Checkout sync: the checkout existed at the expected tip with no origin ref, so `checkout.sh task` and the own-commit check were skipped.

## Change
- `references/common.md` Tests: replaced the sentence with the Required-fixes text, wrapped at the file's line width:
  "A mutation check covers each table row, each case a test's name claims, and each assertion, not the whole test: a row or claimed case that no break can fail is dead and is rewritten or deleted, and an assertion no break can fail is deleted."
- Ticket Required-fixes box ticked.

## Checks
- Prompt text only. No tests, codegen, build, or lint apply; no mutation checks. No script changes.
- Diff stat: 1 file, 2 insertions, 1 deletion.
- Doc claim matches the implementer and acceptance-test wording, which say a row or claimed case that still passes is rewritten or deleted.

Status: needs_review
