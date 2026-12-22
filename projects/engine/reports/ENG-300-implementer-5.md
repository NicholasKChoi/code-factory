# ENG-300 implementer report 5 (rework of review 4)

- Ticket: ENG-300 (Port simplify-proof.sh to simplify-proof.py)
- Branch: eng-300-port-simplify-proof, tip bb87e5f0a7e9722cae973af254e6e9d52bbb6f27 (unchanged; no code change, per the Required fix)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-300-port-simplify-proof
- Base: origin/main f04bd5d8268c5ed5bad76cb76831b33077750831

## Rework 1 checklist

- [x] Per-transition model mutation rows for `gap-top-relaunch`, `stray-relaunch`, `no-arguments`, `no-report`, `empty-report`, `no-members`, `partial-member`: recorded below from actual runs. No code change.

## Files touched

None. The branch tip is the same as in implementer report 3 and review 4.

## Tests run

The model test (`python3 -m unittest discover -s tests/acceptance -p test_simplify_proof_model.py`, run in the scratch) passed 63 tests before each break and failed as listed below under each break. Nothing else was re-run; no code changed.

## Mutation checks

`mutation-items.sh` line: `at bb87e5f0a7e9722cae973af254e6e9d52bbb6f27 b1f9fa4895c3721a` (it still prints `skipped tests/acceptance/models/simplify-proof.json: unrecognized test file kind`, so the model rows below are its record). Test and row items of the earlier table in `ENG-300-implementer-3.md` are unchanged, as no test file changed.

Checks ran in the `mutate-300` scratch (`checkout.sh scratch ... mutate-300 eng-300-port-simplify-proof eng-300-port-simplify-proof`). Provisioning: none (stdlib only, no codegen). `tree-record.py` on the task checkout before the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing; after the scratch was removed: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty listing. They match. Each break was reset with `git checkout -- scripts/simplify-proof.py` and `git diff --exit-code` before the next.

Break A: `scripts/simplify-proof.py:108` `return 4` -> `return 3` (stop on relaunch). The run failed 6 tests, each `AssertionError: 3 != 4 : exit code`.
Break B: `scripts/simplify-proof.py:45` `sys.exit(2)` -> `sys.exit(1)` (in `usage()`). The run failed 42 tests, each `AssertionError: 1 != 2 : exit code; stderr: 'usage: simplify-proof.py ...'`.

| item | break | failing test (from the run) |
|------|-------|-----------------------------|
| model gap-top-relaunch | A: `simplify-proof.py:108` `return 4` -> `return 3` | `test_py_gap_top_relaunch (state='gap-top')`, exit code `3 != 4` |
| model stray-relaunch | A: same | `test_py_stray_relaunch (state='stray')`, exit code `3 != 4` |
| model no-arguments | B: `simplify-proof.py:45` `sys.exit(2)` -> `sys.exit(1)` | `test_py_no_arguments`, all 7 states, exit code `1 != 2` |
| model no-report | B: same | `test_py_no_report`, all 7 states, exit code `1 != 2` |
| model empty-report | B: same | `test_py_empty_report`, all 7 states, exit code `1 != 2` |
| model no-members | B: same | `test_py_no_members`, all 7 states, exit code `1 != 2` |
| model partial-member | B: same | `test_py_partial_member`, all 7 states, exit code `1 != 2` |
| model bad-run | B: same | `test_py_bad_run`, all 7 states, exit code `1 != 2` |
| model bad-commit-relaunch, empty-value-relaunch, gap-middle-relaunch, unnamed-no-change-relaunch | A: same | `test_py_bad_commit_relaunch`, `test_py_empty_value_relaunch`, `test_py_gap_middle_relaunch`, `test_py_unnamed_no_change_relaunch`, exit code `3 != 4` |

The other transitions' breaks stay as in `ENG-300-implementer-3.md` (model transitions table).

## Codegen, build, lint

No code change; not re-run.

## Invariant check

No code change; unchanged from report 3.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
