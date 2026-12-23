# ENG-316 spec-gate report

ticket-lint (`--graph`, `--spec`, origin/main): exit 0, no errors or warnings.

The earlier gap (the brief line's format) is closed: Scope now states the contract (one trailing `base=<lower branch>` field, three fields for a member with no base), and criteria 1-5 assert it.

## Notes

- Grounded at origin/main. `scripts/gate.py` `launch_simplify` (line 331), `skipped_trims`, the header brief line (67), and the `simplified` relaunch path (`g.d["range"]` as `(branch, mark)` pairs) all exist as described. The relaunch calls `launch_simplify(g, rng)`, so the implementer must pass rows or deps in; the ticket leaves that open, which is fine.
- Stale-doc search agrees with the ticket: `agents/simplify.md` lines 3, 17, 19, 20, 37; `scripts/simplify-proof.py` line 24; `scripts/gate.py` line 67; `references/manage/prs.md` line 26. No other site found.
- Test search: only `tests/acceptance/test_gate.py` asserts the brief. Lines 122 and 137 (built on `two()`, ENG-2 depends on ENG-1) gain `base=eng-1` on the `eng-2` line. Line 167 (relaunch, ENG-1 below the range) keeps three fields. The ticket names both and states the rule for the rest. `models/batch-risk.json` and `test_batch.py` do not touch the brief.
- Criteria 3 and 4 hold at the base for the correct implementation, but they fail under a wrong one (an all-members-stacked or outside-dependency base), so they are valid guards.
- Criterion 5 is a prose scenario on `agents/simplify.md`. It is a text no test can run, so reviewer confirmation is allowed, and the risk is standard.

## Verdict
verdict: READY
