# ENG-314 review 6

Branch eng-314-stale-body-repo-no-slash, tip b49313ed3e9872380e2004f34eaa240ad2dc6af4, base origin/main
(2 commits: 6ecb3ff7 the script fix, b49313ed the per-transition `impls` marker). Full review (first
review of this ticket; no earlier review or acceptance-test report exists).

## Blocking findings

None.

## Acceptance criteria

1. pass - `scripts/stale-body.py:65-66` rejects a slash-less repo through `usage` (exit 2, `stale-body.py: repo is not host/owner/repo: <arg>` plus the usage lines) inside the `check` arm, before the PR checks and before any `gh` call. `test_stale_body.py:182-183` (with and without PR 57) assert exit 2, the script name in stderr, empty stdout, no gh call, unchanged reports listing. No traceback: the model transition `usage-check-repo` pins every stderr line (6 patterns) for the py impl. Base failure recorded (implementer-2: `1 != 2` at the exit-code assertion; implementer-5: base-behavior break fails :194).
2. pass - existing `check` rows and assertions untouched; only rows added to the `UsageTest` table.
3. pass - `_impls` (`modelcheck.py:142-151`) plus optional key at :155; four `BAD_MODELS` rows (`test_modelcheck.py:78-81`) each pin `transitions[0].impls: <message>`, and the shared loop asserts the file path. `test_impls_default_to_both_and_a_listed_value_is_kept` (:133) accepts a valid list; at the base the key is an unknown key, so it fails.
4. pass - `_generate` (:328) filters by `t.impls`; `test_impls_limit_the_generated_tests_of_their_transition_only` (:380) asserts the exact clear_off test set and the total count (2*7-2+len(expected)), so ignoring the key or dropping an unmarked transition's `sh` test fails :387/:388. `_check_total`/`_check_reachable` never read `impls`; the toy loads with `clear-off` (sole cover of its pair) marked `py`-only.
5. pass - `load_model('models/stale-body.json')` (run by hand) loads, total, 123 transitions, only `usage-check-repo` is `('py',)`; `origin.commit` unchanged (0e8336a). Pass on both impls taken from implementer-5's run (263 pass); review runs no acceptance tests.
6. pass - diff adds rows/tests only; no pre-existing assertion changed; implementer lists none edited.
7. pass - see invariants.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. The change adds only a usage rejection before any `gh` call; no PR create/ready/merge path.
- Others (Rules agree across agents, State upgrades, No owner answer is lost, Plugin paths portable): paths not touched.

## Contract / checklist

- spec-checklist: Key surfaces unaffected (model format goes to CONTEXT.md via the ticket's On merge line); no Out of scope item implemented (one-slash validation, retired flag, origin.commit all untouched); no open questions; names (`IMPLS`, `_impls`, `impls`) state intent. "No new gh pr create/ready/merge": none.
- Doc claims: modelcheck.py docstring "a transition's optional `impls` list (`sh`, `py`) limits its tests to the impls it names; totality and reachability count every transition either way" is true per `_generate` :328 and `_check_total` :185 / `_check_reachable` :199. `stale-body.py` header ("2: usage error, with a stderr message and no gh call or change") now holds for this input; `references/manage/prs.md` relies only on that header.
- Mutation record: `mutation-items.sh check <task checkout> origin/main implementer-2 implementer-5` printed only `skipped tests/acceptance/models/stale-body.json: unrecognized test file kind`, exit 0 (items covered, hash current). Read by hand: each table row (UsageTest rows, BAD_MODELS rows, the three impls rows) has a break whose failing line is that item's own assertion (:150 assertRaises for the BAD_MODELS breaks that make the model load; :194 exit-code assertion; :387/:388 count and set).
- Bug record: present; the failing assertion is the exit code, which is the bug.
- Fix at the cause: the check is at the argument-validation block the Context names; the later `repo.split` left as is per Scope.

## Linter

`commands.lint` run in the review scratch: bash -n, py_compile, test_allow_coverage (20 OK), test_load_budget (8 OK), migration-check all passed. No issues.

## Review bot

REPO.md has no `reviewBot` block; skipped.

## Conventions

- Error messages follow siblings (`usage("pr is not a number: " + value)` at `stale-body.py:59`, `usage("bad reason: ...")` :74).
- `_impls` follows `_patterns`/`_id_map` (`modelcheck.py:123-139`): `_list` then `_fail(path, where, ...)`; optional key passed the way `load_model` passes `("impossible",)` at :222-223.
- New `GeneratedTestsTest` case reuses `edited_models`, `toy_class`, `generated_names`, `run_suite`, and a row table like `test_a_stream_that_differs_from_its_patterns_fails_the_transition` (:360).
- UsageTest rows added to the existing table as the ticket directs.

## Correctness

- `_impls` check order is safe on hostile values: an unhashable element (`[[1]]`) fails the membership check before `set(names)`, so no TypeError escapes as a non-ModelError.
- The loop lambda in the new test captures `impls` per iteration but the class is built in the same iteration, so no late-binding bug.
- Repo check runs before `num(p)`, so a slash-less repo with a bad PR reports the repo; both are usage errors with exit 2, no ordering contract.

## UI inspection

Not run: no UI in the diff and `commands.preview` is empty.

## Non-blocking notes

- `tests/acceptance/modelcheck.py:10`: the edited docstring line is about 170 characters; the rest of the paragraph wraps near 105-115. Rewrap the paragraph when next touched (simplify can do it).
- `test_stale_body.py` `UsageTest` checks the reports dir listing, not the log's contents, so a break that appended to the existing log before rejecting would pass the table; the model test's state predicates cover part of that. Pre-existing table shape, ticket-prescribed.
- Implementer-5's record folds two name claims ("defaults to both" for :133, "py-only gets py test only" for :380) into item rows instead of separate `claim <file:line>` rows. The claim words, break, and failing assertion (:137, :387) are all present and check those claims, so treated as covered.
- `mutation-items.sh` does not list table rows (`BAD_MODELS`, `UsageTest`) or JSON model rows as items; the implementer covered them by hand. Out-of-scope tooling gap, already noted in implementer-5.

## Coverage

Reviewed every changed file: `scripts/stale-body.py`, `tests/acceptance/modelcheck.py` (whole file), `tests/acceptance/models/stale-body.json` (diff), `tests/acceptance/test_modelcheck.py` (new tests and helpers they use), `tests/acceptance/test_stale_body.py` (UsageTest and setup), `tests/acceptance/test_stale_body_model.py` (diff). Grepped all `load_model`/`Transition`/generated-test consumers (`test_allow.py`, `test_checkout_model.py`, `test_merge_model.py`): none affected. REPO.md Review checklist: Every diff (no REPO.md field change, no prompt rule change) and Scripts (usage header matches parsing and exit 2; no git or destructive step added) applied. Acceptance tests not run (review rule).

## Verdict
verdict: APPROVE
tip: b49313ed3e9872380e2004f34eaa240ad2dc6af4
