# Simplify 2: ENG-006 (eng-006-rewrite-checkout-statements)

Reviewed 18c9748..7282c01 (prose in commands/agents/pipelines, CHANGELOG, one acceptance test) against the style sources, LESSONS.md (empty), and the comment bar.

Trim, one commit: 65ccaa3 "Reflow overlong lines in the checkout rewrite prompts". Rewrapped three lines that the last pass left far past the file wrap width (commands/init.md, commands/manage.md tech-lead step, pipelines/discovery.md step 1). Wording unchanged.

No other trim: the new acceptance test fails if the rebase-up fork-point logic breaks, and the new prose states each fact once.

Checks: `commands.unit` 71 tests OK (18 skipped, discord.py absent); `commands.lint` clean. No browser or e2e tests run.

New tip: 65ccaa3 (was 7282c01). Nothing pushed; no branches above, no rebase-up.
