# ENG-004 simplify 1

Verdict: no changes. Tip unchanged: d2a294f23d88c40b160e74ec5e116c5ca5ececf0.

Reviewed `git diff origin/main` (scripts/checkout.sh, CHANGELOG.md, tests/acceptance/test_checkout.py) against CLAUDE.md, common.md, and the empty LESSONS.md.
The new helpers (project_of, refuse_holding_checkouts, remove_path) each have two or more call sites and replace duplicated code in cmd_remove. Comments state constraints only. Nothing worth trimming without risking a style rule.

Checks run: lint (commands.lint) passed; unit (commands.unit) 71 tests OK, 18 skipped (discord.py absent). No acceptance or browser tests run.
Working tree clean; nothing committed or pushed.
