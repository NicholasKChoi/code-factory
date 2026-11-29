# ENG-185 implementer report 5

- Ticket ENG-185, branch eng-185-standalone-pr-base-check, tip 163485c005b3b6916cfbd19e638ef4447df119ca
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-185-standalone-pr-base-check (new; no own-commit check needed)

## Files touched
- scripts/pr.sh: `stacked_standalone` python check and the `create` refusal (stderr message naming the base, exit 2, before any gh call); header `create` paragraph and exit-2 list.
- agents/tech-lead.md: step 4 says a standalone base is `baseBranch` and exit 2 is reported as NEEDS_HUMAN_REVIEW with the script's message.
- commands/manage.md: Batch gate list says a standalone task's base entry is `baseBranch`.
- docs/guide.md: `PR` row says `pr.sh` refuses a standalone PR stacked on another task's branch.
- tests/acceptance/test_pr.py: `CreateTest.rows`/`create` helpers and three tests.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_pr.py`: 20 pass (`bot/tests` unit suite: 113 ok, 36 skipped without discord.py).
- Invariants: standalone base is never a graph row's branch; milestone ids and the base branch are unchanged; refusal makes no gh call.
- No acceptance spec file added beyond test_pr.py, which is the `commands.acceptance` harness file itself; run singly as above.
- Pre-existing tests edited: none (existing `create` tests use base `main`, the graph branch cell is `b`, so none needed a pinned base). Only the import line gained `GRAPH_HEADER`.

## Doc claims
- scripts/pr.sh header: "A standalone PR (any given id has milestone `none`) bases on the base branch: when <base> equals the `branch` cell of any graph row, it prints a stderr message naming <base> and exits 2 with no gh call. A milestone id with any base is not checked." True via `stacked_standalone` and the `$refused == 1` branch.
- tech-lead.md / manage.md / guide.md sentences as quoted in the diff; each describes that same check.

## Bug regression
- Base a15e37b4c77ebbe2f33e98f2541e98126a225aa7, scratch regress-185 with the new test file: `python3 -m unittest discover -s tests/acceptance -p test_pr.py`.
- Fails: `test_standalone_pr_on_another_rows_branch_is_refused` and `test_batch_with_one_standalone_id_refuses_the_stacked_base`, `AssertionError: 0 != 2 : created #57 ...` (test_pr.py:98 and :106). Scratch removed.

## Mutation checks
Run in scratch `mutate-185` (provisioning: none needed, stdlib python only). tree-record before and after on the task checkout: no status entries, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times (match). Each break reset; `git diff --exit-code` clean.

| item (test_pr.py) | break (scripts/pr.sh) | failing assertion |
|---|---|---|
| :94 test, :98 returncode 2 | `[[ $refused == 1 ]]` to `== 0` (base behavior, no refusal) | :98 (and :106) |
| :100 / :108 no gh calls | gh pr create called before refusal `exit 2` | :100 / :108 |
| :99 / :107 stderr names base | message drops `$base` | :99 / :107 |
| :102 test, batch of several ids, one standalone | `standalone` only tests `ids[0]` (rejected alternative) | :106 |
| :110 row "standalone on the base branch", :117 | refuse every base (`standalone and base`) | :117 |
| :110 row "milestone on a dependency branch", :117 | every row treated as standalone | :117 (second subtest) |
| :118 base passed to gh | `--base main` hard-coded | :118 |
| :119 exactly one gh call per create | extra `gh auth status` call before create | :119 |

## Stages
- codegen, build: not set. lint: `bash -n`, `py_compile`, `shellcheck -S warning` on scripts/pr.sh all pass. Unit suite passes.

## Invariant check
Rules agree across agents: tech-lead, manage.md, guide, and the pr.sh header state the same rule and exit. Merging stays gated: no new gh call. Plugin paths: no absolute paths added.

## Unverified assumptions added
none.

## Out-of-scope findings
none.

## Verdict
verdict: needs_review
tip: 163485c005b3b6916cfbd19e638ef4447df119ca
