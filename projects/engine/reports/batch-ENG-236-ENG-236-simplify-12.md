# Simplify ENG-236

Ran /simplify with 4 review agents (reuse, simplification, efficiency, altitude) over `git diff ace800b...HEAD` in the task checkout.

Applied (scripts/refresh.py only): one `HERE` definition used for sys.path and later use; one `os.chmod` call in `write_head`; dropped the bool and negative guards on gh's `behind_by` in `behind_by`. test_merge.py (32) and test_next.py (58) pass.

Skipped: larger refactors (merging refresh into rebase.sh, manager-owned head recording, shared run-log scan, shared atomic write, test helper consolidation, reordering gh/graph calls) change structure or behavior beyond a quality trim; altitude finding on unbounded CI retries for red PRs is a design question for the owner. No agents/commands/pipelines/references sentence changed.

simplify-proof: eng-236-refresh-failed-checks commit df1047d816d3b0e610f7cc7b21b090d45544770d
