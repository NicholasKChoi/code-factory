# Simplify ENG-033

Branch eng-033-tested-same-head-in-review, base main. Old tip b370809, new tip fe7bf8eb538e3308f1a40cbc49ee1509e9f66781 (fe7bf8e). Nothing pushed.

Diff under review: commands/manage.md and CHANGELOG.md only (docs).

Trim (1 commit): removed the closing paragraph after the Batch gate steps that restated the skip rule already given in step 1 ("A task whose open PR's recorded head equals its branch tip, and whose dependencies allow it, is skipped..."). The "One tech-lead run per batch" sentence stays, rewrapped. No style-source or LESSONS rule was undone. The CHANGELOG entry is left as is.

Tests: `python3 -m unittest discover -s bot/tests` (commands.unit): 71 tests OK, 18 skipped (no discord.py). No acceptance, browser, or e2e tests run.
