# ENG-317: Make upgrade-plan.py fail closed on a non-object lock line and an unreadable migration

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 20 (scripts/upgrade-plan.py: guard and unattended_no and main's listing loop; tests excluded)
- **Depends on**: ENG-281, ENG-283, ENG-284, ENG-285, ENG-287, ENG-288, ENG-290, ENG-292, ENG-295, ENG-302, ENG-304, ENG-305, ENG-308, ENG-309, ENG-310
- **On merge**: none
- **Source**: BACKLOG.md "(standalone bug) [follow-up ENG-294] scripts/upgrade-plan.py"

## Context

`scripts/upgrade-plan.py` keeps two quirks from the `.sh` port. In `guard`, `json.loads(line)` of a lock.py status line that is valid JSON but not an object (`[1]`, `1`, `null`, `"text"`) returns a non-dict, so `lock.get` raises `AttributeError` and the script exits 1 with a traceback instead of the exit 2 its header promises for an unreadable status line. In `unattended_no`, an `OSError` while reading a listed migration returns False, so a migration that may hold `unattended: no` is listed as runnable and the auto-upgrade would run it with no owner present; the repo's own rule is that a check guarding a destructive step fails closed.

The existing tests did not catch either because `UpgradePlanQuirkTest` in `tests/acceptance/test_upgrade_plan.py` pins both behaviors as "kept from the shell script". Other places with the pattern: `main` is the only caller of `unattended_no` and `guard` is the only parser of lock.py output; no other script in `scripts/` reads lock.py status lines this way.

Docs: `commands/upgrade.md` unattended migration header paragraph, `commands/manage.md` Auto-upgrade

## Scope

- `scripts/upgrade-plan.py`, `guard`: a status line that parses as anything other than a JSON object is the same failure as an unparseable line: exit 2 through `fail`, message `unreadable lock.py status line: <line>`.
- `scripts/upgrade-plan.py`, `unattended_no` and `main`: a listed migration that cannot be read ends the run with exit 2 and a stderr message naming the migration file. Every migration is checked before any plan line is printed, so no migration line (including ones before the unreadable one) reaches stdout.
- The module header: update the Exit 2 paragraph for both cases and the sentence about a missing `unattended:` line only if it becomes untrue.
- `tests/acceptance/test_upgrade_plan.py`: `UpgradePlanQuirkTest.test_a_valid_json_status_line_that_is_not_an_object_ends_with_exit_1_after_the_holders_before_it` and `test_a_listed_migration_that_cannot_be_read_is_listed_unchanged` pin the old behavior; rewrite them to the new one (move out of the "quirk" class and fix its docstring if it no longer fits). Add the non-object lines to the message table in `test_upgrade_plan.py` (the table holding "a status line that is not JSON") where it fits.
- `tests/acceptance/models/upgrade-plan.json` (the total model the acceptance suite checks): add the state and transition(s) for an unreadable listed migration, and for a non-object status line, so the exits listed still cover every reachable exit; other tests of the model keep their assertions.
- Docs and comments naming the old behavior: the search of the plugin's command prompts, `docs/`, the README, and the script's own comments found no statement that an unreadable migration is treated as runnable (the manager prompt already sends every nonzero exit to its fallback). The implementer repeats the search and fixes any statement the change makes untrue.

**Out of scope:** the repo guard's rules for which holders block; `state-version.py`; stopping (rather than failing) at an unreadable migration.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A lock.py status line that is valid JSON but not an object (an array, a number, `null`, a string) makes the script exit 2 with `unreadable lock.py status line` and the line on stderr, no traceback, and no migration on stdout; a regression test fails at the base, where the exit is 1.
- [ ] A status line that is not an object after a valid holder line still exits 2 (the holder does not turn it into exit 4); a test fails if the non-object line is skipped.
- [ ] A listed migration that cannot be read (a directory at its path, as the existing test builds) makes the script exit 2, names that file on stderr, and prints no migration line, including none for migrations listed before it; a regression test fails at the base, where the file is listed.
- [ ] Readable migrations behave as before: an `unattended: no` within the first five lines still prints `stop <file>`, a missing line still counts as yes, and the repo guard still exits 4 with its holders.
- [ ] The model check and the existing upgrade-plan tests pass with the model updated for the new exits.
- [ ] No INVARIANTS.md regressions

## Open questions

none
