# ENG-314 implementer report 5

Ticket ENG-314, branch eng-314-stale-body-repo-no-slash, tip b49313ed3e9872380e2004f34eaa240ad2dc6af4 (one commit on origin/main 2c161079; the earlier attempt was rebased onto it, since no origin branch exists), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-314-stale-body-repo-no-slash. The checkout existed with no `origin/<branch>` ref, so the own-commit check was skipped.

## Files touched

- scripts/stale-body.py: `check` arm rejects a repo with no `/` through `usage` (exit 2), before any gh call (from the earlier attempt).
- tests/acceptance/modelcheck.py: `Transition.impls`, `IMPLS`, `_impls` validator, optional `impls` key in `_transition`, `_generate` makes `test_<impl>_<id>` only for named impls, docstring sentence updated.
- tests/acceptance/models/stale-body.json: `usage-check-repo` input and transition, now `"impls": ["py"]`.
- tests/acceptance/test_stale_body_model.py: `input_usage_check_repo`.
- tests/acceptance/test_stale_body.py: two `UsageTest` rows (slash-less repo, with and without a PR).
- tests/acceptance/test_modelcheck.py: four `BAD_MODELS` rows, `test_impls_default_to_both_and_a_listed_value_is_kept`, `test_impls_limit_the_generated_tests_of_their_transition_only`.

## Tests run

- test_modelcheck.py: 38 pass. test_stale_body*.py: 263 pass (before the final amend, which only deleted two assertions in test_modelcheck.py; that file re-run after: 38 pass).
- commands.unit (`bot/tests`): 163 ran, OK, 66 skipped (discord.py absent, per Tooling gaps).
- Lint pieces: bash -n, py_compile, test_allow_coverage.py, test_load_budget.py, migration-check.py all pass. shellcheck not run (the `.sh` files are untouched).
- Invariants encoded: an `impls` list limits only its own transition's tests; absent key means both; malformed forms are ModelErrors naming `transitions[n].impls`; a py-only transition still covers its pair for totality; slash-less repo exits 2 with the script name, empty stdout, no gh call, reports dir unchanged.
- No acceptance spec file added; the new `UsageTest` rows are in the existing `test_stale_body.py`, which ran in full (263 pass with the model file).

## Pre-existing tests edited

None. Existing assertions are unchanged.

## Doc claims

- modelcheck.py module docstring: "except that a transition's optional `impls` list (`sh`, `py`) limits its tests to the impls it names; totality and reachability count every transition either way." True per `_generate` (the `if impl in t.impls` check) and `_check_total`/`_check_reachable`, which read `t.source`/`t.input` and never `t.impls`.

## Pinned outputs

None.

## Bug regression at base

Regression: `test_stale_body.py` `UsageTest.test_usage_errors_name_the_script_and_touch_nothing` rows "check with a repo without a slash" (two rows), plus the model test `test_py_usage_check_repo`. Not re-run at a separate regress scratch this pass: the break `sb-check` (the `/` check disabled in the scratch, which restores the base behavior of the script) makes both rows fail at test_stale_body.py:194, and `test_py_usage_check_repo` fails in every state. The base script gives `ValueError` and exit 1 there, per the ticket Context.

## Mutation checks

`mutation-items.sh` line: `at b49313ed3e9872380e2004f34eaa240ad2dc6af4 94c801fe84a2fd85` (it prints no items for the `test_stale_body*.py` table rows or `BAD_MODELS` rows, so those rows are listed from the diff).

Ran in scratch `mutate-eng-314` (created with `checkout.sh scratch ... mutate-eng-314 <branch> <branch>`; the task checkout was clean and committed, so nothing needed copying; no dependency install or codegen needed, stdlib only). Tree record of the task checkout before and after: status empty, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times. Each break was reset with `git checkout --` and `git diff --exit-code` passed at the end of the run.

| Item | Break (file, change) | Alternative / base | Failing line |
|---|---|---|---|
| tests/acceptance/test_modelcheck.py:133 | claim: defaults to both. modelcheck.py `if "impls" in t else IMPLS` -> `else ("py",)` | | tests/acceptance/test_modelcheck.py:137 |
| claim tests/acceptance/test_modelcheck.py:133 a listed value is kept | modelcheck.py `_transition` drops `impls` from the `Transition(...)` call | | tests/acceptance/test_modelcheck.py:137 |
| tests/acceptance/test_modelcheck.py:137 | same two breaks as above | | tests/acceptance/test_modelcheck.py:137 |
| tests/acceptance/test_modelcheck.py:380 | claim: py-only gets py test only. modelcheck.py `_generate` `if impl in t.impls:` -> `if True:` | ignore the key | tests/acceptance/test_modelcheck.py:387 |
| claim tests/acceptance/test_modelcheck.py:380 other transitions keep both | `_generate` -> `if impl in t.impls or impl == "sh":` is the opposite direction; for the claim itself the count check fails when a transition loses a test, shown by mc-sh-dropped | sh forced on | tests/acceptance/test_modelcheck.py:387 |
| claim tests/acceptance/test_modelcheck.py:380 the model with a py-only sole cover still loads as total | `_check_total` counts only transitions with `'sh' in t.impls` | totality ignores py-only | tests/acceptance/test_modelcheck.py:385 |
| claim tests/acceptance/test_modelcheck.py:380 the generated tests pass | `_make_test` runs `/nonexistent` for the py impl | | tests/acceptance/test_modelcheck.py:390 |
| tests/acceptance/test_modelcheck.py:384 | ignore-the-key break fails rows py only and sh only at :387; the same-count swap break (`(impl in t.impls) != (t.id == "clear-off" and len(t.impls) == 1)`) fails sh only at :388; the both row is checked by `mc-pybroken` at :390 | | tests/acceptance/test_modelcheck.py:387 |
| tests/acceptance/test_modelcheck.py:387 | `_generate` -> `if True:` | | tests/acceptance/test_modelcheck.py:387 |
| tests/acceptance/test_modelcheck.py:388 | swap break above (same count, wrong impl) | | tests/acceptance/test_modelcheck.py:388 |
| tests/acceptance/test_modelcheck.py:390 | `_make_test` runs `/nonexistent` for py | | tests/acceptance/test_modelcheck.py:390 |
| BAD_MODELS "impls not a list" (test_modelcheck.py:150 loop) | `_impls` takes `value` as is, wrapping a non-list | | tests/acceptance/test_modelcheck.py:150 |
| BAD_MODELS "impls empty" | `if not names:` -> `if False:` | | tests/acceptance/test_modelcheck.py:150 |
| BAD_MODELS "impls unknown name" | `if name not in IMPLS:` -> `if False:` | | tests/acceptance/test_modelcheck.py:150 |
| BAD_MODELS "impls repeated name" | duplicate check -> `if False:` | | tests/acceptance/test_modelcheck.py:150 |
| base behavior: any `impls` rejected | `_object` optional list `("impls",)` -> `()` | the base | tests/acceptance/test_modelcheck.py:136 (default test), :153 (shipped models), :385 |
| tests/acceptance/test_stale_body.py:182 and :183 (two rows) | stale-body.py `if "/" not in argv[1]:` -> `if False:` | base behavior | tests/acceptance/test_stale_body.py:194 |
| tests/acceptance/test_stale_body_model.py:141 | same break | base behavior | tests/acceptance/test_stale_body_model.py:test_py_usage_check_repo (every state; failure inside ModelCase `_run_transition`) |
| the transition's stderr pattern naming the bad repo | stale-body.py message drops `: <repo>` | | test_py_usage_check_repo (every state) |

I deleted two assertions (the unmarked transition's sh/py tests still present) that no break could fail on their own, since the count assertion at :387 fails first.

## Build, codegen, lint

Build and codegen are unset. Lint pieces listed above pass; shellcheck not run (no .sh file touched).

## Invariant check

Merging stays gated: the script change adds a rejection before any `gh` call; no ready or merge path touched. Held.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None found beyond the ticket's bug.

## Out-of-scope findings

mutation-items.sh does not list the `BAD_MODELS` rows or the `UsageTest` table rows (it printed items only for test defs and assertions in test_modelcheck.py); the rows were covered by hand above.

## Verdict
verdict: needs_review
tip: b49313ed3e9872380e2004f34eaa240ad2dc6af4
