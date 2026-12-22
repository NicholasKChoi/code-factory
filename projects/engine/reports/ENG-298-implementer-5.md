# ENG-298 implementer report 5 (Rework 1)

- Ticket: ENG-298, Port test-parallel.sh to test-parallel.py
- Branch: `eng-298-port-test-parallel`; no `origin/<branch>` ref existed before the `checkout.sh task` call, so no own-commit check applies. The pre-call tip was `fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67`.
- Base: `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`
- Tip: `ba692edb83ae5fd9e29bbc960575a9daeed7c435` (a second commit on top of `fb5f3d7`)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-298-port-test-parallel`

## Required fixes (Rework 1)

- [x] tests/acceptance/test_test_parallel.py:88 - the `-j 0`, `-j 01` and `-j 2x` rows (lines 88-90) now expect `test-parallel.py: -j needs a positive integer, got '<value>'`, so the name claim holds on every row. The `{NAME}` to `test-parallel.sh` break at `scripts/test-parallel.py:60` is a claim row for :97 below.

Nothing else changed. `scripts/test-parallel.py` is untouched.

## Files touched

- `tests/acceptance/test_test_parallel.py`: lines 88-90, the three expected `-j` messages now start with `test-parallel.py: `.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_test_parallel*.py'`: 73 tests, OK.
- `commands.lint` via `run.sh`: exit 0 (includes `py_compile`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`).
- Codegen and build are not set.
- No acceptance spec was added or edited beyond the existing test files; `commands.acceptanceSetup` is empty.

## Pre-existing tests edited

None (the file is new on this branch).

## Doc claims

None added or changed.

## Pinned outputs

None new. `test_a_bad_argument_exits_2_naming_the_script_before_any_module_runs` pins `test-parallel.py: -j needs a positive integer, got '0'`, `got '01'` and `got '2x'` for the inputs `-j 0`, `-j 01` and `-j 2x`.

## Mutation checks

`mutation-items.sh` run the table was built from: `at ba692edb83ae5fd9e29bbc960575a9daeed7c435 7a993a15da7446f9`

The item list is the same 33 items as in report 3. Only the expected strings at :88-90 changed, so no line number moved.

The breaks ran in the scratch `mutate-eng-298` (`checkout.sh scratch ... mutate-eng-298 eng-298-port-test-parallel eng-298-port-test-parallel`), created after the commit, so it held the final tip's tests. No dependencies exist to provision, so no provisioning command ran beyond the checkout. Each break was run as `PYTHONPATH=tests/acceptance python3 -m unittest test_test_parallel...` under `timeout`. After each break, `git checkout -- scripts/test-parallel.py` and `git diff --exit-code` were clean. The scratch was then removed.
`tree-record.sh` of the task checkout, taken before the scratch (after the commit) and after its removal: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (clean status, empty listing) both times. The two match.

The new break is `name-sh`: `scripts/test-parallel.py:60` `{NAME}` changed to `test-parallel.sh`. It failed the `-j 0`, `-j 01` and `-j 2x` rows, each at :108 alone. For `-j 0` the message was `AssertionError: "test-parallel.py: -j needs a positive integer, got '0'" not found in "test-parallel.sh: -j needs a positive integer, got '0'"`. The `-j 01` and `-j 2x` rows failed the same way. Before the edit those three rows passed under this break, because they matched only the `-j needs ...` suffix.

The breaks for the other rows were run in report 3 against the same production code and the same assertions. They are carried here with the `name-sh` break extended:

| item | break | alternative | failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_test_parallel.py:39 | `serial` (`max_workers=1`) | none (a serial impl) | `self.assertLess(...'the other module never started')` at :39, shown in the failing output of :79 |
| tests/acceptance/test_test_parallel.py:79 | `ret1` (exit 1 on an all-pass run) | none | `test_test_parallel.py:79` |
| tests/acceptance/test_test_parallel.py:97 | `exit1` | none | `test_test_parallel.py:105` |
| claim tests/acceptance/test_test_parallel.py:97 exits 2 | `exit1` | none | `test_test_parallel.py:105` (all 7 rows) |
| claim tests/acceptance/test_test_parallel.py:97 before any module runs | `late-die` | die after running the earlier modules | `test_test_parallel.py:106` |
| claim tests/acceptance/test_test_parallel.py:97 stdout stays empty | `stdout-die` | none | `test_test_parallel.py:107` |
| claim tests/acceptance/test_test_parallel.py:97 names `test-parallel.py` | `name-sh` (`{NAME}` to `test-parallel.sh` at :60) on the `-j 0`, `-j 01`, `-j 2x` rows; `usage-sh` on the usage rows; `msg-nomodule` on the `no module` rows | none | `test_test_parallel.py:108` |
| tests/acceptance/test_test_parallel.py:101 | one break per row: `zero-only-ok`, `leading-zero-ok`, `word-ok`, `missing-value-ok`, `unknown-ok`, `late-die`, `permute` | `word-ok` prefix match; `permute` GNU-style option permutation | `test_test_parallel.py:105` or `:106`, only the named row |
| tests/acceptance/test_test_parallel.py:105 | `exit1` | none | `test_test_parallel.py:105` |
| tests/acceptance/test_test_parallel.py:106 | `late-die` | none | `test_test_parallel.py:106` |
| tests/acceptance/test_test_parallel.py:107 | `stdout-die` | none | `test_test_parallel.py:107` |
| tests/acceptance/test_test_parallel.py:108 | `name-sh` | none | `test_test_parallel.py:108` (re-run this pass; rows `-j 0`, `-j 01`, `-j 2x`) |
| tests/acceptance/test_test_parallel.py:116 | `size-asc` | name order via `name-order` | `test_test_parallel.py:121` |
| claim tests/acceptance/test_test_parallel.py:116 only the `test_*.py` files | `include-helper` | none | `test_test_parallel.py:121` |
| claim tests/acceptance/test_test_parallel.py:116 largest first | `size-asc`, `name-order` | name order | `test_test_parallel.py:121` |
| tests/acceptance/test_test_parallel.py:121 | `size-asc` | name order via `name-order` | `test_test_parallel.py:121` |
| tests/acceptance/test_test_parallel.py:124 | `named-by-size` | size order | `test_test_parallel.py:127` |
| claim tests/acceptance/test_test_parallel.py:124 order given, not sorted | `named-sorted`, `named-by-size` | sort by name; sort by size | `test_test_parallel.py:127` |
| tests/acceptance/test_test_parallel.py:127 | `named-by-size` | size order | `test_test_parallel.py:127` |
| tests/acceptance/test_test_parallel.py:132 | `serial` | none | `test_test_parallel.py:136` |
| claim tests/acceptance/test_test_parallel.py:132 two modules at once | `serial` | none | `test_test_parallel.py:136` |
| tests/acceptance/test_test_parallel.py:138 | `ignore-j`, `jobs-plus1` | none | `test_test_parallel.py:142` |
| claim tests/acceptance/test_test_parallel.py:138 never overlaps | `ignore-j`, `jobs-plus1` | none | `test_test_parallel.py:142` |
| tests/acceptance/test_test_parallel.py:146 | `cwd-acceptance` | none | stub assertion at :151, shown in the output of :152 |
| claim tests/acceptance/test_test_parallel.py:146 repo root | `cwd-acceptance` | none | stub assertion at :151, shown in the output of :152 |
| claim tests/acceptance/test_test_parallel.py:146 acceptance dir on `PYTHONPATH` | `dotted-module`, `no-pythonpath` | module run by dotted name | the stub's `import helper_mod` (:150), shown in the output of :152 |
| tests/acceptance/test_test_parallel.py:151 | `cwd-acceptance` | none | stub assertion :151 |
| tests/acceptance/test_test_parallel.py:156 | `finish-order-logs` | finish order | `test_test_parallel.py:164` |
| claim tests/acceptance/test_test_parallel.py:156 exit 1 | `ret0` | none | `test_test_parallel.py:162` |
| claim tests/acceptance/test_test_parallel.py:156 stdout and stderr both in the log | `stderr-dropped`, `stdout-dropped` | none | `test_test_parallel.py:164` |
| claim tests/acceptance/test_test_parallel.py:156 logs follow all status lines, in list order | `finish-order-logs` | finish order | `test_test_parallel.py:164` |
| claim tests/acceptance/test_test_parallel.py:156 status lines as modules end | `list-order-lines` | collect and print in list order | `test_test_parallel.py:164` |
| claim tests/acceptance/test_test_parallel.py:156 summary line | `total-count` | none | `test_test_parallel.py:164` |
| tests/acceptance/test_test_parallel.py:162 | `ret0` | none | `test_test_parallel.py:162` |
| tests/acceptance/test_test_parallel.py:164 | `finish-order-logs`, `fail-word`, `all-ok` | none | `test_test_parallel.py:164` |
| tests/acceptance/test_test_parallel.py:170 | `always-log` | none | `test_test_parallel.py:173` |
| claim tests/acceptance/test_test_parallel.py:170 no `===` line | `always-log` | none | `test_test_parallel.py:173` |
| claim tests/acceptance/test_test_parallel.py:170 ok line and summary | `ok-word` | none | `test_test_parallel.py:174` |
| tests/acceptance/test_test_parallel.py:173 | `always-log` | none | `test_test_parallel.py:173` |
| tests/acceptance/test_test_parallel.py:174 | `ok-word` | none | `test_test_parallel.py:174` |
| tests/acceptance/test_test_parallel.py:178 | `no-rmtree` | none | `test_test_parallel.py:187` |
| claim tests/acceptance/test_test_parallel.py:178 log dir under `$TMPDIR` while running | `tmp-slash` | none | `test_test_parallel.py:186` |
| claim tests/acceptance/test_test_parallel.py:178 removed after a passing run | `no-rmtree` | none | `test_test_parallel.py:187` |
| tests/acceptance/test_test_parallel.py:186 | `tmp-slash` | none | `test_test_parallel.py:186` |
| tests/acceptance/test_test_parallel.py:187 | `no-rmtree` | none | `test_test_parallel.py:187` |
| tests/acceptance/test_test_parallel.py:189 | `rm-on-pass` | none | `test_test_parallel.py:192` |
| claim tests/acceptance/test_test_parallel.py:189 removed after a failing run | `rm-on-pass` | none | `test_test_parallel.py:192` |
| claim tests/acceptance/test_test_parallel.py:189 the run fails | `fail-rc` | none | `test_test_parallel.py:191` |
| tests/acceptance/test_test_parallel.py:191 | `ret0` | none | `test_test_parallel.py:191` |
| tests/acceptance/test_test_parallel.py:192 | `rm-on-pass` | none | `test_test_parallel.py:192` |
| tests/acceptance/test_test_parallel_model.py:143 | restore `scripts/test-parallel.sh` in a scratch | none | `test_test_parallel_model.py:144` |
| tests/acceptance/test_test_parallel_model.py:144 | restore `scripts/test-parallel.sh` in a scratch | none | `test_test_parallel_model.py:144` |

## Codegen, build, lint

- Codegen and build: not set.
- Lint: exit 0.

## Invariant check

No invariant is affected: a test-only edit, and the production script is unchanged.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

- `test_test_parallel.py:88-90`: three `-j` rows did not check the script name in the message, so a `.sh` name there went unseen. Covered by the break above.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: ba692edb83ae5fd9e29bbc960575a9daeed7c435
