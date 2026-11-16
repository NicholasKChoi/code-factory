# ENG-051 acceptance-test 1

Verdict: PASS. Tip 7056786, no new commit (no missing spec found; no test or production file edited).

## Harness
`python3 -m unittest discover -s tests/acceptance` in the task checkout: Ran 306 tests, OK (134s). Lint pieces on the new files (`bash -n`, `py_compile`, `shellcheck -S warning` on `upgrade-plan.sh` and `allow.sh`) clean. Shellcheck was installed.

## Coverage of the ticket's test criteria (all already in test_upgrade_plan.py)
- Stop rule (no header run, `unattended: no` stops, third not listed): test_stops_at_the_first_unattended_no_and_lists_nothing_after_it
- Five-line rule: test_unattended_no_after_the_first_five_lines_is_runnable
- Output only migration lines, exit 0 while state-version exits 1: test_output_is_only_migration_lines_and_exit_0_while_state_version_exits_1
- Nothing pending prints nothing: test_nothing_pending_prints_nothing
- Guard trips (project, mode, phase printed, exit 4, nothing listed): test_same_repo_lock_of_another_project_trips_the_guard
- Guard ignores own lock, other repo, lapsed lease: test_own_lock_other_repo_lock_and_lapsed_lease_leave_the_guard_clear
- Exit 2 for wrong arg count, missing REPO.md; failing lock.sh status: test_errors_exit_2_with_a_message_and_list_no_migration, test_failed_lock_status_is_an_error_not_a_clear_guard
- allow.sh rules and header: test_plain_allow_adds_rules_for_the_auto_upgrade_scripts, test_allow_header_names_them_among_always_allowed_scripts
- Migration 007 case: tests/acceptance/test_upgrade_auto_migration.py (passes in the full run)

## Mutation checks (production file broken, targeted tests rerun, file restored with `git checkout --`; `git status` clean afterward)
All failed on the behavior assertion:
- scripts/upgrade-plan.sh `break` after stop removed: stop-rule test, list included the third migration
- `head -5` to `head -50`: five-line test, got `stop` instead of runnable
- missing header treated as unsafe: stop-rule test, first migration became `stop`
- `current` line filter removed: output test, `current 0 target 2` printed
- state-version exit 1 treated as error: output test, 2 != 0
- guard exit forced to 0: guard-trips test, 0 != 4
- guard compares no project (counts own lock): clear-guard test, 4 != 0
- guard drops repo comparison: clear-guard test, other-repo lock tripped 4
- lock.sh status failure tolerated (`|| true`): failed-status test, 0 != 2
- arg-count check removed: error test, both argument subtests fail
- exit 0 branch prints junk: nothing-pending test
- scripts/allow.sh: upgrade-plan rule dropped, state-version rule dropped, header name dropped: each fails the matching allow test
(One earlier attempt at the missing-header mutation was a shell syntax error and was discarded; the replacement mutation above is the valid one.)

## Failures
None.

## Not expressible in this harness
Manager-prompt criteria (manage.md ordering, release on blocked stop, handoff wording, no second statement of the guard/header rule, docs wording, upgrade.md text) have no harness; they are for review.

Cleanup note: scratch script /tmp/eng051-mutate.py is outside the checkout.
