# ENG-317 review 3

Tip reviewed: 5afb52fa02abe345125d6f2b3d47f4c3269308a5 (full review, base origin/main, scratch review-eng-317-upgrade-plan-fail-closed).

## Blocking findings

None.

## Acceptance criteria

1. Non-object status line exits 2 with `unreadable lock.py status line: <line>`, no traceback, nothing on stdout: pass. `guard` (scripts/upgrade-plan.py:52-57) maps a parse failure and any non-dict to `fail`. The four rows `[1]`, `1`, `null`, `"text"` are in the message table (test_upgrade_plan.py:276). Mutations A and B fail them, and A restores the base behavior.
2. A non-object line after a holder line still exits 2: pass. `test_a_status_line_that_is_not_an_object_after_a_holder_exits_2_not_4` (test_upgrade_plan.py:300). Break B (skip the line) and break G (hold and continue, giving exit 4) both fail it at :305.
3. An unreadable listed migration exits 2, names the file, and prints nothing, including earlier migrations: pass. `unattended_no` fails closed and `main` buffers the plan until every migration is checked. The test at :308 lists a readable 001 before the directory 002. Break C (the base behavior) and break E (eager print) fail it at :314, and break D (message without the path) fails :315.
4. Readable migrations are unchanged: pass. The existing stop, marker, and guard tests are untouched and pass (56 tests in `test_upgrade_plan*.py`, run here). Break F is recorded as failing :92 and :118.
5. Model check and existing tests pass with the model updated: pass. The states `migration-unreadable` and `status-line-not-object` and four transitions are added, limited to `impls: ["py"]` because the archived `sh` impl lists the unreadable file. Ran here and OK.
6. No INVARIANTS.md regressions: pass (see Invariants).

## Invariants

- Merging stays gated: holds. The destructive-step guard now fails closed on both inputs.

## Mutation record

`mutation-items.py check` over origin/main with the implementer-2 report printed no findings (it skipped upgrade-plan.json as an unrecognized kind). Item rows exist for :300, :305, :306, :308, :314, :315. The claim rows are by reading: the two claims of :300 map to breaks B and G, both failing at :305. The three claims of :308 map to breaks C, D, and E, failing at :314 and :315, and each of those assertions does check its claim. Breaks were run against the tip (the hash is current).

The ticket is a Bug and the implementer did not run the tests at the base. Break A and break C restore the base code paths, so the base failure is reproduced by mutation. I accept that.

## Pre-existing tests edited

Both `UpgradePlanQuirkTest` tests are removed and replaced by the new tests. Both are named by the ticket Scope. The model tests keep their assertions.

## Lint and checks

`py_compile` of scripts and tests, `test_allow_coverage.py`, `test_load_budget.py`, and `migration-check.py` all pass here. `bash -n` and shellcheck were not needed because no `.sh` changed. No review bot is configured (no `reviewBot` block was checked beyond the lint command).

## Docs

The header Exit 2 paragraph matches the code. The `commands/upgrade.md` and `commands/manage.md` auto-upgrade prose says nothing that is now untrue: every nonzero exit already falls back.

## Non-blocking notes

- The `Traceback` assertions were dropped because the exit-code assertion subsumes them. This is fine.
- `main` fails on the first unreadable migration and does not collect them all. This matches the ticket.

## Coverage

Reviewed scripts/upgrade-plan.py, tests/acceptance/test_upgrade_plan.py, tests/acceptance/test_upgrade_plan_model.py, and tests/acceptance/models/upgrade-plan.json. No UI. I ran no acceptance test beyond the upgrade-plan modules and the lint commands.

## Verdict
verdict: APPROVE
tip: 5afb52fa02abe345125d6f2b3d47f4c3269308a5
