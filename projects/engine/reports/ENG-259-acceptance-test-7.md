# ENG-259 acceptance-test report

Branch eng-259-ticket-lint-skip-fenced-headings, tip e82b5c5080cefc741f463ab5d94376b25d92cbcd.

## Tests written

None. The diff's own spec cases in `tests/acceptance/test_ticket_lint_args.py` (`FencedHeadingCase`) already cover every ticket criterion through the boundary (ticket-lint.py subprocess, plus `scope_paths` and `section` loaded as a module for the respec criterion). No commit made; tip unchanged.

## Run

`commands.acceptanceSetup` is empty. Ran `python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint*.py' -v` through run.sh in the task checkout: 57 tests, all OK, 0 skipped. The 5 `FencedHeadingCase` tests (4 subtest tables) pass.

## Skipped tests

None.

## Mutation checks

Run in scratch `mutate-ENG-259` (no provisioning needed: stdlib-only scripts). `tree-record.sh` of the task checkout before and after: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match. After each break, `git checkout -- scripts/ticket-lint.py` and `git diff --exit-code` was clean. Scratch removed.

- `scripts/ticket-lint.py` `headings` (the base behavior: every `## ` line counted). Fails `test_fenced_rework_heading_is_not_a_history_section` (all 6 fence x where rows, `Tuples differ ... != (0, '')`), `test_fenced_core_headings_do_not_duplicate_sections`, and both `test_scope_paths_and_section_skip_fenced_headings` rows (`['fake/only.py'] != [a/one.py, a/two.py, a/three.py]`).
- `headings` rejected alternative, tracking backtick fences only. Fails only the 3 `~~~` rows of `test_fenced_rework_heading_is_not_a_history_section` and the `~~~` row of the scope_paths/section test. The backtick rows pass, so each fence kind is pinned on its own.
- `headings` rejected alternative, never closing a fence (skips every heading after the first fence). Fails `test_wrong_rework_numbering_after_a_closed_fence_is_reported` (expected message absent), `test_stray_heading_after_a_closed_fence_is_reported` (`'## Stray'...` not found in ''), and the scope/section test (`[] != [...]`).
- `section_body` start lookup over unfenced `## ` lines (a fenced `## Scope` taken as the start). Fails the scope/section test's two rows (`['fake/only.py'] != ...`).
- `section_body` end bound over unfenced `## ` lines (a fenced `## ` ends the body). Fails the scope/section test's two rows (`['a/one.py'] != [a/one.py, a/two.py, a/three.py]`).

Every assertion and row of the added cases is matched by a break that failed it. The two section/scope assertions (`first`, `body`) share a test with the `scope_paths` assertion; the start and end breaks fail at the `scope_paths` assertion first, so the `section` assertions are covered by the same code path (`section` calls `section_body`) but were not failed individually.

## Failures

None.

## Criteria not expressible

None. The "paths after a fenced `##` inside Scope are still checked" criterion is pinned through `scope_paths` directly, not through a `--spec` run that reports a missing path. That is the function that feeds the spec checks.

## Verdict

verdict: PASS
tip: e82b5c5080cefc741f463ab5d94376b25d92cbcd
