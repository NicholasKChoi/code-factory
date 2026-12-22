# ENG-308 spec-gate report 2

Read at `origin/main`. Dependencies read as their ticket end state. ticket-lint exited 0 with two warnings, judged below.

## Notes

- The sibling-overlap warning (ENG-307) is a false positive. ENG-307 only cites the CLAUDE.md teardown rule and edits no CLAUDE.md bullet. ENG-308 and ENG-307 can run in parallel.
- The review-only warning on criterion 4 is accepted. It covers CLAUDE.md prose that no test can run.
- Risk `standard` matches the definitions. No `criticalPaths` entry or `strongModelTriggers` item applies: `ci.yml` and CLAUDE.md are not critical paths, and the change is far under 250 lines.
- Base facts checked. CLAUDE.md line 8 matches the quote. The `ci.yml` lint step matches the ticket's description. `migrations/020-python-allow-rules.py` already exists at the base, so the `migrations/*.py` glob already matches a file.
- Items 12 to 17 do not apply. The change adds no validation input and no exception clause, and ENG-309 only consumes this ticket.

## Spec gaps

- Unverified assumptions / Scope 1 - the ticket pins "the 19 frozen `.sh` migrations", but `origin/main` has 12 `.sh` migrations (001, 005, 008, 010 to 018). A hand-counted number that is already wrong and goes stale. An implementer or the test could assert 19 and fail. Fix: state the rule "every `.sh` file under `migrations/`, a frozen set", and drop the count, which is only an assumption. Where Scope or a criterion needs it, state it as "at least one `.sh` migration exists" [mechanical]
- Scope 1 (migration-check "keep it there or fold it into the lint step") and Scope 5 ("no test pins the lint step's text") - ENG-297 adds a test in `test_migration_check.py` that asserts the "Migration numbers" step of `ci.yml` runs `python3 scripts/migration-check.py` (its criterion 5). Folding the command into the lint step, or renaming that step, would break that test, and a pre-existing assertion would change (criterion 5 forbids that). Fix: remove the fold option, so `migration-check.py` stays in the "Migration numbers" step and runs once. In Scope 5, name `test_migration_check.py` as a reader of `ci.yml` that the change must keep green. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
