# ENG-298 review 6

- Branch `eng-298-port-test-parallel`, tip `ba692edb83ae5fd9e29bbc960575a9daeed7c435`, base `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (two commits).
- Rework 1 of my own bounce (review 4, tip `fb5f3d7`, `text-only: no`). The delta `fb5f3d7..ba692ed` was checked in full. The rest of the branch was re-read against review 4: `scripts/test-parallel.py`, the model JSON, the model test, and CLAUDE.md are unchanged since then.
- Scratch: `worktrees/review-eng-298-port-test-parallel`.

## Blocking findings

None.

## Rework check

- Required fix 1 (`tests/acceptance/test_test_parallel.py:88`): **landed verbatim**. Lines 88-90 now expect `"test-parallel.py: -j needs a positive integer, got '0'"`, `'01'` and `'2x'`. The delta changes only those three strings, and nothing else in the branch.
- Can it fail? I traced the break `scripts/test-parallel.py:60` `{NAME}` -> `test-parallel.sh`. The stderr becomes `test-parallel.sh: -j needs a positive integer, got '0'`, which does not contain the expected `test-parallel.py: ...` string, so `assertIn` at :108 fails on each of the three rows. That matches the implementer-5 `name-sh` claim row for :97, which records the failing message.

## Acceptance criteria

1. Model loads, covers exits 0/1/2 and each input family, passes on both impls; the mutations fail it: **pass** (unchanged since review 4; implementer-3 record).
2. A bad `-j`, an unknown option, or a missing module exits 2 naming `test-parallel.py` with no module run: **pass**. The unit test now checks the name on every row (:88-94, :108) and no module start on every row (:106).
3. Default list, largest first, `test_*` only; named order kept: **pass** (`OrderTest:116`, `:124`).
4. Concurrency cap: **pass** (`ConcurrencyTest:132`, `:138`).
5. Repo root and `PYTHONPATH`: **pass** (`ModuleEnvironmentTest:146`).
6. Failure report order, both streams, summary, exit 1; an all-pass run has no `===` line and exits 0: **pass** (`ReportTest:156`, `:170`).
7. The log dir is under `$TMPDIR` and is removed after a passing run and after a failing run: **pass** (`LogDirTest:178`, `:189`; model predicate).
8. CLAUDE.md names `test-parallel.py` and no `.sh` form: **pass**. CLAUDE.md:11 reads `python3 scripts/test-parallel.py`. `git grep test-parallel` (migrations excluded) finds only CLAUDE.md, `modelcheck.py:30`, and this diff's own files.
9. `py_compile`, the docstring, lint, allow-coverage, and load-budget pass, and existing assertions are unchanged: **pass**. `commands.lint` exited 0 at the tip (allow_coverage 20 OK, load_budget 8 OK). The docstring matched the header in review 4 and has not changed. No pre-existing test is edited.
10. The implementer report lists edited files and the final search: **pass** (implementer-3; implementer-5 "Files touched").
11. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Merging stays gated: **holds**. The script makes no `gh` call.
- Rules agree across agents, State upgrades are never skipped, No owner answer is lost, Plugin paths stay portable: **hold**. The diff touches no file under their `Paths:`.
- spec-checklist: the scope and naming items and the "no gh pr create" item hold. No migration is needed.

## Mutation record check

I ran `mutation-items.sh check <task checkout> origin/main ENG-298-implementer-3.md ENG-298-implementer-5.md`. It exited 0 and printed only the skip of the JSON model, which is not a test kind. No acceptance-test report exists, so I used no `--skip-hash` and no `--skip-item`. I read the claim rows: the :97 name claim now cites `name-sh` failing at :108, and that assertion checks the claim.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped this section.

## Non-blocking notes

The notes from review 4 still stand: `ls -S` tie order under non-C locales, text-mode log read, `os.listdir` on a missing dir, the model test importing helpers from `test_test_parallel`, and the 0.5 s margin in `ReportTest`. None is changed by this delta.

## Coverage

- Reviewed: the delta `tests/acceptance/test_test_parallel.py:88-90`. I re-read `scripts/test-parallel.py`, `tests/acceptance/test_test_parallel.py`, the base `scripts/test-parallel.sh`, and the CLAUDE.md diff.
- REPO.md Review checklist: I applied "Every diff" and "Scripts", as in review 4. No REVIEW.md exists.
- No acceptance or model tests were run (agent rule). There is no UI (`commands.preview` is empty). The LSP tool is not available.

## Verdict
verdict: APPROVE
tip: ba692edb83ae5fd9e29bbc960575a9daeed7c435
