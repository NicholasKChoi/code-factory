# Batch simplify ENG-006 (1)

Checkout: worktrees/eng-006-rewrite-checkout-statements, branch eng-006-rewrite-checkout-statements.
Result: no change. Tip stays 18c9748.

Read common.md (style sources CLAUDE.md, common.md, upgrade.md; LESSONS.md) and reviewed the 19-file
prompt/doc diff against main. Each checkout statement carries a distinct, role-specific rule (exit
handling, cleanup, base choice), and repeats of the "failed remove is deferred cleanup" sentence are
per-agent instructions that agents read in isolation. Trimming any of them would change a rule's
meaning or lose a checkout.sh command form, so nothing was edited.

Checks: lint (commands.lint) OK; unit (commands.unit) 71 tests OK (18 skipped, discord.py absent).
Working tree clean. Nothing pushed.
