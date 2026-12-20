# ENG-252 spec-gate report 6

Read at origin/main. `ticket-lint.py` printed warnings only: sibling-overlap on shared files (manage.md, guide.md, test files, declines.py, which this ticket only imports) and review-only on criteria 14 and 15, which cover prose no test can run. ENG-246 (`state.py`) has no branch tip, so its names were checked against its ticket and match.

## Notes

- The three gaps of report 4 are closed. Scope class 5 now states the pin source per caller and the exact `no-head` cases, and class-order and pin criteria cover the `open-pr` non-zero exit rows. Criterion 3 names its pairs. Criterion 9 compares the ` head <hex>` detail drop with `merge.sh decline`.
- Grounding checked at base: the `merge.sh` header and subcommands, and the `stale-body.sh check` exit 3 with `open #<n> stale-body` and `open #<n> unsaved`.
- Risk `high` is right (merge gate). Each hotspot has a failing-test criterion: class order, lazy `stale-body.sh check`, pin source, repeat check on the recorded head, no `gh pr ready` or `gh pr merge`, risk read from the body, and `stack` on `integrated`.
- No exception clauses are added against rules stated elsewhere (item 17), and no throwaway overlap with other open tickets (item 14).

## Verdict

verdict: READY
