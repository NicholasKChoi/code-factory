# ENG-177 implementer report 5

- Ticket ENG-177, branch eng-177-cut-ci-time, tip 2b7e41a5b81568218704cb7623dde69dafd1004e (3 commits on origin/main 7992c24)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-177-cut-ci-time

## Files touched
- scripts/ci-shard.py: new; `ci-shard.py <index> <count>` prints module names of one shard (sorted test_*.py, position modulo count); exit 2 plus stderr message on bad args.
- .github/workflows/ci.yml: workflow-level `concurrency` (group = workflow + PR number or ref; cancel-in-progress only for `pull_request`); acceptance moved to its own `acceptance` matrix job (`shard: [1..6]`, fail-fast false, checkout + Python only) that calls `ci-shard.py ${{ strategy.job-index }} ${{ strategy.job-total }}` and runs `PYTHONPATH=tests/acceptance python3 -m unittest <modules>`; `check` keeps lint, bot deps, unit.
- tests/acceptance/test_ci_shard.py: new; script and workflow-text tests.

## Tests
- `test_ci_shard`: 6 tests pass (single-file run: `cd tests/acceptance && python3 -m unittest test_ci_shard`). Invariants: shards for every count 1..files+2 are disjoint and complete; an added file lands in exactly one shard; 9 invalid-argument rows exit non-zero with empty stdout; a listed module runs under the workflow's invocation form; the workflow's shard call takes index and count from the strategy context (fails on literal either, no call, no matrix); concurrency has a per-PR group term and an event-conditioned cancel.
- bot unit: 113 run, OK (36 skipped, no discord.py locally). Lint (commands.lint): pass; shellcheck ran if present. Build/codegen: not set. I did not run the full acceptance suite (acceptance-test's).
- Pre-existing tests edited: none.

## Doc claims
- ci-shard.py header: "Lists tests/acceptance/test_*.py beside this script's repo" and "exit 2 on bad args" match `main`/`parse`.
- No other docs changed. REPO.md `## CI behavior` is the ticket's On merge entry (state branch, not edited).

## Pinned outputs
None.

## Mutation checks
Ran in scratch `mutate-eng-177` (task branch, provisioning: none needed, stdlib only). tree-record before and after the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both (clean tree, nothing untracked). Each break was reset with `git checkout --`. Lines are in test_ci_shard.py.

| Item | Break | Failed at |
|------|-------|-----------|
| :79 guard (more than 10 files) | removed all but 5 acceptance test files | :79 |
| :24/:82/:83 cover test and each count row | `files[index::count][:-1]` for shard 0; `+ files[:1]` duplicate; `return 0` -> `return 3` | :83 (drop/dup), :82 via :24 (exit code) |
| :95 before-list, :98 after-list | glob `test_[a-b].py` / print skipping names with `new` | :95 / :98 |
| :113 rows, :116 :117 :118 | drop upper bound (`index <= count` and `0 <= index`), print error to stdout, exit 0, drop `ci-shard.py:` prefix | :116, :117, :116, :118 (each across the rows) |
| :122 listed contains name | names printed with `.py` (rejected alternative: file names, not module names) | :122 |
| :126 run passes | replaced test_verdict.py with a failing test / no tests | :126 |
| :136, :142-143 rows (literal count, literal index, no call, no matrix) | workflow edited with each | :136 (real workflow must be clean), rows' own variants fail through the same helper |
| :147, :153-154 concurrency rows | unconditional `true`, no PR term, no block | :147 |

A prior run showed two survivors (a redundant count<1 branch and a no-op matrix test); I deleted the branch, folded the matrix case into a row, and deleted an unfailable run-count assertion (`Ran N tests`). The row-level variant checks (`:142-143`, `:153-154`) mutate test-local text, so they check the helper, not the workflow; the workflow-side breaks above cover the real file.

## Unverified assumptions
Ticket's list is complete; no additions. Fakes: none (text matching of ci.yml stands in for Actions behavior).

## Not done (needs the PR)
- Live criteria 7 and 8 (cancel behavior, shard durations and links): need the pushed PR runs. Not measured here.

## Invariant check
Merging stays gated: no gh pr calls added. Others not touched.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 2b7e41a5b81568218704cb7623dde69dafd1004e
