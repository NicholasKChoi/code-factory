# ENG-264 review 7

- Ticket: ENG-264 (state-machine model checker), risk standard, Type Feature, post-rework 1.
- Branch `eng-264-model-checker`, tip `9c451cb4618902d72862d859212feb205b526182`, base `origin/main` (`42dbe684f8ce2fb9f6349991b82937d2ef2b260c`).
- Full review, as the launch asked. No tip of this ticket has passed a gate. Review 5 bounced `b8b37525`. The rework is one commit, `9c451cb`, and it touches only `tests/acceptance/test_modelcheck.py`. I re-read the whole branch: `modelcheck.py`, the `fixture.py` diff, both test files, the toy files, and `ci.yml`.
- Scratch: `worktrees/review-eng-264-model-checker`, removed after this report.

## Blocking findings

None.

## Rework 1 required fixes

1. `test_modelcheck.py:319` - landed. `test_a_broken_toy_method_fails_its_tests` is one table, with rows `(name, overrides, outcome, failing_test, message)` under `subTest`.
   - It has the seven rows review 5 listed, with the overrides, outcomes, failing test names, and messages given there.
   - `"error"` reads `errors_of`, `"failure"` reads `report`, and `failing_test` is checked in `failed(result)` when it is set.
   - `boom` is now at module level (`:246`).
   - I traced each row against modelcheck.py:
     - `is_on`/`state_off` raising: `_call` at :350 turns the exception into a RuntimeError, so the test errors.
     - `state_on` building nothing: the fail at :367.
     - `is_off` always true: in `test_py_set_off`, `true == ["off", "on"]`, so the check at :383 fails.
     - `is_on` always false: after `set`, `true == []`, so the check at :381 fails.
     - `input_show` returning a `cwd` option: the RuntimeError at :356.
     - `input_clear` running `show`: in `test_py_clear_off`, exit 0 is not the expected 1, so the check at :371 fails.
2. `test_modelcheck.py:156` - landed verbatim: `self.assertIn(os.path.join(MODELS, "toy.json"), paths)`. `MODELS` and the glob share the `PLUGIN_ROOT` prefix, so the joined path matches the glob's output.

## Acceptance criteria

1. pass - `BAD_MODELS` (test_modelcheck.py:74-107) has one row per Scope 1 rule. That includes the state-plus-star double cover (:101), the star-only reachable state accepted (:129), and the state with no inbound edge rejected (:106). The file and the key are asserted at :142-143.
2. pass - `stream_problem` (modelcheck.py:241) checks the line count first, then runs `re.search` on each line and pattern pair in order. Unit rows are at :164-175, and the rows for generated tests are at :350-361. `{script}` is `re.escape(basename(path))` (modelcheck.py:373). The escaped, not-a-regex, and dot-literal rows cover it.
3. pass - missing method (:313). The raising predicate and raising builder are the "error" rows of the :319 table. The disjointness check is the "two predicates true" row.
4. pass - both impls are generated and pass (:291, :303). A `*` transition runs once per state (:307-308), and each run gets a fresh `Scratch` (:311).
5. pass - with no live `.sh`, the history copy runs (:402). A live `.sh` that differs only in its `set` output fails only `test_sh_set_off` (:408-416).
6. pass - :363-368.
7. pass - :418-429. `CI` is read at run time (modelcheck.py:283).
8. pass - test_fixture.py:162-182. Existing callers are unchanged: the new keywords default to `None`, and no current caller passes a `.py` path.
9. pass - test_fixture.py:186-198, and file modes at :200-208.
10. pass - test_modelcheck.py:182-200.
11. pass - :154-159, which now asserts first that `toy.json` is among the globbed paths.
12. pass (by the record) - `git diff --stat origin/main...HEAD` lists neither `scripts/model.py` nor `tests/acceptance/test_model.py`. Implementer report 6 records `test_model test_modelcheck test_ci_shard test_fixture` at 78 OK, and the reverse order at 46 OK. Review runs no acceptance tests.
13. pass - I ran `commands.lint` in the scratch and it exited 0: bash -n, py_compile, shellcheck, allow-coverage (19 OK), load-budget (8 OK), and migration-check.
14. pass - see Invariants touched.

## Invariants touched

- Merging stays gated (the ticket names it for `scripts/**`; the diff touches no `scripts/` file): holds. The code calls only `git cat-file`, `git archive`, `tar`, `bash`, and `sys.executable`. It makes no `gh` call, and `ci.yml` only gains `fetch-depth: 0`.
- No other invariant's `Paths:` matches the changed paths (`tests/acceptance/**`, `.github/**`). No spec-checklist item with `Paths:` matches. The items without `Paths:` (Contracts, Scope, Naming) hold.

## Contract and scope

- `load_model` matches the design's key table and Totality paragraph (design/M7.md). Out of scope is respected: no real model, no `plugin` module, no `retired` flag, no loop helpers.
- Pre-existing tests edited: none. test_fixture.py only gains classes, and the seven tables tests replaced were tests this branch added.
- Mutation record: `mutation-items.sh check <task checkout> origin/main implementer-4 implementer-6` printed nothing on stdout and exited 0. Its one stderr notice says it skipped `models/toy.json` as not a test file. The task checkout is at the tip with a clean status.
- I read the claim rows for the new items:
  - :319 has one claim row per table row. The message breaks fail at :338, and the failing-test breaks (no py impl) fail at :340.
  - :156 has an item row whose break is an empty glob, failing at :156.
  - Every other item's lines were remapped from report 4 against test text that did not change, and production code is unchanged since report 4, so its breaks still apply.
- Doc claims: no docstring or comment changed in this rework. The ones checked in review 5 are unchanged and still true.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this step was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- test_modelcheck.py:329 - the "unknown option" row has `outcome` `"failure"`, but `_input` (modelcheck.py:356) raises a RuntimeError, so the generated test errors and does not fail. The row passes because `"failure"` reads `report()`, which joins failures and errors, as review 5 directed. The label is loose, not wrong in effect. Relabeling the row `"error"` would make the column exact.
- Implementer report 6's Mutation checks section has two problems:
  - The table header is repeated (lines 38-41).
  - The trailing prose cites `test_modelcheck.py:343`/`:354` for the stream rows, but the table rows (and the file) put them at :350/:361.
  These are cosmetic, and the script check reads the rows.
- Carried from review 5, still open:
  - modelcheck.py:244 - `splitlines()` also splits on `\r` and other separators.
  - fixture.py:90 - the `input` keyword shadows the builtin.
  - modelcheck.py:210 - the 7-40 hex rule is not stated in the design.

## Coverage

- Reviewed: `.github/workflows/ci.yml`, `tests/acceptance/fixture.py`, `tests/acceptance/modelcheck.py`, `tests/acceptance/models/toy.{json,py,sh}`, `tests/acceptance/test_fixture.py`, `tests/acceptance/test_modelcheck.py`.
- Also read: REPO.md, LESSONS.md, CONTEXT.md, INVARIANTS.md, spec-checklist.md, PROJECT.md, the ticket, review 5, and implementer reports 4 and 6.
- The LESSONS.md git-version entry applies to `tests/acceptance/**`. The new tests rely only on git exit codes, `rev-parse HEAD`, and `ls-tree`/`show` output, not on version-dependent behavior.
- REPO.md Review checklist: the Every diff steps hold, since there is no REPO.md, state-format, or prompt change. The Scripts, Engine prompts, Bot, and Hook sections do not match the changed paths.
- Not run, by role: the acceptance suite and these test files. The LSP tool was not available.

## Verdict

verdict: APPROVE
tip: 9c451cb4618902d72862d859212feb205b526182
