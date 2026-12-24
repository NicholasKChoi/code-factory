PR 404, head 58e578280f4f8e5669c0a11751e6a45b1b1b5e54, draft, open.

Checks: acceptance (1,2,4,5,6) and check pass; acceptance (3) fails.

Failure: test_plugin_callers.CallerTest.test_each_caller_runs_its_callee_from_a_py_alone_or_beside_its_sh, caller='refresh.py', callee='graph', both=False and both=True: "AssertionError: 1 != 0" (the callee run exited 1). Run 51520310939. It fails in both variants, so it is deterministic and not a known flake. It involves refresh.py calling graph, which is code the PR likely touches. Fixing it means editing logic, so it is not a mechanical fix. No rerun and no edit.

Classification: code defect tied to the diff.

## Verdict
verdict: ESCALATE
head: 58e578280f4f8e5669c0a11751e6a45b1b1b5e54
tally: {}
scope: scoped
reason: acceptance shard 3 test_plugin_callers fails deterministically for refresh.py calling graph (exit 1, both variants)
