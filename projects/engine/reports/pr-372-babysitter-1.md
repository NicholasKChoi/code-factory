# PR 372 babysitter report 1

PR: NicholasKChoi/code-factory#372, "feat: Port stale-body.sh to stale-body.py with a state-machine model"
Branch: eng-278-port-stale-body, base main. Draft, OPEN, head 91e9df27dc8f562c9e20c9fcf3173ce29fd1485b (matches expected).

## Checks

- check: pass
- acceptance (2), (3), (6): pass
- acceptance (5): fail, job 158047918176, run 51173125378
- acceptance (1), (4): still pending when checked

## Failure

Job acceptance (5), unittest run on the PR head:

    ERROR: test_script_resolves_to_the_python_file_and_only_its_rule_is_listed
      (test_merge_message.MergeMessageAllowTest)
    tests/acceptance/test_merge_message.py:464
    scripts/plugin.py (script_cmd):  FileNotFoundError: merge-message
    Ran 424 tests, FAILED (errors=1)

Cause: the PR head predates the merge-message port. `scripts/merge-message.sh` exists at the head and `scripts/merge-message.py` does not. origin/main (f04bd5d) contains the port (87a3463, "Port merge-message.sh to merge-message.py"). The test expects the `.py` resolution that main provides. The PR diff does not touch `merge-message`, `test_merge_message.py`, or `plugin.py`, so the failure comes from the branch lagging main, not from the stale-body change.

Classification: not a flake, not mechanical. The fix is to bring the branch up to date with main (a rebase or merge, owned by the rebase agent), not a test or code edit in the babysitter. No rerun, no push.

Not tried: a rerun (the failure is deterministic against this head) and a mechanical fix (a port or test change is logic, not a tool-determined edit).

## Verdict
verdict: ESCALATE
head: 91e9df27dc8f562c9e20c9fcf3173ce29fd1485b
tally: {}
scope: unscoped
reason: acceptance (5) fails in test_merge_message.py:464 because the PR head lags origin/main, which holds the merge-message.py port the test expects; rebase the branch onto origin/main
