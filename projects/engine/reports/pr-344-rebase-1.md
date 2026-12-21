# PR #344 rebase (base-behind conflict)

pushed cb8fca95 (was 44a61a54), onto origin/main. Old parent tip: merge base 3ddccee.

| branch | new tip | own commits | PR base | footer |
|--------|---------|-------------|---------|--------|
| eng-255-model-gate-skip-runlog-scripts | cb8fca95 | 6 | main | n/a (no stack) |

Conflict: scripts/run-pass.py, constants block, first commit only. Main (rework.py move) deleted GATE_ORDER; the branch (model.py move) deleted TIERS. Mechanical: both constants have no remaining use in the merged file, so both were dropped. No merge commits in the PR; the 6 commits replayed in order. No build or tests run.
