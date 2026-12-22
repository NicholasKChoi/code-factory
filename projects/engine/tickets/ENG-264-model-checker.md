# ENG-264: Add the state-machine model checker for script ports

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the checker only reads and runs scripts under test and opens no PR)
- **Unverified assumptions**: `git archive <commit> scripts` run in the plugin repo yields a tar stream holding `scripts/` as it was at that commit, with file modes kept; `actions/checkout@v7` with `fetch-depth: 0` fetches the history that holds the pinned commit `42dbe684f8ce2fb9f6349991b82937d2ef2b260c`; a `.sh` run as `bash <extracted path>` from a directory other than the live plugin root finds its sibling scripts by its own location (`$here`), not by the live root
- **LOC estimate**: 350 (`tests/acceptance/modelcheck.py` about 300: loader, validation, totality and reachability, `ModelCase`; `fixture.py` `Scratch.run` dispatch and `old_scripts` about 50; tests and the `ci.yml` lines excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: `design/M7.md` Modules, "State machine model", Behavior rules "model checker" rows, criterion M7.6; `plans/M7.md` row A and Design questions 4-6

## Context

M7 ports every `scripts/*.sh` to Python, and each port must pass a total state-machine model on both the old `.sh` and the new `.py`. This ticket adds the shared checker and the harness pieces it needs, so every port ticket only writes a model JSON and a test class. The checker module is `modelcheck.py` and its test is `test_modelcheck.py`: `model.py` and `test_model.py` would collide with `scripts/model.py` and its existing test, which stays untouched.

## Scope

Pointers are to where to look; the milestone design (State machine model, Impls) owns the format and rules, and its names are used exactly.

1. `tests/acceptance/modelcheck.py` (new), stdlib only, hand-read JSON:
   - `load_model(path) -> Model` and `ModelError`. Every rule the design's key table and Totality paragraph state is a `ModelError` that names the model file and the key path (or the pair, state, or transition id involved). Rules to cover: unknown key; missing required key; wrong type; `kind` outside `one-shot`/`stateful`/`loop`; id not matching `^[a-z][a-z0-9-]*$`; empty `states` or `inputs`; `initial` empty or not a subset of `states`; duplicate transition id; a `from`, `to`, or `input` naming nothing; an `exit` outside `exits`; an `exits` code no transition uses; a regex that does not compile; an `impossible` entry with an empty `why`; a (state, input) pair covered twice or not at all (a specific-state transition plus a `*` transition on the same input counts as twice); a state not reachable from `initial` (`=` is a self-loop, a `*` transition is an edge from every state).
   - `stdout`/`stderr` matching: the stream's lines pair with the patterns in order, each by `re.search`, and the line count equals the pattern count, so `[]` means an empty stream. `{script}` is replaced by `re.escape` of the file name of the impl under test (`<name>.sh` or `<py name>.py`).
   - `ModelCase(ScratchCase)`: a subclass sets `MODEL = "<name>"` and defines `state_<id>`, `is_<id>`, and `input_<id>` methods (a `-` in an id is `_` in the method name). A missing method fails at class creation and names the method. A class with no `MODEL` generates nothing. For each transition and each impl it generates one test, which: builds a fresh `Scratch` (for a `*` transition, one fresh `Scratch` per state), calls the `from` builder, asserts the `from` predicate, runs the input, then asserts exit code, stdout and stderr patterns, the `to` predicate, and that no other state's predicate is true. A predicate or builder that raises errors the test and names the method. `input_<id>` returns `(argv, options)` with `env` and `stdin` options.
   - Impls: `py` runs `scripts/<py name>.py` and is generated only when that file exists; the py name is the script name, mapped through `RENAMES` from the `plugin` module in `scripts/` when that module exists (a separate ticket adds it; until then the name maps to itself). `sh` runs the live `scripts/<name>.sh` while it exists, otherwise `<old>/scripts/<name>.sh` with `<old>` from `Scratch.old_scripts(origin.commit)`.
   - A `sh` test whose `origin.commit` is not in the local repo's history is skipped with a reason; under `CI=true` (read when the test runs) it fails.
   - A `ModelCase` subclass may override the resolved script paths and the history repo, so the toy test below runs without a real ported script.
   - A function that, given the 42 base names and a plugin root, returns the names whose `.sh` is gone and whose `tests/acceptance/models/<name>.json` is missing.
2. `tests/acceptance/fixture.py`: `Scratch.run(path, *args, cwd=None, env=None, check=False, impl=None)` picks the interpreter by extension (`.py` runs `sys.executable`, `.sh` runs `bash`); `impl` (`py` or `sh`, `None` by default) forces one, and is passed only by `ModelCase`. Add `Scratch.old_scripts(commit) -> dir`: the directory holds `scripts/` as at `commit` (from `git archive` in the plugin repo). It is extracted once per commit per process into a directory that is not under a `Scratch` root and is removed at process exit (as `_Template` does), so one scratch's cleanup never removes it.
3. `.github/workflows/ci.yml`: both `actions/checkout` steps (jobs `check` and `acceptance`) set `fetch-depth: 0`.
4. `tests/acceptance/test_modelcheck.py` (new), and `tests/acceptance/models/` with the toy files a model test needs (a toy script, its `.py` twin, and its model JSON; the history repo for the `sh` impl is built by the test in a temp dir). Tests of `fixture.py` additions may go in `tests/acceptance/test_fixture.py`. Constant of the 42 base names: the `scripts/*.sh` base names at `42dbe684f8ce2fb9f6349991b82937d2ef2b260c`, with `run` listed as `run`. A model is required only once that name's `.sh` is gone, so the check passes at the base.
5. Existing tests: `Scratch.run` keeps its behavior for every current caller (all pass a `.sh` path, or never pass `impl`), so existing tests keep their assertions. `test_ci_shard.py` reads `ci.yml` and must keep passing; the CI shard list picks up the new test file by glob with no edit.
6. Docs and comments made untrue: none found. Searched the docs, README, CLAUDE.md, the prompt files, and the docstring of `fixture.py` for statements that `Scratch.run` always runs `bash` or that CI checks out at depth 1; no match.

**Out of scope:** any `models/<name>.json` or `test_<name>_model.py` of a real script; the `plugin` module and `RENAMES`; changing `scripts/model.py` or `tests/acceptance/test_model.py`; the per-model `retired` flag and variant-list `input_<id>` (design Extension points); property-based inputs; modeling interleaving or concurrency; `loop`-kind harness helpers (stub steps, fake `gh`), which the first loop model ticket adds.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `load_model` accepts a valid model and raises `ModelError` naming the file and the key or id involved for each rule listed in Scope item 1: one bad model per rule, including a pair covered twice by a specific-state transition plus a `*` transition, a state reachable only through a `*` edge accepted, and a state with no inbound edge rejected
- [ ] A transition's `stdout`/`stderr` patterns are checked line by line in order: a test fails when lines arrive in a different order, when the stream has an extra line, or has fewer lines than patterns, and a `[]` stream fails on any output; `{script}` expands to the file name of the impl under test, escaped
- [ ] A `ModelCase` subclass missing a `state_`, `is_`, or `input_` method fails at class creation naming it; a predicate that raises errors its test naming the method; two predicates true at once fail the test (the toy covers all three)
- [ ] A toy script modeled in both impls: the generated tests pass for `py` and for `sh`; a `*` transition runs once per state; each test starts from a fresh `Scratch`
- [ ] With the toy's live `.sh` absent, the `sh` impl runs the copy from the history repo at `origin.commit`; with a live `.sh` present, it runs the live file and not the history copy (the two differ in output, and the test sees the live one)
- [ ] With no `.py` present, no `py` test is generated; with one present, it is
- [ ] A `sh` test whose commit is not in history is skipped with a reason, and fails when `CI=true` at the time the test runs
- [ ] `Scratch.run` runs a `.py` path under `sys.executable` and a `.sh` path under `bash`, and `impl` forces the other interpreter on the same path; existing tests keep their assertions
- [ ] `Scratch.old_scripts("42dbe684f8ce2fb9f6349991b82937d2ef2b260c")` returns a directory whose `scripts/lock.sh` equals the file at that commit; a second call returns the same directory, still intact after the first `Scratch` was cleaned up
- [ ] The missing-model check reports a base name whose `.sh` is gone and whose model file is absent, and does not report one whose `.sh` still exists or whose model file exists (a temp plugin root feeds the cases); run on this repo it reports nothing; a test asserts the 42-name constant equals the `.sh` base names at the pinned commit
- [ ] Every JSON under `tests/acceptance/models/` loads without `ModelError`
- [ ] Every `actions/checkout` step in `.github/workflows/ci.yml` sets `fetch-depth: 0` (a test reads the file)
- [ ] `tests/acceptance/test_model.py` and `scripts/model.py` are unchanged, and both the chooser's tests and `test_modelcheck.py` pass in one process regardless of order
- [ ] `commands.lint` and the load-budget and allow-coverage tests pass
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-21 (review)
Source: reports/ENG-264-review-5.md; passed tips: none; bounced tip: b8b37525e7b18ffc1d66b71efac63e84bf706a94

### Required fixes
- [ ] tests/acceptance/test_modelcheck.py:330 - Merge the same-shape tests at :314, :320, :326, :330, :335, :340, :344 into one table test (e.g. `test_a_broken_toy_method_fails_its_tests`). Each row is `(name, overrides, outcome "error"|"failure", failing_test or None, message)`: `outcome` "error" checks `errors_of(result)`, "failure" checks `report(result)`, and `failing_test` is checked in `failed(result)` when set. Run each row under `subTest`, with the seven rows listed in finding 1. Record one claim row per row in the mutation checks.
- [ ] tests/acceptance/test_modelcheck.py:155 - After the glob, assert `self.assertIn(os.path.join(MODELS, "toy.json"), paths)`, so the loop cannot pass over an empty or misdirected models dir. It fails when `tests/acceptance/models/toy.json` is deleted or `MODELS` points elsewhere (before: `paths` holds toy.json; after: `[]`). Record it in the mutation checks.
