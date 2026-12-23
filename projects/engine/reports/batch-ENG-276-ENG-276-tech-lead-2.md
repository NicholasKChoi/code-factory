# Tech-lead report: batch ENG-276-ENG-276

Decision: no blockers and no untested hotspots. Opened PR #389 as a draft.

- https://github.com/NicholasKChoi/code-factory/pull/389, base `main`, new, head 8c1098d3791e3218182396842371e59089b45090

## Merge risk
**medium** - renames the script that Auto-merge's checks gate invokes, so a public CLI surface changes. Every in-repo caller moves in the same diff, the port is backward-compatible, and a revert undoes it.

## Review focus
- `scripts/checks-evidence.py:89-102` - the logged-GREEN match decides whether a PR qualifies without a CI wait; a match on a head prefix or a stale head would qualify an unchecked PR - check the trailing `[^0-9a-f]|$` rule and that it is unanchored at the front as the `grep` was - pinned by `tests/acceptance/test_checks_evidence_model.py` model cases.

## Reviewed
`origin/main...eng-276-port-checks-evidence`, 5 commits, 19 files, +466/-113. I compared the old `checks-evidence.sh` with the new `checks-evidence.py` line by line. I found the same exits, lines, usage rules, head validation, logged-GREEN rule, and ci-wait bound-line parse. I also checked the callers (`babysit.py`, `gate.py`, `open-pr.py`, `merge.py`) and the allow rule in `scripts/allow.py`. No reference to the deleted `.sh` remains outside the model's pinned origin and its absence test.

## Notes
- Non-blocking: `scripts/allow.py:56` matches `checks-evidence` by name, so it should cover the `.py` form. The earlier gates covered that.

## Verdict
verdict: OPENED
pr: ENG-276 389 8c1098d3791e3218182396842371e59089b45090 new
