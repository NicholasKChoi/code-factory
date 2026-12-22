# ENG-298 implementer report 3

- Ticket: ENG-298, Port test-parallel.sh to test-parallel.py
- Branch: `eng-298-port-test-parallel` (no `origin/<branch>` ref existed before the `checkout.sh task` call, so no own-commit check applies)
- Base: `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (the model's `origin.commit`)
- Tip: `fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67` (one commit)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-298-port-test-parallel`

## Files touched

- `scripts/test-parallel.py` (new): the port. Docstring is the `.sh` header with `test-parallel.sh` changed to `test-parallel.py`. Stdlib only.
- `scripts/test-parallel.sh` (deleted).
- `tests/acceptance/models/test-parallel.json` (new): total model, 4 states x 13 inputs, 31 transitions, exits 0/1/2.
- `tests/acceptance/test_test_parallel_model.py` (new): one `ModelCase` subclass, `MODEL = "test-parallel"`, plus `ModelOriginTest` asserting the live `.sh` is gone.
- `tests/acceptance/test_test_parallel.py` (new): cases for the acceptance criteria the model cannot state (argument rejection before any module runs, default and named order, the `-j` cap both ways, cwd and `PYTHONPATH`, report order, log dir). Also holds `passing_module`/`failing_module`, which the model test imports.
- `CLAUDE.md`: the run bullet now says `python3 scripts/test-parallel.py`.

## Order of work

I wrote the model first and ran it with `scripts/test-parallel.sh` still live: 62 generated tests passed (31 transitions x `sh` and `py`; the `py` impl already existed in the tree by then), and only `ModelOriginTest` failed, as expected while the `.sh` was present. After `git rm` of the `.sh` the whole module passes (73 tests across both files, `sh` impl read from `git archive` of `c4a1099`). The work is one commit, not the four-step commit sequence.

## Final `test-parallel` search

Searched `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, `README.md`, `CLAUDE.md`, `tests/`, `.github/`, and the state dir's `REPO.md`, `CONTEXT.md`, `INVARIANTS.md`, `LESSONS.md`, `PROJECT.md`. Remaining hits: `CLAUDE.md` (edited), `tests/acceptance/modelcheck.py:30` (`BASE_NAMES` entry `"test-parallel"`, a name list that stays), and this ticket's own new files. No script prints or parses a line naming `test-parallel.sh`, so no parser needs both forms. No allow-rule, allow-table, allow-coverage or Layouts line changed. `migrations/*` untouched.

## Behavior notes (kept from the `.sh`)

- With no `test_*.py` module the `.sh` prints `ls: cannot access 'test_*.py': No such file or directory` to stderr (from `ls`), then `0/0 modules passed in 0s`, exit 0. The model records it and the `.py` prints the same stderr line verbatim. This is a quirk to BACKLOG, not fixed here. The model inputs set `LC_ALL=C` so the `ls` wording is stable.
- `.py` keeps getopts behavior: `-j5` and `-j 5` both work, `--` ends options, `-` alone is a module name, an unknown option or `-j` with no value prints the usage line and exits 2, the last `-j` wins, and `-j` after a module name is a module name.
- Tie order for equal-size modules is by name; the `.sh` used `ls -S`'s locale tie order. Not modeled (ticket says keep, out of scope); noted for BACKLOG.
- Default job count is `len(os.sched_getaffinity(0))`, the same CPU set `nproc` reports.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_test_parallel*.py'`: 73 tests, OK (63 model tests: 31 transitions x 2 impls, plus the origin test; 10 in `test_test_parallel.py`). Repeated the unit file 3 times for flakiness after fixing a race in the report-order case (module `test_a` now waits 0.5 s after `test_b`'s marker so `test_b`'s FAIL line always prints first).
- `python3 scripts/test-parallel.py -j 8 test_allow_model test_test_parallel`: 2/2 passed (exercises the port end to end).
- `python3 -m unittest discover -s bot/tests` (`commands.unit`): OK, skipped=66 (discord.py absent locally, as `REPO.md` says).
- `commands.lint` (includes `py_compile`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`): exit 0.
- `test_modelcheck.py`: 35 tests OK (the missing-model check sees `models/test-parallel.json`).
- No acceptance spec in the ticket's sense beyond the files above; they ran as single files (`-p test_test_parallel.py`, `-p test_test_parallel_model.py`), `commands.acceptanceSetup` is empty.
- Invariants encoded: exit 2 before any module starts on every bad argument; `-j` cap holds both ways; each module runs from the repo root with `tests/acceptance` on `PYTHONPATH`; failed logs print in list order after all status lines; the log dir is created under `$TMPDIR` and never remains.

## Pre-existing tests edited

None.

## Doc claims

- `scripts/test-parallel.py` module docstring: the old header, `test-parallel.sh` changed to `test-parallel.py` on the `Usage:` line. Each claim there (default `nproc`, largest first, per-module `PYTHONPATH=tests/acceptance python3 -m unittest <module>` from the repo root, line forms, exits 0/1/2, logs removed on exit) is checked by `test_test_parallel.py` and the model.
- `parse`: "(jobs, modules). Option parsing stops at the first argument that is not an option." True: `parse` loop (`argv[n].startswith("-")`), row `['test_ok', '-j', '1']`.
- `run_module`: "True when `python3 -m unittest <module>` passes; its stdout and stderr go to `<logs>/<module>.log`." True: `run_module` opens that log and passes `stderr=subprocess.STDOUT`.
- `CLAUDE.md`: "Run the whole acceptance suite locally with `python3 scripts/test-parallel.py` (one process per module, `-j` to cap it)": `-j` is the cap per `ConcurrencyTest`.
- Model `states`/`inputs` meanings in `test-parallel.json` describe the stub worlds built by `test_test_parallel_model.py`.

## Pinned outputs

- `ls: cannot access 'test_*.py': No such file or directory` (stderr) and `0/0 modules passed in <n>s`, exit 0: model `no-modules-default`, `no-modules-serial`, `no-modules-repeat-last` (inputs `` , `-j 1`, `-j 0 -j 1` on a tree with only `helper.py`). Pinned because the ticket says record the `.sh` as observed.
- `-j 0 -j 1` runs (last `-j` wins), `-j 1 -j 0` exits 2 with `got '0'`: model `*-repeat-last`, `repeat-bad`.
- `test_small -j 1` exits 2 with `no module tests/acceptance/-j.py`: model `*-option-after-module`.

## Mutation checks

`mutation-items.sh` run the table was built from: `at fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67 94002b32362b752e`

All breaks ran in the scratch `mutate-eng-298` (created by `checkout.sh scratch ... mutate-eng-298 eng-298-port-test-parallel eng-298-port-test-parallel`, recreated after each test-file edit so it always held the final tip's tests; no dependencies to provision, so no provisioning command beyond the checkout). Each break was a one-off edit of `scripts/test-parallel.py` run by a script outside the checkout, then `git checkout -- scripts/test-parallel.py`; `git diff --exit-code` was clean after each. Both test modules ran per break (`test_test_parallel`, and `test_test_parallel_model -k test_py_`), under `timeout`.
`tree-record.sh` of the task checkout, taken outside the sandbox because the sandbox's placeholder dotfiles make it fail inside: before, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (clean status, empty listing); after, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (clean status). The two match. (The tree was clean and committed in both, so the hash is the same; later test-file edits were committed through `git commit --amend` before the final scratch, not made in the scratch.)

Breaks (names refer to the edit of `scripts/test-parallel.py`):
`ret0` `return 1 if count else 0` -> `return 0`; `ret1` -> `return 1`; `exit1` `die`'s `sys.exit(2)` -> `sys.exit(1)`; `stdout-die` `die` also prints to stdout; `usage-sh` USAGE says `test-parallel.sh`; `name-sh` NAME says `test-parallel.sh`; `msg-got` drops the quotes in `got '<jobs>'`; `msg-nomodule` message drops `tests/acceptance/`; `ignore-j` `max_workers = len(modules)`; `jobs-plus1` `min(jobs + 1, ...)`; `serial` `max_workers=1`; `no-pythonpath` env without `PYTHONPATH`; `cwd-acceptance` run from `tests/acceptance` with an absolute `PYTHONPATH`; `dotted-module` no `PYTHONPATH`, module run as `tests.acceptance.<module>`; `size-asc` smallest first; `name-order` sort by name only; `include-helper` glob `*.py`; `named-sorted` sort named modules by name; `named-by-size` sort named modules by size (the rejected alternative: apply the default order to named modules); `finish-order-logs` print failed logs in finish order; `list-order-lines` print status lines in list order after all finish (rejected alternative to "as it ends"); `stderr-dropped`/`stdout-dropped` log keeps one stream; `total-count` summary prints total as the passed count; `ok-word`/`all-ok`/`fail-word` status word changed; `always-log` print every module's log; `tmp-slash` log dir made under the fake root instead of `$TMPDIR`; `no-rmtree` never remove the log dir; `rm-on-pass` remove only after a passing run; `fail-rc` pass test `returncode != 1`; `no-ls-line` drop the `ls:` stderr line; `zero-ok` `[0-9]+`; `zero-only-ok` `0|[1-9][0-9]*`; `leading-zero-ok` `[0-9]*[1-9][0-9]*`; `word-ok` `re.match` instead of `re.fullmatch` (the rejected alternative to a whole-value check); `missing-value-ok` missing `-j` value defaults to 1; `unknown-ok` an unknown option is skipped; `permute` options after a module are honored (the rejected alternative: GNU-style option permutation); `late-die` the missing-module check runs after the modules before it ran; `no-root-from-file` repo root from the cwd.

| item | break | alternative | failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_test_parallel.py:39 | `serial` | none (a serial impl) | `self.assertLess(...'the other module never started')` at :39, raised inside the stub after 20 s; shown in the failing output of :79 |
| tests/acceptance/test_test_parallel.py:79 | `ret1` (exit 1 on an all-pass run) | none | `test_test_parallel.py:79` |
| tests/acceptance/test_test_parallel.py:97 | `exit1` | none | `test_test_parallel.py:105` |
| claim tests/acceptance/test_test_parallel.py:97 exits 2 | `exit1` | none | `test_test_parallel.py:105` (all 7 rows) |
| claim tests/acceptance/test_test_parallel.py:97 before any module runs | `late-die` | die after running the earlier modules | `test_test_parallel.py:106` (rows `test_ok test_missing`, `test_ok -j 1`) |
| claim tests/acceptance/test_test_parallel.py:97 stdout stays empty | `stdout-die` | none | `test_test_parallel.py:107` |
| claim tests/acceptance/test_test_parallel.py:97 names `test-parallel.py` | `usage-sh`, `name-sh`, `msg-got`, `msg-nomodule` | none | `test_test_parallel.py:108` (usage rows; `got` rows; `no module` rows respectively) |
| tests/acceptance/test_test_parallel.py:101 | `zero-only-ok` / `leading-zero-ok` / `word-ok` / `missing-value-ok` / `unknown-ok` / `late-die` / `permute`, one per row | `word-ok` is a prefix match instead of a whole-value match; `permute` is the permuting parser | `test_test_parallel.py:105` or `:106`, only the row named: `-j 0`, `-j 01`, `-j 2x`, `-j`, `-x`, `test_ok test_missing`, `test_ok -j 1` each failed alone |
| tests/acceptance/test_test_parallel.py:105 | `exit1` | none | `test_test_parallel.py:105` |
| tests/acceptance/test_test_parallel.py:106 | `late-die` | none | `test_test_parallel.py:106` |
| tests/acceptance/test_test_parallel.py:107 | `stdout-die` | none | `test_test_parallel.py:107` |
| tests/acceptance/test_test_parallel.py:108 | `name-sh` | none | `test_test_parallel.py:108` |
| tests/acceptance/test_test_parallel.py:116 | `size-asc` | name order via `name-order` | `test_test_parallel.py:121` |
| claim tests/acceptance/test_test_parallel.py:116 only the `test_*.py` files | `include-helper` | none | `test_test_parallel.py:121` |
| claim tests/acceptance/test_test_parallel.py:116 largest first | `size-asc`, `name-order` | name order (the alphabetical order of the stub names differs from size order) | `test_test_parallel.py:121` |
| tests/acceptance/test_test_parallel.py:121 | `size-asc` | name order via `name-order` | `test_test_parallel.py:121` |
| tests/acceptance/test_test_parallel.py:124 | `named-by-size` | size order | `test_test_parallel.py:127` |
| claim tests/acceptance/test_test_parallel.py:124 order given, not sorted | `named-sorted`, `named-by-size` | sort by name; sort by size | `test_test_parallel.py:127` |
| tests/acceptance/test_test_parallel.py:127 | `named-by-size` | size order | `test_test_parallel.py:127` |
| tests/acceptance/test_test_parallel.py:132 | `serial` | none | `test_test_parallel.py:136` (and the stub's :39) |
| claim tests/acceptance/test_test_parallel.py:132 two modules at once | `serial` | none | `test_test_parallel.py:136` |
| tests/acceptance/test_test_parallel.py:138 | `ignore-j`, `jobs-plus1` | none | `test_test_parallel.py:142` |
| claim tests/acceptance/test_test_parallel.py:138 never overlaps | `ignore-j`, `jobs-plus1` (cap one too high) | none | `test_test_parallel.py:142` |
| tests/acceptance/test_test_parallel.py:146 | `cwd-acceptance` | none | stub assertion at :151, shown in the output of `:152` |
| claim tests/acceptance/test_test_parallel.py:146 repo root | `cwd-acceptance` | none | stub assertion at :151, shown in the output of `:152` |
| claim tests/acceptance/test_test_parallel.py:146 acceptance dir on `PYTHONPATH` | `dotted-module` | module run by dotted name, so the module imports but its sibling helper does not | the stub's `import helper_mod` (:150), shown in the output of `:152`; `no-pythonpath` also fails it |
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

Each `test` item row carries one break; the `claim` rows below it carry the break for each claim its name makes.

Model transitions (generated tests, `models/test-parallel.json`, not printed by `mutation-items.sh`), failures seen under the breaks above, `py` impl:
- exit 0/1 results: `ret0` fails the 8 `one-fails-*`/`both-fail-*` transitions; `ret1` fails the 7 `all-pass-*` and `no-modules-*` ones.
- exit 2: `exit1` fails 16 transitions (all 2-exit ones); `usage-sh` fails exactly `jobs-missing` and `unknown-option`; `msg-got` exactly `jobs-zero`, `jobs-leading-zero`, `jobs-word`, `repeat-bad`; `msg-nomodule` the 10 `no module` transitions.
- `-j` validation: `zero-ok` fails `jobs-zero`, `jobs-leading-zero`, `repeat-bad`; `leading-zero-ok` fails only `jobs-leading-zero`; `word-ok` only `jobs-word`; `missing-value-ok` only `jobs-missing`; `unknown-ok` only `unknown-option`; `permute` the three `*-option-after-module`.
- order: `size-asc`/`name-order` fail the `serial`, `repeat-last` and `both-fail-default` transitions; `named-by-size` the `*-named` ones; `named-sorted` fails `no-modules-missing-last` and `no-modules-option-after-module`, and the unit case :127 (the model's two-module `named` input cannot tell given order from name order).
- `no-ls-line` fails the three `no-modules-*` run transitions; `include-helper` 12; `no-rmtree` 15; `tmp-slash` fails none (the model checks no leftover, the unit case :186 checks where it is made).
- Breaks no model transition fails: `serial`, `cwd-acceptance`, `dotted-module`, `finish-order-logs`, `tmp-slash`, caught by the unit cases above. The model claims none of these.

## Codegen, build, lint

- Codegen: not set. Build: not set.
- Lint (`commands.lint`): exit 0.
- `python3 -m py_compile scripts/test-parallel.py`: passes.

## Invariant check

- Merging stays gated: the script runs test modules and opens no PR. Upheld.
- Rules agree across agents; State upgrades never skipped; No owner answer lost: not touched.
- Plugin paths stay portable: `CLAUDE.md` says `python3 scripts/test-parallel.py`, a repo-relative path as before; no prompt or template names the script.

## Unverified assumptions added

None added. The three in the ticket held: a `ModelCase` subclass can override `_run_transition` and `_fresh_scratch` to run a copy of the impl in a fake plugin root (done by wrapping `self.s.run`); `git archive c4a1099 scripts` holds `test-parallel.sh` (the `sh` impl ran); `python3 -m unittest <module>` from the fake root with `PYTHONPATH=tests/acceptance` imports a stub and a helper beside it.

## Defects fixed in code this ticket adds

- `test_test_parallel.py` argument cases: a marker file left by one row made every later row fail on the wrong check; the marker is now removed before each row.
- `test_test_parallel.py` report-order case: a race between two failing modules could flip the `FAIL` line order; `test_a` now waits 0.5 s after `test_b`'s marker.
- Default-order and named-order cases first used names whose alphabetical order equalled size order, so a name-sort break passed; the stubs were renamed (`test_wide`, `test_a/b/c` with sizes unlike their names).

## Out-of-scope findings

None in code the diff does not touch. For BACKLOG (recorded behavior, not fixed): the `ls: cannot access 'test_*.py'` stderr line and exit 0 when no `test_*.py` exists (now printed verbatim by the `.py`); locale-dependent tie order of equal-size modules.

## Verdict
verdict: needs_review
tip: fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67
