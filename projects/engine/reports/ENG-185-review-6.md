# ENG-185 review 6

- Branch eng-185-standalone-pr-base-check, tip 163485c005b3b6916cfbd19e638ef4447df119ca, base origin/main (a15e37b). One commit. Full review (first review, not delta).
- Scratch: worktrees/review-eng-185-standalone-pr-base-check.

## Blocking findings

none

## Acceptance criteria

1. Regression test: pass. `test_standalone_pr_on_another_rows_branch_is_refused` (tests/acceptance/test_pr.py:94) asserts exit 2 (:98), the refused base `eng-1` in stderr (:99), and no gh call (:100). Implementer-5 records it failing at base a15e37b on :98 (`0 != 2 : created #57`), the assertion that names the bug.
2. Passing side: pass. `test_base_branch_and_milestone_ids_still_open` (:110) has two subtest rows: a standalone id on `main`, and a milestone id on another row's branch. Each asserts exit 0 and the `--base` gh received (:117, :118), and :119 asserts exactly two gh calls. The implementer's breaks "refuse every base" and "every row treated as standalone" each fail :117 in the matching row.
3. Mixed batch: pass. `test_batch_with_one_standalone_id_refuses_the_stacked_base` (:102) uses ids ENG-2 (M1) and ENG-3 (none) with base `eng-1`. The rejected alternative (check only `ids[0]`) fails :106.
4. Pre-existing tests: pass. The only edit is the import line, which gains `GRAPH_HEADER`. Existing `create` tests use base `main`, and the shared `graph` helper writes branch `b`, so none hits the refusal.
5. Prose: pass.
   - agents/tech-lead.md step 4 (lines 131-133) states that the base is `baseBranch`, the exit 2, and that it is reported as NEEDS_HUMAN_REVIEW with the script's message.
   - commands/manage.md:1438-1439 states the `baseBranch` entry and the backstop. The ticket says "Batch gate step 1", but the task-to-branch-to-base list exists only in step 4 (Tech-lead, line 1436), so that is the right site.
   - manage.md does not restate how a refusal is reported. That is fine: Scope asks manage.md only for the base entry and the backstop, and tech-lead returns the NEEDS_HUMAN_REVIEW the manager already handles.
   - The docs/guide.md `PR` row states the refusal.
   - All of these match the pr.sh header (lines 17-19, 41-42) and the code (lines 122-147).
6. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds.
  - The rule "a standalone task never stacks" still agrees across manage.md:678, manage.md:1191, pipelines/standalone.md:55, pipelines/docs.md:53, tech-lead step 4, the pr.sh header and the guide.
  - On a `create` failure, tech-lead returns NEEDS_HUMAN_REVIEW, which the manager already expects.
- Merging stays gated: holds. The check adds no gh call and runs before the only existing `gh pr create`.
- Plugin paths stay portable: holds. No absolute paths were added.
- State upgrades: not touched (no REPO.md field, state format, or layout change).

## Correctness notes (checked, no defect)

- The data path for the refusal is `stacked_standalone`.
  - The id must be in the given ids with `milestone` cell `none`.
  - `base` must be non-empty and equal to some row's `branch` cell.
  - The function prints `1`, then the code at :144 prints to stderr and exits 2 before `pr_title` and gh run.
  - The condition is not inverted: a standalone id on `main` and a milestone id on any base proceed.
- A missing graph or one that cannot be parsed fails closed. `stacked_standalone` exiting non-zero, or printing anything other than `1`, gives exit 1 with `failed: cannot read the task graph: ...`. Before the change, `pr_title` failed with exit 1 in the same case, so the exit-1 contract is unchanged.
- The header row and the separator row are excluded from `rows` (`cells[0] != "id"`, and an id made only of dashes). Rows with an empty id are excluded too.

## Mutation record check

I ran `mutation-items.sh <scratch> origin/main` and matched its 13 items against the Mutation checks table in implementer-5:

| Item | Covering row (failing line) |
|---|---|
| :94 | :98 |
| :98 | :98 |
| :99 | :99 |
| :100 | :100 |
| :102 | :106 (ids[0] alternative) |
| :106 | :106 |
| :107 | :107 |
| :108 | :108 |
| :110 | :117 |
| :115 (both subtest rows) | :117 in each row |
| :117 | :117 |
| :118 | :118 |
| :119 | :119 |

Every item has a row whose failing line is its own. No break reproduces a setup error or relies on another assertion. The Bug base-behavior break is `== 0` on :144.

## Linter

`commands.lint` run in the scratch via run.sh exited 0. shellcheck was present (no "skipped" line), so `bash -n`, `py_compile` and `shellcheck -S warning` all ran with no issues.

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## Non-blocking notes

- tests/acceptance/test_pr.py:80: `CreateTest.rows` writes graph rows a second time instead of reusing `MergeMessageCase.graph` (test_merge_message.py:69), which hard-codes branch `b`. A `branch` parameter on `graph` would keep one row writer.
  - The helpers `rows` and `create` sit between tests. Sibling `TitleTest.title` (test_pr.py:39) puts its helper first.
- commands/manage.md:1439: the edited line runs to about 125 columns. The paragraph around it wraps at about 100.
- docs/guide.md `PR` row says "stacked on another task's branch". The check also refuses a base equal to the task's own branch cell. gh would reject head == base anyway, so the row does not overclaim.

## Coverage

- Files reviewed:
  - scripts/pr.sh (whole file)
  - tests/acceptance/test_pr.py (CreateTest, PrCase)
  - test_merge_message.py helpers
  - agents/tech-lead.md step 4
  - commands/manage.md Batch gate and the Graph rules lines
  - docs/guide.md `PR` row
  - pipelines/standalone.md and pipelines/docs.md statements of the rule
- Checklist sections applied: Every diff, Engine prompts, Scripts. Scripts items:
  - Header vs exit codes: consistent.
  - git commands: the change adds none.
  - systemd and PATH: not affected.
  - Destructive steps: none.
- Not touched: Bot and Hook.
- No REVIEW.md, no design doc (Milestone none), no UI (`commands.preview` empty), so no UI inspection.
- I ran no acceptance tests (role rule). Test behavior is judged from the code and implementer-5's run and mutation record. There are no acceptance-test reports for ENG-185.

## Verdict
verdict: APPROVE
tip: 163485c005b3b6916cfbd19e638ef4447df119ca
