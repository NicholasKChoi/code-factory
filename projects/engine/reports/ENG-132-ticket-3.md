# ENG-132 ticket (report 3, re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-132-tech-lead-sonnet-simplify-high-only.md

## Summary

"Run tech-lead on sonnet for standard batches and simplify only on high members" (commands, M3, Risk high, about 90 LOC, Depends on none). Re-spec 1 folds in spec-gate report 2. The fail-closed decision now lives in `scripts/batch-risk.sh`: a risk word other than `low`, `standard`, or `high` counts as `high` for that member, so the output is `risk: high`, `tech-lead: opus`, `simplify: run`, and `trim` for that member. The script exits 0 and writes a stderr warning naming the branch. Exit 2 is now only for no arguments or an odd argument count. `commands/manage.md` passes the script's lines through unchanged and logs any stderr warning as an `issue:` line. Its own all-`high` fallback applies only to a non-zero exit or a denied call. `test_allow_coverage.py` makes a denied call unreachable once the base rule is installed. In the criteria:
- New `(respec 1)` rows cover an unknown word among non-`high` members and an unknown word as the only member.
- The exit-2 criterion is narrowed.
- The manage.md criterion now states that the `test_batch_risk.py` criteria prove the risk decisions, and that reading checks only the pass-through prose.

The Overlap paragraph now says ENG-123 is integrated (cbfe2ff, confirmed in TASK-GRAPH) and that its wording is already at `origin/main`.

Diagrams: the existing read/act/record flowchart, with a new edge for the unknown-word path.

Open questions: none. Overlap: ENG-123 is integrated, so there is nothing to wait for. M3 outline A still edits the same `allow.sh` and `upgrade.md` lists, and whichever lands second rebases.

Lint: ticket-lint with `--spec` printed nothing (exit 0). This is a `high` ticket, so spec-gate runs the checklist.
