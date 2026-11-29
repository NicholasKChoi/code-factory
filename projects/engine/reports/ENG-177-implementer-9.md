# ENG-177 implementer report 9 (rework)

- Ticket ENG-177, branch eng-177-cut-ci-time, tip 70d08151970fc6a0000848254f138bec40279ce1 (2 new commits over 2b7e41a)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-177-cut-ci-time
- `checkout.sh task` reused the checkout, tip unchanged (2b7e41a); no origin/eng-177-cut-ci-time ref existed, so the own-commit check was skipped.
- Note: origin/main has moved past the branch's base (7992c24); `git diff --stat origin/main` therefore lists unrelated files. The branch's own change is the three files below. It is not rebased.

## Files touched
- .github/workflows/ci.yml: concurrency group non-PR term is now `github.run_id` (was `github.ref`).
- scripts/ci-shard.py: header line 6 now reads "Lists tests/acceptance/test_*.py in the repo that holds this script, sorted by name, and prints the module".
- tests/acceptance/test_ci_shard.py: cover test loads the script in-process (`in_process_names`, importlib); `concurrency_problem` also requires `github.run_id` in the group; new row "ref as non-PR term".

## Tests
- `cd tests/acceptance && python3 -m unittest test_ci_shard`: 6 pass (3.4 s, was ~25 s). Invariants as in report 5, plus the group's non-PR term is `github.run_id`.
- bot unit: 113 run, OK (36 skipped, no discord.py). Lint (commands.lint, py_compile and bash -n parts; shellcheck skipped if absent): pass. No codegen or build set. Acceptance suite not run.
- Pre-existing tests edited: none.

## Doc claims
- ci-shard.py header: "Lists tests/acceptance/test_*.py in the repo that holds this script": `main` takes the parent of the script's directory (`root`) and globs `tests/acceptance/test_*.py` there, sorted.

## Pinned outputs
None.

## Mutation checks
Ran in scratch `mutate-eng-177` (stdlib only, no provisioning). tree-record on the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, clean, identical. Scratch removed. Each break was applied by a script and reverted after its run. Line numbers are test_ci_shard.py at the tip.

| Item | Break | Failed at |
|------|-------|-----------|
| :27 :38 asserts (script exit) | ci-shard.py `return 0` -> `return 3`; in-process `assert code == 7` | :27 (via :110, :137), :38 (in-process) |
| :93-99 cover test, every count row | `files[index::count][:-1]` (drop a file); `+ files[:1]` (double-list); names with `.py`; glob `test_[a-b]*.py` | :99 on each |
| :95 guard | `assertGreater(len(every), 1000)` | :95 |
| :101-114 added-file test | same drop/double-list/glob breaks | :111, :114 |
| :116-134 invalid-arg rows | drop upper bound (`0 <= index`); drop lower bound (`index < count`); `index <= count`; error to stdout; drop `ci-shard.py:` prefix; `return 2` -> `return 0` | :132 (exit), :133 (stdout), :134 (prefix) |
| :138 :142 listed module runs | names with `.py` (rejected alternative: file names, not module names); exit-code break | :138; :142 via exit break |
| :151 real workflow, shard call | workflow literal `6` for count; literal `0` for index | :151 |
| :158-159 rows literal count / literal index | workflow written `${{strategy.job-total}}` / `${{strategy.job-index}}` (helper accepts, row's replace becomes a no-op) | :159 |
| :158-159 row no call | `shard_call_problem` last line returns None | :159 |
| :158-159 row no matrix | drop the no-matrix return in `shard_call_problem` | :159 |
| :162 real workflow, concurrency | `|| github.ref`; unconditional `true`; no PR term | :162 |
| :169-170 row unconditional | workflow written `${{github.event_name == 'pull_request'}}`; helper cancel check disabled | :170 |
| :169-170 row no per-PR term | workflow `number||github.run_id`; helper PR-term check disabled (run_id still in group, so only this check catches it) | :170 |
| :169-170 row ref as non-PR term | workflow `||github.run_id`; helper run_id check disabled | :170 |
| :169-170 row no block | workflow `concurrency :`; helper no-block return -> None | :170 |

## Unverified assumptions
No additions; ticket list stands. Text matching of ci.yml stands in for Actions behavior.

## Not done (needs the PR)
- Live criteria 7 and 8 (cancel behavior; slowest shard vs serial step with run links): need pushed PR runs; not measured.

## Invariant check
Merging stays gated: no gh calls added; ci-shard.py is stdlib and read-only.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 70d08151970fc6a0000848254f138bec40279ce1
