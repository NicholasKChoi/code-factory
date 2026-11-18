# ENG-091 acceptance-test 19

Verdict: PASS. Tip tested 60816ca; new commit 0ecd603 (test file only).

## Tests written
tests/acceptance/test_pr_title_prose.py (the implementer's test_merge_message.py covers the script, Auto-merge prose, allow rule, and single-quoting; it was not edited):
- test_tech_lead_states_each_title_rule: step 4 `--title ... --body ""`, badge per Type, feat>fix>chore>docs order, graph-order tie-break, no ids in title, update PATCH `-f title=` in same call, new-task PATCH body only, step-3-scoped stale-body sentence.
- test_stale_body_saving_is_not_applied_to_step_5: no stale-body sentence in step 5 beyond the manager-supplied one.
- test_stale_pr_body_names_step_3_not_step_4: manage.md Stale PR body.

## Run
Harness ran: `python3 -m unittest discover -s tests/acceptance` on 60816ca, 421 tests, OK (includes test_merge_message.py, test_allow_coverage, test_upgrade_plan, test_checks_evidence). New file: 3 tests pass. py_compile lint OK (shellcheck not applicable to my files).

## Mutation checks (all undone via git checkout, `git diff --exit-code` clean)
- Each of the 9 TITLE_RULES phrases removed from agents/tech-lead.md (step 4/5 and PR title paragraph): test_tech_lead_states_each_title_rule failed each time.
- Stale-body sentence inserted before step 6 in tech-lead.md: test_stale_body_saving_is_not_applied_to_step_5 failed.
- commands/manage.md Stale PR body `(step 3)` changed to `(step 4)`: assertIn failed; `(step 3) (step 4)` appended: the assertNotIn failed.

## Failures
None.

## Not expressible
Real `gh` behavior (the ticket's unverified assumptions: `--subject`/`--body-file` with squash, `-f title`, CRLF from GitHub) since gh is faked. Title badge derivation is prose; only its wording is pinned. upgrade.md and init.md entries are covered by the implementer's allow test and test_allow_coverage, not by wording checks.

## Notes
Implementer's mutation checks for test_merge_message.py were not redone (not tests I wrote). ResourceWarnings about unclosed files appear in the existing spec; harmless.
