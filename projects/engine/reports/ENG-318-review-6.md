# ENG-318 review 6

Branch `eng-318-refresh-milestone-prs-behind-base`, tip `58e578280f4f8e5669c0a11751e6a45b1b1b5e54`, base `origin/main` (998df6f3), not stacked. Full review after rework 1 (review 4 bounced `c88c9c80`). Diff: `scripts/refresh.py`, `scripts/merge.py` (header), `tests/acceptance/test_merge.py`.

## Blocking findings

None.

## Rework 1 Required fixes

1. `test_merge.py:490` (now :485/:491): **landed**. Each subtest resets the checkpoint with `self.write_checkpoint({"openPRs": {"12": {"headSha": PIN}}})` before the refresh (:485), so on every pushing row `headSha` goes from `PIN` to `NEW` (:491). M8 (`refresh.py:177` `write_head(project, pr, new)` -> `write_head(project, pr, head)`) is recorded failing at :491 on every `puts == 1` row, awaiting_merge included. The implementer dropped the requested `headSha == PIN` assertion before the refresh (implementer-5, Deviation; commit 58e57828). Accepted: the reset writes the `PIN` literal on the line just before it, so that assertion could only check the test's own write, and the before value is fixed by the reset. See the notes.
2. `test_merge.py:468` claim rows: **landed**. implementer-5 has claim rows for "live", one per retired status (each `RETIRED` without that status, failing at :488 on its own row), and for "with a pr" (M3, failing at :488 on "dependent with no pr"). Added to the existing claim rows for "a milestone row is refreshed" (M5) and "depends on it" (M1). Each failing line is the PUT-count assertion, which is the one that checks those claims.

## Acceptance criteria

1. A milestone row (in_review or awaiting_merge), checks-failed at its head, behind, no dependent: one PUT and the new head recorded, and a test that fails at the base: **pass**. Rows :472-473; the PUT count is checked at :488, stdout at :490, and the recorded head going `PIN` -> `NEW` at :491. The base run is recorded in implementer-3 (Bug regression: `0 != 1 : ... graph row milestone is 'M1', not none`), failing on the PUT-count assertion that names the bug.
2. Skipped when a live row with a pr depends on it (exit 0, empty stdout, no gh call, no file written), and dropping the check fails the test: **pass**. Rows :474-475 and selection row :441. :493-496 check `assert_skip`, the dependent's id, `gh_args() == []` and snapshot equality. M1 is recorded failing at :488.
3. An integrated, superseded, discarded, or pr-less dependent does not block, with a test for each: **pass**. Rows :476-479 against `refresh.py:62`. A recorded break fails each row.
4. Every pre-existing skip and failure case still holds for milestone rows: **pass**. `graph_row` no longer reads the milestone column, so every later gate runs the same code for any milestone. The pre-existing tests are unedited apart from the selection row the ticket names.
5. The `merge.py` header `refresh` paragraph states the new rule and no longer says "standalone": **pass**. `merge.py:74-79`; the bullet order matches the code order (row count and status, then dependents, then decline).
6. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no gh call. The only write is the existing update-branch PUT. The test's `FORBIDDEN` check runs on every `refresh()` (:405-406).
- Rules agree across agents: no `agents/`, `commands/`, `pipelines/`, or `references/` file is touched. `commands/manage.md:661` and `references/manage/merge.md:52` defer to the `merge.py` header. A grep of `docs/`, `agents/`, `pipelines/` and `references/` finds no milestone or standalone rule for refresh.
- State upgrades, owner answers, plugin paths: their paths are not touched.

## Contract checks

- Bug: the fix lands at the named cause (`refresh.py` `graph_row`), and the regression record is present.
- Pre-existing test edits: the selection row "milestone row" was replaced by "row with a live dependent", and the `rows` helper takes an optional dependsOn. The ticket's Tests scope covers both.
- Scope: no reconcile `behind` change, no rebase change, and the `read_pr` base skip is unchanged. No invented constants.
- spec-checklist: "No new gh pr create, ready, or merge call" holds. Names (`dependsOn`, `pr`, `status`) match the graph columns. `RETIRED` names intent.
- `mutation-items.py check` over origin/main with implementer-3 and implementer-5 (no skips, since no acceptance-test report exists): exit 0 and no lines, so hash `a13919e6457c6211` is current at the tip. By reading, each failing `file:line` is the item's own assertion, and the rework changed only the test (no production code), so the earlier breaks still stand.

## Lint

`commands.lint` was run in full in the scratch: bash -n, py_compile, shellcheck (present, clean), allow-coverage 20 OK, load-budget 8 OK, migration-check. It passed with exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- The precondition assertion that was dropped (Required fix 1): common.md Tests asks for "check the opposite state first" and also for deleting an assertion no break can fail. Here the opposite state is the test's own write one line earlier, so the reset alone fixes it. The verbatim fix asked for the assertion; the substance (the value moves `PIN` -> `NEW` on every pushing row) landed.
- Carried from review 4: `merge.py:78` and `refresh.py:63` say "open PR above it", while the code checks that the row is not retired and has a `pr`. These match in practice and match the ticket's wording.
- The reset checkpoint drops `lastBaseSha` and the `13` entry. refresh reads only `openPRs.12`, so this does not affect the test.

## Coverage

Reviewed: the whole `scripts/refresh.py` diff and `graph_row`, the `scripts/merge.py` header diff, `tests/acceptance/test_merge.py` `MergeRefreshTest` (helpers through the dedupe test), `scripts/state.py` `deps`, and the refresh callers and docs in `commands/manage.md` and `references/manage/merge.md`. No UI is involved (`commands.preview` is empty). I ran no acceptance tests (review rule). REPO.md Review checklist: I applied Every diff and Scripts; Engine prompts, Bot and Hook do not apply. No `REVIEW.md` exists at the repo root.

## Verdict

verdict: APPROVE
tip: 58e578280f4f8e5669c0a11751e6a45b1b1b5e54
