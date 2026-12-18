# ENG-240 review 8

- Ticket: ENG-240 (standalone Chore, risk standard); branch `eng-240-mutation-record-check`
- Tip reviewed: `722ab3cce0078e07302b95045cd59ec2700f5f85`; base `origin/main` (`29b5cb0`)
- Mode: first review (full diff `origin/main...HEAD`), scratch `review-eng-240-mutation-record-check`

## Blocking findings

none

## Acceptance criteria

1. Complete record exits 0 with empty output: pass. `test_complete_record_is_clean` (test_mutation_items_check.py:46-48) asserts `(0, "")`.
2. Dropping any one item's row exits 1 and names it; first-item-only fails: pass. Lines 50-55 loop over each item in subTests and assert the exact output line. Dropping `a.test.ts:12` (or `b.test.ts:1`) catches a check of only the first item (record row :52, break `wanted[:1]`).
3. A first cell naming two items covers neither: pass. Lines 57-60; code at mutation-items.sh `first()` compares the whole cell.
4. A claim-row-only item is reported missing: pass. Lines 62-65.
5. Whole-cell match, line 1 vs line 12: pass. Lines 67-72, both directions.
6. A `file:line` in a break or failing-line cell does not cover: pass. Lines 74-78.
7. empty/`none`/`gap` item row reported, real line not, claim row with such a cell not: pass. Lines 80-86 (`""`, `none`, `None.`, `GAP`, ` gap. `) and 88-91. See note 1 on how rows across reports combine.
8. Rows from every report; hash from the highest `-<n>.md`, either order, `-9`/`-10`: pass. Lines 93-97 and 99-114.
9. Stale hash exits 1 with a stale-record line; `--skip-hash` exits 0; a newest report with no section or no `at` line exits 1: pass. Lines 116-123 and 125-131.
10. `--skip-item` exact skip; an unnamed item still reported; line 1 does not skip line 12: pass. Lines 139-146.
11. Two-argument listing mode and usage exit 2 unchanged; no pre-existing assertion changed: pass. `tests/acceptance/test_mutation_items.py` is not in the diff. Dispatch (`${1-} == check && $# -ge 3`) leaves every two-argument call, and every three-argument call whose first argument is not `check`, on the old path. Lines 162-164 pin `check HEAD` as listing mode.
12. Prose in implementer.md, manage.md, review.md, guide.md: pass. implementer.md:162-167 names both first-cell rules and the pre-handoff `check` over every implementer report. manage.md:832-836 adds the pre-review check and the one continue. review.md:98 names the `claim <file:line>` marker. review.md:105-115 runs `check` on the full range in delta mode too, passes `--skip-hash` when an acceptance-test report exists and `--skip-item` for that report's tests, and makes each printed line a blocking `test` finding. guide.md:149 mentions the mode.
13. manage.md within `MANAGE_LIMIT`: pass. `test_load_budget.py` passed inside `commands.lint`.
14. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. implementer.md, manage.md and review.md all call `check` against every implementer report and give the same row rules. The only other statements of this rule are `scripts/verdict.py:44,371` (the implementer self-check rejects an empty, `none` or `gap` last cell on every row) and acceptance-test.md:103 (its own record, out of scope). Neither contradicts the change.
- Merging stays gated: holds. No gh pr create, ready or merge call added.
- Plugin paths stay portable: holds. Every new call uses `${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.sh`.

## Spec checklist

Contracts and Key surfaces: no Key surface renamed. Scope: none of the ticket's or PROJECT.md's Out of scope items are implemented (claim rows unchecked, listing and hash unchanged, verdict.py unedited, acceptance-test.md unedited). No open questions. Naming: fine. No REPO.md field, state format or template change, so no migration is needed. `migration-check.sh` passes.

## Mutation record

- I ran `mutation-items.sh` over the full range (`origin/main`): `at 722ab3c... e8a22f753e22bead`. That hash equals the one quoted in ENG-240-implementer-7.md. No acceptance-test report exists, so I compared hashes.
- I compared items and rows by hand (not only with the script under review): the 53 listed items and the 53 item-row first cells match one to one.
- Each failing `file:line` is the item's own assertion, or the asserting line of the test or subTest row.
- `check` on the branch against implementer-7 exits 0 with empty output.
- Claim rows: all 17 tests have claim rows, one per claim their names make. Each failing assertion checks its claim.
- Pre-existing tests edited: none.

## Lint

`commands.lint` is clean: bash -n, py_compile, shellcheck -S warning (installed at /usr/bin/shellcheck, exit 0), test_allow_coverage (19 OK), test_load_budget (4 OK), migration-check.sh (exit 0).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Probes run (check mode)

- Older report has a good row for an item and the newest has `gap`: exit 0 (see note 1).
- Older report has `gap` and the newest has a good row: exit 0.
- A failing cell of `` `none` `` in backticks: treated as a real line (same as verdict.py's rule).
- The same report passed twice: exit 0.

## Non-blocking notes

1. **Rows across reports.** mutation-items.sh's `good`/`bad` sets combine every report. An item with a real failing line in any report is never reported, even when another report's row for it is empty, `none` or `gap`. The ticket's Problems bullet reads per row ("an item row's last cell is empty ... is reported"). Taken literally, an old report's `gap` row would block forever, and the implementer cannot fix it because reports are never overwritten. The implemented reading matches review.md's "a failing break in any of them matches an item", and the header, review.md:111-112 and the implementer's Behavior notes all state it. The opposite case (a newest report with a `gap` row masked by an older good row) cannot reach review, because verdict.py:371 rejects such a needs_review report. A future respec could make criterion 7 say which row wins.
2. **The claim-row test can only fail under a combined wrong implementation.** `test_claim_row_with_no_failing_line_is_not_reported` (test_mutation_items_check.py:88-91) gives `a.test.ts:1` a good item row too. Under the good-wins logic, no single-line break fails it. The record's break is a two-part change: claim prefix stripped, plus bad checked before good. It does fail under a realistic per-row last-cell check, so I accept it as able to fail. Dropping the good item row for `a.test.ts:1` and skipping that item would remove the need for a combined break.
3. **manage.md:834 has no fallback when the implementer cannot be continued.** It says to continue the implementer "with SendMessage", but gives no case for a pass that did not launch that implementer (a new drive-loop pass picking up a `needs_review` row). The verdict-block rule at manage.md:2305-2309 handles that case. The impact is small: "review runs after that whatever the result" still routes the task, and review repeats the check.
4. **The listing goes to Python as one argv string.** mutation-items.sh passes `"$listing"` as one argument. Linux caps one argument at 128 KiB (MAX_ARG_STRLEN), so a listing of roughly 1,300 or more items would fail at `exec` with E2BIG. That is not realistic for one ticket today. Piping the listing on stdin or a temp file would remove the limit.
5. **The implementer's check skips nothing.** On a rework after an acceptance-test IMPL_DEFECT, the implementer's `check` and the manager's `check` pass no `--skip-item`. The listing then includes acceptance-test's committed test items, which the implementer must row. That follows the pre-existing implementer.md rule ("one row per item that run prints") and the ticket's Scope, so it is not a contradiction. It is extra work that review then skips.

## Coverage

- Reviewed in full: `scripts/mutation-items.sh` (check mode and dispatch; listing path unchanged), `tests/acceptance/test_mutation_items_check.py`, `agents/implementer.md`, `agents/review.md`, `commands/manage.md`, `docs/guide.md`.
- Compared against siblings: `tests/acceptance/test_mutation_items.py` (ScratchCase, SCRIPT constant, dict/subTest tables), `tests/acceptance/fixture.py` (`run` cwd defaults to the code repo), exemplars `scripts/discovery.sh` (bash wrapper with a python heredoc) and `tests/acceptance/test_lock.py`.
- UI inspection: not run. The diff has no browser UI and `commands.preview` is empty.
- Not run: acceptance tests (owned by acceptance-test), beyond the two inside `commands.lint`.
- REPO.md Review checklist: I applied Every diff, Engine prompts and Scripts. No REPO.md field changed. Plugin paths are portable. The rules agree (above). The headless call shapes are covered by test_allow_coverage. The script's usage header matches its parsing and exits. Its git commands run only through the existing listing path. It has no destructive steps.

## Verdict
verdict: APPROVE
tip: 722ab3cce0078e07302b95045cd59ec2700f5f85
