# ENG-314 acceptance-test report

## Tests written

None added and no commit made. The implementer's specs at tip b49313ed already cover every criterion through the boundary, so I added nothing, and the unchanged branch is not re-linted:

- `tests/acceptance/test_stale_body.py` `UsageTest` rows: a slash-less repo, with and without a PR. They assert exit 2, the script name in stderr, empty stdout, no `gh` call, and an unchanged reports dir.
- `tests/acceptance/test_stale_body_model.py` and `tests/acceptance/models/stale-body.json`: the `usage-check-repo` transition is checked on `py` only, and no `sh` test is generated for it.
- `tests/acceptance/test_modelcheck.py`:
  - Four `BAD_MODELS` rows reject a non-list, empty, unknown-name, and repeated-name `impls`.
  - `test_impls_default_to_both_and_a_listed_value_is_kept` pins the default and a listed value. It also covers a model whose only cover of a pair is a `py`-only transition, which still loads as total.
  - `test_impls_limit_the_generated_tests_of_their_transition_only` has three rows (py only, sh only, both). Each checks the generated names and runs the generated suite.

## Run

The harness ran from `tests/acceptance` with `python3 -m unittest -v test_modelcheck test_stale_body test_stale_body_model`: 299 tests, OK, tip b49313ed. `commands.acceptanceSetup` is empty. I ran no other existing component tests and not the whole suite.

Skipped tests: none.

## Mutation checks

The checks ran in scratch `mutate-eng-314`. Each break was reset with `git checkout -- .`, and `git diff --exit-code` was clean after each. The scratch was removed with `checkout.sh remove`.

`tree-record.py` on the task checkout, before and after: no status entries, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match. The only provisioning command was `checkout.sh scratch`. No dependency install was needed.

| Break | Item it was run against | Failure |
|---|---|---|
| `scripts/stale-body.py:65` check replaced with `if False` (base behavior) | both `UsageTest` rows and `test_py_usage_check_repo` | `1 != 2`, with a `ValueError` traceback in stderr |
| `scripts/stale-body.py:65` rejects only when `n == 4` (realistic wrong impl: slash check without PR args) | "repo without a slash and a PR" row | `1 != 2` on that row only |
| `modelcheck.py:328` `_generate` ignores `impls` | "py only" and "sh only" rows | `14 != 13` |
| `modelcheck.py:328` `_generate` always generates `py` | "sh only" row | `14 != 13` |
| `modelcheck.py:328` `_generate` always generates `sh` | "py only" row | `14 != 13` |
| `modelcheck.py` `_impls` empty check removed | "impls empty" row | `ModelError not raised` |
| `modelcheck.py` `_impls` unknown-name check removed | "impls unknown name" row | `ModelError not raised` |
| `modelcheck.py` `_impls` repeat check removed | "impls repeated name" row | `ModelError not raised` |
| `modelcheck.py` `_impls` accepts a bare string (realistic wrong impl: not-a-list allowed) | "impls not a list" row | `ModelError not raised` |
| `modelcheck.py` `_transition` defaults to `("py",)` when the key is absent | `test_impls_default_to_both_and_a_listed_value_is_kept` | `[('py',), ('py',), ('py',)] != [('py',), ('sh', 'py'), ('sh', 'py')]` |

The "both" row of the generation test passes under all three `_generate` breaks, so it guards only against over-trimming. The two single-impl rows carry the mutation checks.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: b49313ed3e9872380e2004f34eaa240ad2dc6af4
