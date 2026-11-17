# Simplify ENG-078 (pass 1)

Checkout: eng-078-auto-pull-main. Style sources, LESSONS.md, and the common.md comment bar applied.

Trim: wrapped two over-long prose lines (commands/manage.md denied-call sentence, commands/upgrade.md
pull-main.sh cost clause). No code change. scripts/pull-main.sh header comment documents the output
and exit contract (required by LESSONS), so kept. No dead code, duplicates, or other cleanups found.

Tests: python3 -m unittest tests/acceptance/test_pull_main.py run after the trim (see tip commit).
Nothing pushed. New tip: see commit "Wrap long prose lines in the pull-main edits" on the branch.
