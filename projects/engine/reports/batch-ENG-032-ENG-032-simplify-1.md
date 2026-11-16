# ENG-032 simplify 1

Verdict: no trim needed. Tip unchanged: a1f905e (branch eng-032-prune-merged-openprs). Nothing pushed.

Diff vs main: `commands/manage.md` (step 0.2 Merges prunes the merged PR's `openPRs` entry; headSha is never filled for a merged PR) and a CHANGELOG line. Checked against common.md (comment bar, code shape), CLAUDE.md, and commands/upgrade.md style sources. Prose is minimal, states each fact once, has no ticket ids or process history, and nothing to reuse or consolidate. No LESSONS rule was affected.

Tests: `python3 -m unittest discover -s bot/tests` (commands.unit): 71 tests, OK (18 skipped, discord.py absent). No acceptance, browser, or e2e tests run. Working tree clean.
