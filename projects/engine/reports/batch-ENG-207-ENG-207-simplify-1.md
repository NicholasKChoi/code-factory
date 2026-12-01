# Simplify: ENG-207 (eng-207-taken-leftover-pid-reuse)

Ran /simplify (4 cleanup agents: reuse, simplification, efficiency, altitude) over the diff against origin/main.

Applied: bot/run.py `take_request` builds the taken-file taker segment as `taker = f"{pid}.{own}" if own else str(pid)` instead of a nested f-string conditional.

Skipped (behavior change, redesign, or churn beyond quality trim):
- flock-based liveness instead of start-time identity (altitude): redesign, changes the file format approach.
- Possible state-format migration question (altitude): the taken file is transient; left for the caller to judge.
- Cache own start identity / run `leftovers` in a thread (efficiency): minor, non-Linux only.
- Test dedup across unit and acceptance suites, table-driving, `source` parameter removal: tests can fail for distinct real reasons per layer; left as is.

Tests: python3 -m unittest discover -s bot/tests (152 ok, 61 skipped); tests/acceptance/test_take_request.py via discover -p (16 ok).
Nothing pushed.

simplify-proof: eng-207-taken-leftover-pid-reuse commit fdac7c57b32241802495ba9da628047be0984fb8
