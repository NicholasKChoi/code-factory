# ENG-318 review 4

Branch `eng-318-refresh-milestone-prs-behind-base`, tip `c88c9c80b11e5aefac65733ab53f3a6b752384aa`, base `origin/main` (998df6f3), not stacked. Full review (first review of this ticket).

## Blocking findings

1. `tests/acceptance/test_merge.py:490` - test - the "new head recorded" assertion cannot fail on any pushing row after the first. Row "milestone in_review" writes `openPRs.12.headSha = NEW`. Nothing resets the checkpoint between subtests, so for "milestone awaiting_merge", "dependent integrated", "dependent superseded", "dependent discarded", "dependent with no pr" and "row depending on another id", `headSha` is already `NEW` before the action. Criterion 1 requires "its new head recorded" for an `awaiting_merge` row too, and nothing checks that half. The implementer's M8 fails only the first row. - direction: at the top of each subtest (before `self.rows(*graph)`), reset the checkpoint with `self.write_checkpoint({"openPRs": {"12": {"headSha": PIN}}})` and assert `self.read_checkpoint()["openPRs"]["12"]["headSha"] == PIN`. Then for each pushing row the value goes from `PIN` before to `NEW` after. The production change it must fail on: `scripts/refresh.py:177` `write_head(project, pr, new)` changed to `write_head(project, pr, head)`, which must fail line 490 on every row with `puts == 1`, not only the first. Record that break per pushing row, or once with each row named.
2. `tests/acceptance/test_merge.py:468` - test - the test name states three conditions for the skip: "live", "with a pr", "depends on it". The record has one claim row for all of them ("not when a live row with a pr depends on it", M1), and M1 (drop the dependent check) checks only "depends on it". "live" (a retired dependent does not block) has no claim row: it gets only the prose line under the table, which shows M2 failing on integrated and superseded and not on discarded. "with a pr" has no claim row either: M3 appears only in the cell of item row 487. Under the record rules, a name claim with no claim row is a blocking `test` finding. - direction: add claim rows `claim tests/acceptance/test_merge.py:468 live (integrated, superseded, discarded dependents do not block)` with a break that drops each retired status (or empties `RETIRED`), failing at `tests/acceptance/test_merge.py:487` on each of the three retired rows, and `claim tests/acceptance/test_merge.py:468 with a pr` with M3 (`other_pr and` dropped), failing at `tests/acceptance/test_merge.py:487` on row "dependent with no pr".

## Acceptance criteria

1. Milestone row (in_review or awaiting_merge), checks-failed at its head, behind, no dependent: one PUT, new head recorded. Failing test at base: **fail (partly unverified)**. The PUT count and the stdout pass (rows at :472-473, asserts at :487 and :489). The base run is recorded (implementer report, Bug regression: `0 != 1 : ... graph row milestone is 'M1', not none`). The "new head recorded" check only works for the first row, so it is not checked for awaiting_merge (finding 1). The code is correct by reading (`refresh.py:175-180`, which does not depend on status).
2. Skipped when a live row with a pr depends on it (exit 0, empty stdout, no gh call, no file written); dropping the check fails the test: **pass**. Rows :474-475 and :441. `assert_skip`, `gh_args() == []`, and the snapshot equality all hold. M1 is recorded failing at :487.
3. Integrated, superseded, discarded, or pr-less dependent does not block, with a test for each: **pass**. Rows :476-479. The code is `refresh.py:62` (`other_pr and other_status not in RETIRED`). Each row can fail: removing that status from `RETIRED`, or dropping `other_pr and`, turns it into a skip.
4. Every pre-existing skip and failure case still holds for milestone rows: **pass**. `graph_row` no longer lists or reads the milestone column (`refresh.py:48`), so every later gate is the same code as for a `none` row. The pre-existing selection, closed/other-base/not-behind, same-tip dedupe and failure tests are unedited apart from the one row the ticket names.
5. The `merge.py` header `refresh` paragraph states the new rule and no longer says standalone: **pass**. `merge.py:74-79`: "a PR", "of any milestone", and a dependent-row skip bullet placed after the graph bullet, matching the code order (count, status, dependents, then decline).
6. No INVARIANTS.md regressions: **pass**. See below.

## Invariants touched

- Merging stays gated (Paths `scripts/**`): **holds**. The diff adds no gh call. The only write-side gh call is the existing update-branch PUT. The test's `FORBIDDEN` check still runs on every `refresh()`.
- Rules agree across agents: the diff touches no `agents/`, `commands/`, `pipelines/`, or `references/` file. `commands/manage.md:661` and `references/manage/merge.md:52` defer to the `merge.py` header and state no milestone rule. `reconcile.py:482` emits `refresh #<n>` for every tracked open PR, with no milestone filter. These agree.
- Others (refunds, state upgrades, owner answers, plugin paths): their paths are not touched.

## Contract checks

- Ticket type Bug: the fix lands at the named cause (`refresh.py` `graph_row`), and the regression record is present and fails on the assertion that names the bug.
- Pre-existing test edits: only the selection test's "milestone row" row was replaced (now "row with a live dependent"), and the `rows` helper gained an optional dependsOn. The ticket's Tests scope covers both.
- Scope: no reconcile `behind` widening, no rebase change, `read_pr` base skip unchanged. No out-of-scope item was implemented, and no invented constants.
- spec-checklist: the "No new gh pr create, ready, or merge call" item holds. The other items' paths are not touched or are not applicable. The names `dependsOn` and `pr` match the graph columns.
- `mutation-items.py check` (no skips, one report): clean, exit 0. Hash `4bd0588fbe96d513` is current at the tip.

## Lint

`commands.lint` was run in the scratch checkout and passed (bash -n, py_compile, allow-coverage 20 OK, load-budget 8 OK, migration-check). Nothing to report.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scripts/merge.py:78` and the skip message at `refresh.py:63` say "an open PR above it", but the code checks that the dependent row is not retired and has a `pr`, not that the PR is open. In practice a non-retired row with a pr has an open PR, and the ticket uses the same words, so this is not filed as a contradiction.
- `tests/acceptance/test_merge.py:441` (the row added to the pre-existing selection table) has no record row. `mutation-items.py` does not list tuple rows as items. M1 would clearly fail it (a PUT happens and `assert_skip` fails at :458).
- `RETIRED` is defined again locally in `refresh.py:22`. This matches siblings (`run-pass.py:166`, `backlog.py:71`, `checkout.py:129`), so it is not a finding.
- When a `behind` rebase moves a milestone PR's head earlier in the same pass, refresh takes the "recorded" path and sends no PUT. When the rebase leaves the head unchanged (a conflict), the PUT fails and the same-tip dedupe stops retries. Standalone PRs already behave the same way, so this adds no new behavior.

## Coverage

Reviewed: `scripts/refresh.py` (whole file), the `scripts/merge.py` header diff, `tests/acceptance/test_merge.py` `MergeRefreshTest` (setUp through the failure tests), `scripts/state.py` `deps`, `scripts/graph.py` `list` output, the `scripts/reconcile.py` step 0.5 selection, `commands/manage.md:661`, and `references/manage/merge.md`. No UI was involved (`commands.preview` is empty), and the diff renders nothing. No acceptance or test files were run (review rule). REPO.md Review checklist: I applied Every diff and Scripts. No `REVIEW.md` exists at the repo root.

## Required fixes

- [ ] tests/acceptance/test_merge.py:490 - reset the checkpoint to `{"openPRs": {"12": {"headSha": PIN}}}` at the start of each subtest and assert `headSha == PIN` before the refresh, so the value goes from `PIN` to `NEW` on every pushing row. Record the break `scripts/refresh.py:177` `write_head(project, pr, new)` -> `write_head(project, pr, head)` failing at :490 on every `puts == 1` row (awaiting_merge included).
- [ ] tests/acceptance/test_merge.py:468 - add claim rows to the Mutation checks record: `claim tests/acceptance/test_merge.py:468 live (retired dependents do not block)`, with a break dropping each retired status (or emptying `RETIRED`) failing at :487 on the integrated, superseded and discarded rows; and `claim tests/acceptance/test_merge.py:468 with a pr`, with M3 (`other_pr and` dropped) failing at :487 on "dependent with no pr".

## Verdict

verdict: REQUEST_CHANGES
tip: c88c9c80b11e5aefac65733ab53f3a6b752384aa
text-only: no
