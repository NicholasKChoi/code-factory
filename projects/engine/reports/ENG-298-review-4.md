# ENG-298 review 4

- Branch `eng-298-port-test-parallel`, tip `fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67`, base `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (one commit). Full review (first review of this ticket).
- Scratch: `worktrees/review-eng-298-port-test-parallel`.

## Blocking findings

1. `tests/acceptance/test_test_parallel.py:88-90` - test - The test `test_a_bad_argument_exits_2_naming_the_script_before_any_module_runs` (:97) claims every row names the script. But the three `-j` value rows (`-j 0`, `-j 01`, `-j 2x`) expect only `-j needs a positive integer, got '<v>'`, and the `assertIn` at :108 never checks the `test-parallel.py:` prefix for them. The name claim is checked only on the usage rows and the `no module` rows. A port that prints `test-parallel.sh: -j needs ...` (`scripts/test-parallel.py:60`) passes all three rows. The implementer's claim row for "names `test-parallel.py`" lists `msg-got` against the "got rows", but that break drops the quotes. It does not change the name, so no assertion checks that claim for these rows. The model's `jobs-*` transitions catching it does not downgrade this (Bar). Why it matters: acceptance criterion 2 requires a stderr line naming `test-parallel.py` for each bad `-j`, and the unit test claims it does that check. Direction: make the expected message of each of the three rows start with `test-parallel.py: `:
   - `"test-parallel.py: -j needs a positive integer, got '0'"`
   - `"test-parallel.py: -j needs a positive integer, got '01'"`
   - `"test-parallel.py: -j needs a positive integer, got '2x'"`

   The production change it must fail on: `scripts/test-parallel.py:60`, replace `{NAME}` with the literal `test-parallel.sh`. Precondition: the row's stderr now reads `test-parallel.py: -j needs a positive integer, got '0'`, and the current row passes on it. After the break the stderr reads `test-parallel.sh: -j needs ...`, and the row fails at :108. Record the break as a claim row for :97 in the implementer's Mutation checks.

## Acceptance criteria

1. Model loads, covers exits 0/1/2 and each input family, passes on both impls; a `return 0` mutation and an exit-1-for-bad-`-j` mutation fail it: **pass**. I read `models/test-parallel.json`. It has 4 states and 13 inputs (no args, named, `-j 1`, `-j 0`, `-j 01`, `-j 2x`, `-j` with no value, `-x`, a missing module alone and after a valid one, `-j` repeated both ways, `-j` after a module), and exits 0, 1 and 2. `origin.commit` is the PR base tip `c4a1099`. The implementer's record has the both-impl run, plus `ret0` failing 8 transitions and `exit1` failing all 16 exit-2 transitions. I ran no acceptance tests (agent rule).
2. Bad `-j` / unknown option / missing module exit 2 naming `test-parallel.py`, with no module run, also when listed after valid ones: **pass on behavior; the unit test fails the Bar** (finding 1). The model's `{script}` patterns check the name for every exit-2 transition. The unit test's marker check (:106) covers "no module started" on every row.
3. Default list and order: **pass**. In `OrderTest:116`, `helper` is the largest file, so including it would put it first. Size order b, c, a differs from name order. In `:124`, the given order c, b, a differs from both name and size order.
4. Concurrency cap: **pass**. `waiting_module` (bounded at 20 s) fails a serial run. `exclusive_module` with `O_EXCL` fails any overlap under `-j 1`.
5. Repo root and `PYTHONPATH`: **pass**. `ModuleEnvironmentTest:146` imports a sibling `helper_mod` and asserts `realpath(getcwd()) == root`.
6. Failure report: **pass**. In `ReportTest:156`, `test_b` finishes first and the logs come out in list order. Both streams are in the log, the summary is the last line, and the exit is 1. The all-pass case (:170) has no `===` line and exits 0.
7. Log dir: **pass**. The dir is seen under the test's `TMPDIR` while a module runs (:186). It is gone after a passing run (:187) and after a failing run (:192). The model predicate checks that no `cf-test-parallel.*` dir is left after every transition.
8. CLAUDE.md names `test-parallel.py` and no `.sh` form: **pass**. CLAUDE.md:11 reads `python3 scripts/test-parallel.py`. A grep of the whole tree for `test-parallel` finds only CLAUDE.md, `modelcheck.py:30` (`BASE_NAMES`), and this diff's new files. No doc, template, or prompt names `test-parallel.sh`.
9. `py_compile`, docstring = old header with the name changed, lint, allow-coverage, load-budget, existing assertions unchanged: **pass**. Header lines 2-12 of the `.sh`, with `# ` stripped and the name substituted, diff empty against the docstring. `commands.lint` exits 0 (it includes `py_compile`, `test_allow_coverage.py`, `test_load_budget.py` and `migration-check.sh`). No pre-existing test is edited.
10. Implementer report lists edited files and the final search result: **pass** (implementer-3, "Files touched" and "Final `test-parallel` search").
11. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The script runs `python3 -m unittest` per module and makes no `gh` call.
- Rules agree across agents, State upgrades are never skipped, No owner answer is lost, Plugin paths stay portable: **hold**. The diff touches no file under their `Paths:`, and no prompt, template, or bot file names the script.
- spec-checklist: the scope, naming, and "no gh pr create" items hold. No REPO.md field changes, so no migration is needed.

## Mutation record check

`mutation-items.sh check <task checkout> origin/main ENG-298-implementer-3.md` exited 0 and printed no item lines (it only skipped the sandbox's unreadable dotfile placeholders and the JSON model, which is not a test kind). Reading the claim rows turned up the gap in finding 1. All other claim rows cite a failing assertion that checks the claim.

## Port behavior probes

I ran the base `.sh` and the tip `.py` side by side from a fake root, with `LC_ALL=C` and the name and seconds normalised. Output and exit were identical for `-j --`, `--`, `-- test_ok`, `-j5 test_ok`, `-jj`, `--foo`, `-`, `""`, `-j 3 -- -j`, `-j " 1"`, and a module named twice. No log dir was left behind.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so section 3 was skipped.

## Non-blocking notes

- `scripts/test-parallel.py:68`: equal-size modules are ordered by codepoint name. `ls -S` breaks ties with `strcoll`, so under a non-C collation locale (such as `en_US.UTF-8`, where `_` is ignored at the first level) the start order of equal-size modules could differ. The ticket keeps this tie order out of scope. I could not reproduce it: this machine has only the C, C.utf8 and POSIX locales, and under those the two orders match. Impact is start order only.
- `scripts/test-parallel.py:114`: the failed log is read in text mode, so universal newlines turn `\r` into `\n`, and `errors="replace"` replaces non-UTF-8 bytes. `cat` passed bytes through. unittest output does not normally contain either.
- `scripts/test-parallel.py:66`: with `tests/acceptance` missing, `os.listdir` raises (traceback, exit 1). The `.sh` printed a `cd` error and `0/0`, exit 0. The plugin always ships the dir, so production cannot reach this.
- `tests/acceptance/test_test_parallel_model.py:15` imports helpers from another test module (`test_test_parallel`). This works because it imports only functions, but a shared helper module is the usual shape.
- `ReportTest:159` relies on a 0.5 s margin for `FAIL test_b` printing before `FAIL test_a`. It is likely enough under CI load; noted only in case it flakes.

## Coverage

- Reviewed: `scripts/test-parallel.py`, the deleted `scripts/test-parallel.sh` (base), `tests/acceptance/models/test-parallel.json`, `tests/acceptance/test_test_parallel.py`, `tests/acceptance/test_test_parallel_model.py`, `CLAUDE.md`. Compared against `modelcheck.py` (`ModelCase`, `_run_transition`, `_fresh_scratch`), `fixture.py` (`Scratch.run`, `TMPDIR`), the sibling `test_allow_model.py` (its `ModelOriginTest` shape at :102), `scripts/allow.py`, and design M7 "Ported script" and Behavior rules.
- REPO.md Review checklist: I applied "Every diff" (no REPO.md field change, no plugin path in prompts, no rule change) and "Scripts" (the header against parsing and exits; no git commands; the only destructive step is `rmtree` of the script's own `mkdtemp` dir). No REVIEW.md exists.
- I ran no acceptance or model tests (agent rule); results are from the implementer's record. No UI, so I did no UI inspection (`commands.preview` is empty). The LSP tool is not available.

## Required fixes

- [ ] tests/acceptance/test_test_parallel.py:88 - Change the expected messages of the `-j 0`, `-j 01` and `-j 2x` rows (lines 88-90) to `"test-parallel.py: -j needs a positive integer, got '0'"`, `"test-parallel.py: -j needs a positive integer, got '01'"` and `"test-parallel.py: -j needs a positive integer, got '2x'"`, so that the name claim of `test_a_bad_argument_exits_2_naming_the_script_before_any_module_runs` holds on every row. Mutation-check it: replace `{NAME}` with `test-parallel.sh` at `scripts/test-parallel.py:60`. Each of the three rows must then fail at :108 (before the break, stderr `test-parallel.py: -j needs ...`; after, `test-parallel.sh: -j needs ...`). Add that break as a claim row for :97.

## Verdict
verdict: REQUEST_CHANGES
tip: fb5f3d74d12d657ed7e7dbba4edce77d8ff84c67
text-only: no
