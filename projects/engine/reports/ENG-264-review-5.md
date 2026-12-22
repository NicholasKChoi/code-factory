# ENG-264 review 5

- Ticket: ENG-264 (state-machine model checker), risk standard, Type Feature.
- Branch `eng-264-model-checker`, tip `b8b37525e7b18ffc1d66b71efac63e84bf706a94`, base `origin/main` (`42dbe684f8ce2fb9f6349991b82937d2ef2b260c`). First review of this ticket (no earlier review or acceptance-test report), so the whole branch was reviewed.
- Scratch: `worktrees/review-eng-264-model-checker`, removed after this report.

## Blocking findings

1. `tests/acceptance/test_modelcheck.py:330` (with `:335`, `:344`, and the same-shape `:314`, `:320`, `:326`, `:340`) - convention - seven test blocks the diff adds have one body: `result = run_suite(toy_class(<one override>))`, then an `assertIn` of an expected message (via `report` or `errors_of`), and for `:330`/`:335`/`:344` an `assertIn` of the failing generated test's name. `:330`, `:335`, and `:344` differ only in the override, the failing test name, and the message. That is three or more blocks with the same setup that differ only in input and expected value, which common.md Tests says must be one table. It is always blocking under the Bar. Direction: merge them into one table test, e.g. `test_a_broken_toy_method_fails_its_tests`. Each row is `(name, overrides, outcome, failing_test, message)`, where `outcome` is `"error"` (check `errors_of(result)`, which keeps the "errors, not fails" claim of `:314`/`:320`) or `"failure"` (check `report(result)`), and `failing_test` is the generated test name to find in `failed(result)`, or `None`. Run each row under `self.subTest(name)`. Rows: raising `is_on` (error, `"is_on raised ValueError: boom"`); raising `state_off` (error, `"state_off raised ValueError: boom"`); `state_on` that builds nothing (failure, `"is_on is false after state_on"`); `is_off` always true (failure, `test_py_set_off`, `"states are not disjoint"`); `is_on` always false (failure, `test_py_set_off`, `"is_on is false after the input"`); `input_show` returning a `cwd` option (failure, `"input_show must return"`); `input_clear` running `show` (failure, `test_py_clear_off`, `"exit code"`). Keep the `boom` helper at module level. Record one claim row per row in the mutation checks. The breaks already recorded for these tests (modelcheck.py:350, :366, :382, :376/:380, :355, :371) still apply per row.
2. `tests/acceptance/test_modelcheck.py:155` - test - `test_every_shipped_model_loads` loops over `glob(MODELS/*.json)` and passes when the glob is empty. Its meaning depends on the data, and common.md Tests says such a test first asserts the data condition. If `models/toy.json` is removed or renamed, or `MODELS` points at the wrong directory, the test passes while checking nothing. Direction: after the glob, add `self.assertIn(os.path.join(MODELS, "toy.json"), paths)`. It fails when `tests/acceptance/models/toy.json` is deleted or `MODELS` is changed to another dir (before: `paths` holds toy.json, so the assertion passes; after: `paths` is `[]`, so it fails). Record it in the mutation checks.

## Acceptance criteria

1. pass - `load_model` rules: `BAD_MODELS` (test_modelcheck.py:74-107) has one row per Scope 1 rule. It includes the state-plus-star double cover (`:101`), the star-only reachable state accepted (`:129`), and the no-inbound-edge state rejected (`:106`). `:142`/`:143` check the file and the key path. The per-row breaks are in the implementer record.
2. pass - `stream_problem` (modelcheck.py:241) checks the line count, then `re.search` pairwise. Unit rows are at `:162-177`, and the generated-test rows (order, extra, fewer, empty stdout/stderr) at `:357-368`. `{script}` is `re.escape(basename(path))` (modelcheck.py:373), checked by the escaped/not-a-regex/dot rows.
3. pass - missing method (`:308`), raising predicate/builder (`:314`, `:320`), and disjointness (`:330`). Their layout is finding 1.
4. pass - both impls pass (`:295` `wasSuccessful`, `:413`). Star per state (`:302`/`:303`), fresh `Scratch` per run (`:306`).
5. pass - history copy runs without a live `.sh` (`:409`). A live `.sh` that differs only in `set` output fails only `test_sh_set_off` (`:415-423`), so the live file ran.
6. pass - `:370-375`.
7. pass - `:425-436`. `CI` is read at run time (modelcheck.py:283), and `test.fail` is a failure.
8. pass - test_fixture.py:162-182. Existing callers are unchanged: every non-`.py` path still runs under bash, the new keywords are keyword-only with `None` defaults, and no existing caller passes a `.py` path (grep found none).
9. pass - test_fixture.py:186-198 (content equals `git show`, same dir on the second call, intact after `first.cleanup()`). Modes are checked at `:200-208`.
10. pass - `:180-199`. The pinned commit's `scripts/*.sh` are 41 executable plus 30 other files, and the set test compares names.
11. pass - `:154-158`. It currently loads the one shipped model. The vacuous-glob gap is finding 2.
12. pass (by the record) - `git diff --stat origin/main...HEAD` lists neither `scripts/model.py` nor `tests/acceptance/test_model.py`. The implementer ran `test_model test_modelcheck ...` in both orders, both OK. Review runs no acceptance tests. Module names do not collide (`modelcheck` vs `model`).
13. pass - I ran `commands.lint` in the scratch: exit 0 (bash -n, py_compile, shellcheck, allow-coverage 19 OK, load-budget 8 OK, migration-check).
14. pass - see Invariants.

## Invariants touched

- Merging stays gated (`scripts/**` named by the ticket; the diff touches no `scripts/` file): holds. The new code calls only `git archive`, `git cat-file`, `tar`, `bash`, and `sys.executable`. It makes no `gh` call and opens, readies, or merges no PR. `ci.yml` only gains `fetch-depth: 0`.
- No other invariant's `Paths:` matches (`tests/acceptance/**`, `.github/**`).

## Contract and scope

- The design's key table and Totality paragraph (design/M7.md) match `load_model`. `impossible` with `*` in `from` or `input` is accepted, as the design table allows.
- Out of scope respected: no real model, no `plugin` module, no `retired` flag, no loop helpers. `scripts/model.py` and `test_model.py` are untouched.
- The design says `old_scripts` extracts "into the scratch root". The ticket overrides that (not under a `Scratch` root), and the code follows the ticket.
- Pre-existing tests edited: none. test_fixture.py only gains classes.
- Mutation record: `mutation-items.sh check` (task checkout, `origin/main`, implementer-4) printed nothing on stdout and exited 0. Its one stderr line was a notice that it skipped `models/toy.json` as not a test file. I read each test name's claims against its claim rows: every claim has a row whose failing line is that claim's own assertion.
- Doc claims: I checked every docstring in the list against the code (`modelcheck` module docstring, `stream_problem`, `py_name`, `missing_models`, `require_history`, `Scratch.run`, `Scratch.old_scripts`, toy headers). Each is true, and none says more than the code does.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- modelcheck.py:244 - `str.splitlines()` also splits on `\r`, `\f`, `\x1c`-`\x1e`, and ` `, not only `\n`. A ported script that prints a carriage-return progress line would be counted as more lines than the design's "successive lines" means. `text.split("\n")` with the trailing empty element dropped would follow the design exactly. None of the 42 scripts is known to print `\r`, so this is only a note.
- fixture.py:90 - `Scratch.run` gained `input=None` beyond the ticket's signature. It is needed to carry the `stdin` option, and existing callers are unaffected. The name shadows the builtin inside the method, which is harmless there.
- modelcheck.py:210 - `origin.commit` is limited to 7-40 lowercase hex. The design table does not state this rule; it guards the `git archive` argument and matches `old_scripts`. Fine, but the design could record it.
- models/toy.json:3 - `origin.path` `scripts/toy.sh` does not exist at the pinned commit. It is only reached through `HistoryTest`, which rewrites the commit, so it is harmless.
- test_modelcheck.py:256 - `ToyModel` at module level runs its 14 generated tests under discovery, which is intended. Its `seen` list is shared across those runs and only grows.

## Coverage

- Reviewed: `.github/workflows/ci.yml`, `tests/acceptance/fixture.py`, `tests/acceptance/modelcheck.py`, `tests/acceptance/models/toy.{json,py,sh}`, `tests/acceptance/test_fixture.py`, `tests/acceptance/test_modelcheck.py`. Also read: design/M7.md (State machine model), INVARIANTS.md, spec-checklist.md, LESSONS.md (the git-version lesson for `tests/acceptance/**`: the tests branch only on git exit codes and `rev-parse HEAD`, not on branch names or message wording), and the exemplar `test_lock.py` table style.
- REPO.md Review checklist: Every diff steps apply and hold (no REPO.md, state-format, or prompt change). The Scripts, Engine prompts, Bot, and Hook sections do not match the changed paths.
- Not run (by role): the acceptance suite and these test files. LSP not available.

## Required fixes

- [ ] tests/acceptance/test_modelcheck.py:330 - Merge the same-shape tests at :314, :320, :326, :330, :335, :340, :344 into one table test (e.g. `test_a_broken_toy_method_fails_its_tests`). Each row is `(name, overrides, outcome "error"|"failure", failing_test or None, message)`: `outcome` "error" checks `errors_of(result)`, "failure" checks `report(result)`, and `failing_test` is checked in `failed(result)` when set. Run each row under `subTest`, with the seven rows listed in finding 1. Record one claim row per row in the mutation checks.
- [ ] tests/acceptance/test_modelcheck.py:155 - After the glob, assert `self.assertIn(os.path.join(MODELS, "toy.json"), paths)`, so the loop cannot pass over an empty or misdirected models dir. It fails when `tests/acceptance/models/toy.json` is deleted or `MODELS` points elsewhere (before: `paths` holds toy.json; after: `[]`). Record it in the mutation checks.

## Verdict

verdict: REQUEST_CHANGES
tip: b8b37525e7b18ffc1d66b71efac63e84bf706a94
text-only: no
