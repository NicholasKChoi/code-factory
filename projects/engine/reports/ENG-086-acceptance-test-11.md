# ENG-086 acceptance-test 11

Verdict: PASS. Tip a0d25b2b5712f7ce0e46eb53d4a220bc06fc92dd. No new tests written and nothing committed: the
implementer's rows in `tests/acceptance/test_manage_next_calls.py` already cover every criterion expressible in this harness.

## Run
- `python3 -m unittest discover -s tests/acceptance` in the task checkout: 379 tests, OK (harness ran, ~139 s).
- `py_compile` of the test file OK. The full `commands.lint` was not run (no files changed).

## Tests reviewed (pass)
- REQUIRED rows in `## Batch gate`: unsaved needs-you line form, closing line form, sweep skips `unsaved`, `gh pr view <n> --json state` read.
- TECH_LEAD_REQUIRED rows: counter call, failed-call rule, "The saved file's first line is", not-saved report case.
- `test_tech_lead_takes_the_stale_body_path_from_the_counter` (also bans "next free number" and "Its first line is").
- `test_an_item_moved_to_another_section_is_missing` and `test_a_tech_lead_item_moved_to_another_section_is_missing`, row by row.

## Mutation checks (production prose broken, rerun, restored with `git checkout -- <file>`; `git diff --exit-code` clean after each)
- Deleted each of the 4 new manage.md texts from `commands/manage.md` (Batch gate): `test_manage_holds_every_required_call_and_rule_in_its_section` fails, and the moved-text test fails on that row's `assertIn`. Each text is in its own section so no row was masked.
- Moved each of the 4 manage.md texts to the end of the file (another section): the holds test fails naming that row's `why` (4 of 4).
- Deleted each of the 4 `agents/tech-lead.md` texts: the tech-lead holds test fails on `assertEqual` and the moved test fails on that row's `assertIn` (4 of 4).
- Moved each of the 4 tech-lead texts to the end of the file: the holds test fails naming that row's `why` (4 of 4).
- `assertNotIn("next free number")`: inserted that phrase after "which you remove)." in the step; the test fails on it alone (the required rows were untouched).
- `assertNotIn("Its first line is")`: inserted that phrase after "which you remove)."; the test fails and the message names it (rows untouched).
- Side note, not a defect: in the manage.md moved-text test, deleting one row's text also fails the other rows' subtests, since `missing(found)` then lists the removed row too. Each row's own failure is still seen.

## Failures
None.

## Not expressible in this harness
- The behavior scenarios (an open `unsaved` line blocks Auto-merge; the `gh pr view` read closes it merged or closed without a PATCH; the Final summary closes no `unsaved` line) are manager prompt behavior, not a script boundary. Only their required text in the prose is pinned, as the ticket specifies.
- The criterion "no doc says tech-lead picks `<k>` or that it counts per PR from 1" has no test row; the ticket assigns it to review (grep).
