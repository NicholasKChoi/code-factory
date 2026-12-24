# ENG-317 implementer report

- Ticket ENG-317, branch `eng-317-upgrade-plan-fail-closed`, tip `5afb52fa02abe345125d6f2b3d47f4c3269308a5`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-317-upgrade-plan-fail-closed`
- The checkout already existed with no `origin/<branch>` ref, so there was no pre-call record or own-commit check. `checkout.py task` reused it at the base tip.

## Files touched

- `scripts/upgrade-plan.py`: `guard` exits 2 on any status line that is not a JSON object. `unattended_no` exits 2 naming the migration on `OSError`. `main` buffers the plan and prints it only after every listed migration was checked. The header's Exit 2 paragraph is updated.
- `tests/acceptance/test_upgrade_plan.py`: the `UpgradePlanQuirkTest` class is removed. Added four non-object rows to the message table. Added two tests in `UpgradePlanErrorTest`: a non-object line after a holder line, and an unreadable listed migration.
- `tests/acceptance/models/upgrade-plan.json`: states `migration-unreadable` and `status-line-not-object`. Transitions `plan-*` and `outside-*` for each, limited to `impls: ["py"]`, because the archived `sh` impl lists the unreadable file.
- `tests/acceptance/test_upgrade_plan_model.py`: builders for the two states. A migration value of `None` builds a directory. State kind `stub` writes a `lock.py` that prints `[1]`. `world()` reads both back.

## Tests

- Ran `test_upgrade_plan*.py`: 56 tests, all pass.
- Ran the full suite with `scripts/test-parallel.py`: 158/158 modules passed.
- Ran `bot/tests`: 163 tests, OK (66 skipped, the pre-existing skips; the bot tests need `discord.py`).
- Invariants the tests encode:
  - A non-object status line exits 2, never 1 or 4. This holds after a holder line too, so a holder does not turn it into exit 4.
  - An unreadable listed migration exits 2, names the file, and prints nothing, including nothing for earlier migrations.
- Readable-migration behavior is unchanged. The existing stop/marker/guard tests still pass.

## Pre-existing tests edited

- `test_upgrade_plan.py:UpgradePlanQuirkTest.test_a_valid_json_status_line_that_is_not_an_object_ends_with_exit_1_after_the_holders_before_it`: removed. The ticket's Scope tells me to rewrite it to the new behavior.
- `test_upgrade_plan.py:UpgradePlanQuirkTest.test_a_listed_migration_that_cannot_be_read_is_listed_unchanged`: removed. The ticket's Scope tells me to rewrite it to the new behavior.
- The `a status line that is not JSON` row is unchanged.

## Doc claims

- Header Exit 2 paragraph: it says the script exits 2 on "a lock.py status line that is not a JSON object, or a listed migration that cannot be read (a check guarding a destructive step fails closed); a message on stderr and no migration listed". `guard` and `main` do this, and the new tests assert it.
- A grep of `commands/`, `docs/`, README, and the script found no statement that an unreadable migration is treated as runnable. The sentence about a missing `unattended:` line is still true.

## Bug regression at base

- The base behavior was reproduced by mutations A and C (see below), which restore the base code paths: no object check, so `AttributeError` and exit 1, and `OSError` returning False.
- I did not run the tests in a `regress-<id>` scratch checkout.
- Mutation A fails the regression tests at `test_upgrade_plan.py:305` and `:295`. Mutation C fails at `:314`.

## Mutation checks

The `mutation-items.py` run was taken at `at 5afb52fa02abe345125d6f2b3d47f4c3269308a5 ecb8fca571e19796`.

Breaks ran in the `mutate-eng-317` scratch, never in the task checkout. `tree-record.py` on the task checkout before and after: clean status, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The scratch needed no provisioning: the repo has no dependencies and the tests were run with `python3 -m unittest`.

| Item | Break | Failing line |
|---|---|---|
| tests/acceptance/test_upgrade_plan.py:300 | rejected alternative G: a non-object line sets `held = True` (exit 4); also B (skip the line) | test_upgrade_plan.py:305 |
| claim tests/acceptance/test_upgrade_plan.py:300, a non-object line after a holder exits 2 | break B: `guard` skips the non-object line | test_upgrade_plan.py:305 |
| claim tests/acceptance/test_upgrade_plan.py:300, not 4 | break G: `held = True` and continue | test_upgrade_plan.py:305 |
| tests/acceptance/test_upgrade_plan.py:305 | break A: check dropped in `guard` | test_upgrade_plan.py:305 |
| tests/acceptance/test_upgrade_plan.py:306 | break H: message reworded in `guard` | test_upgrade_plan.py:306 |
| tests/acceptance/test_upgrade_plan.py:308 | break C: `unattended_no` returns False on OSError (the base behavior) | test_upgrade_plan.py:314 |
| claim tests/acceptance/test_upgrade_plan.py:308, exits 2 | break C | test_upgrade_plan.py:314 |
| claim tests/acceptance/test_upgrade_plan.py:308, names the file | break D: message drops the path | test_upgrade_plan.py:315 |
| claim tests/acceptance/test_upgrade_plan.py:308, lists no migration | break E: the plan prints eagerly, so the earlier migration reaches stdout | test_upgrade_plan.py:314 |
| tests/acceptance/test_upgrade_plan.py:314 | breaks C and E | test_upgrade_plan.py:314 |
| tests/acceptance/test_upgrade_plan.py:315 | break D | test_upgrade_plan.py:315 |

The four table rows (`[1]`, `1`, `null`, `"text"`) and the model transitions `plan-migration-unreadable` and `plan-status-line-not-object` are not `mutation-items.py` items. Breaks A and B fail each row at test_upgrade_plan.py:295 (each row's subTest). Break C fails the unreadable-migration model transition, and break A fails the non-object one.

The mutation run also covered the `stop` output with F (it renamed `stop`). F fails `test_upgrade_plan.py:92` and `:118`, confirming that readable-migration behavior is still pinned.

Three assertions were deleted because no break could fail them on their own:

- The `Traceback` assertions in the two new tests. The exit-code check already covers them.
- The stdout migration check in the held test.
- The stdout check in the unreadable test, which `(2, "")` subsumes.

## Codegen, build, lint

- Codegen and build are unset.
- Lint: the commands run from `REPO.md` all pass. These are `py_compile`, `test_allow_coverage.py`, `test_load_budget.py`, and `migration-check.py`. The `migrations/*.sh` `bash -n` loop and shellcheck were not run separately, because no `.sh` was touched. My first attempt to run the lint line through `run-command.py` printed nothing, so I ran its parts directly.

## Invariant check

- Merging stays gated: upheld. A check that guards a destructive step now fails closed.

## Unverified assumptions added

None.

## Defects fixed in this ticket's code

The two quirks above, covered by the new tests.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 5afb52fa02abe345125d6f2b3d47f4c3269308a5
