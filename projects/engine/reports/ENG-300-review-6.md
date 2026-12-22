# ENG-300 review 6

- Ticket: ENG-300 (Port simplify-proof.sh to simplify-proof.py)
- Branch: eng-300-port-simplify-proof, tip bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
- Base: origin/main f04bd5d8268c5ed5bad76cb76831b33077750831
- Mode: re-review of the tip review 4 bounced (Rework 1). The tip is unchanged and the rework is report only (`ENG-300-implementer-5.md`). Per delta mode I checked only that the Required fix landed and that nothing else changed. Scratch: `review-eng-300-port-simplify-proof`, at bb87e5f.

## Blocking findings

None.

## Required fix check (review 4)

- [x] tests/acceptance/models/simplify-proof.json:39 - one `model <transition id>` row per transition, with the break and the failing generated test from a real run: **landed**. `ENG-300-implementer-5.md` has a row for each of `gap-top-relaunch` and `stray-relaunch` (break A: `scripts/simplify-proof.py:108` `return 4` -> `return 3`). It also has a row for each of `no-arguments`, `no-report`, `empty-report`, `no-members`, and `partial-member` (break B: `scripts/simplify-proof.py:45` `sys.exit(2)` -> `sys.exit(1)`), plus `bad-run` and the other four relaunch rows. I checked these rows against the tip:
  - Line 108 is `return 4` under `if run == "relaunch"`, and line 45 is `usage()`'s `sys.exit(2)`. Both line numbers are right.
  - Break A's reported count of 6 failed tests matches the model's six exit-4 transitions (model lines 36, 39, 42, 45, 48, 51). These are exactly the six rows the report lists for A.
  - Break B's reported count of 42 failed tests matches the six usage transitions (`bad-run` through `partial-member`, model lines 53-58, all `from: "*"`) times 7 states = 42. The four `fail()` transitions (`missing-report`, `bad-mark`, `duplicate-branch`, `checkout-not-a-directory`) call `fail()`, not `usage()`, so they are rightly left out of B.
  - Each failure, `exit code 1 != 2` or `3 != 4`, is that row's own exit assertion.
  - The mutation scratch was run under the common.md steps: the `tree-record.py` hash matched before and after, and each break was reset.
- Nothing else changed: the tip is still bb87e5f, so no code, test, or prompt moved.

## Acceptance criteria

These carry over from review 4 at the same tip. No criterion is tagged `(rework N)`.

1. Model loads, exits used, passes on both impls, mutations fail a model test - **pass**. The per-transition record gap is now closed.
2. Existing `test_simplify_proof.py` cases pass against the `.py` - **pass** (review 4).
3. A non-ancestor `commit` proof does not count - **pass** (review 4).
4. Usage and error messages name `.py`, and a test reads stderr - **pass** (review 4).
5. Allow test, `.py` rule emitted and no `.sh` rule - **pass** (review 4).
6. `test_gate.py` simplify-proof cases with no `.sh` - **pass** (review 4).
7. `test_allow_coverage.py` and `test_load_budget.py` pass, and the prompts name `.py` - **pass** (review 4).
8. Docstring equals the archived header, checked by a test - **pass** (review 4).
9. `py_compile` and the full acceptance suite pass - **unverified** for the full suite, as in review 4. Review runs no acceptance suite; the acceptance-test stage or CI confirms it.
10. The report lists edited tests and readers - **pass** (review 4).
11. No INVARIANTS.md regressions - **pass**.

## Invariants touched

These are unchanged from review 4, since the tip is the same. Merging stays gated: holds. Rules agree across agents: holds. Plugin paths stay portable: holds. State upgrades are never skipped and No owner answer is lost: not touched.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- The review 4 notes still stand (order of the `.sh` model run, the duplicated `ORIGIN` constant, and the claim row at `test_simplify_proof_model.py:141`).

## Coverage

- I read `ENG-300-implementer-5.md` against `scripts/simplify-proof.py` (lines 40-50 and 100-112) and the transitions in `tests/acceptance/models/simplify-proof.json` at bb87e5f.
- I ran `mutation-items.sh check` over origin/main with `ENG-300-implementer-3.md` and `ENG-300-implementer-5.md`. It exited 0 and printed only `skipped tests/acceptance/models/simplify-proof.json: unrecognized test file kind`. The newest report's hash line `b1f9fa4895c3721a` is current.
- Lint, the full-branch review, and the checklist were not re-run, because no code changed since review 4.
- UI inspection did not run: `commands.preview` is empty and the diff has no UI.

## Verdict

verdict: APPROVE
tip: bb87e5f0a7e9722cae973af254e6e9d52bbb6f27
