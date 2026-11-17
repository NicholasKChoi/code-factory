# ENG-073 acceptance-test 1

Verdict: PASS. Tip 1655bfd7b7f6790c40b3b51f3ab4c96b9f0dcc14. No commit made: the implementer's tests in `tests/acceptance/test_allow_coverage.py` already pin every criterion, so I wrote no new tests.

## Harness run
`python3 -m unittest discover -s tests/acceptance` in the task checkout: 326 tests, OK (106 s). This includes `test_checkout.py` and `test_task_clones_migration.py` with their "added 0 rule(s)" assertions unchanged.

## Scratch-repo exercise of allow.sh (fresh git repo)
- No flags: 19 rules added. They include `next.sh *`, `fold-knowledge.sh *`, `discovery.sh *`, `question-bot.sh start *`. There is no `push.sh` rule.
- A second no-flag run: `added 0 rule(s)`.
- `--with-prs` on top: adds `gh pr create *` and `push.sh *` (2 rules). A second `--with-prs` run: `added 0 rule(s)`.

## Criteria mapping
- Base covers next, fold-knowledge, discovery due/record, question-bot start: `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs`.
- question-bot `start` only: `test_question_bot_is_allowed_for_start_only` (start allowed; stop, status, forget, install-service, uninstall-service, run unallowed).
- push.sh only under `--with-prs`: same base test (base output does not cover it; `--with-prs` output does).
- EXEMPT holds only init-state.sh and allow.sh: `test_exempt_entries_are_not_stale` and `test_every_prompt_call_is_allowed_or_exempt` pass over the real prompts.
- Idempotent re-run: checked in the scratch repo (above) and by the existing tests.
- Doc and CHANGELOG criteria: not expressible in the harness; review covers them.

## Mutation checks (all on `scripts/allow.sh`, reverted with `git checkout -- scripts/allow.sh`, `git diff --exit-code` clean)
1. Deleted the discovery.sh rule: `test_base_rules_cover...` failed (`bash discovery.sh due: no allow.sh rule matches`), and `test_every_prompt_call_is_allowed_or_exempt` failed.
2. Widened `question-bot.sh start *` to `question-bot.sh *`: `test_question_bot_is_allowed_for_start_only` failed for the stop, status and forget subtests (`0 != 1`).
3. Added a `push.sh` rule to the base list: `test_base_rules_cover...` failed (`0 != 1` on the base-must-not-cover-push assertion).
4. Removed `push.sh` from the `--with-prs` group: `test_base_rules_cover...` and `test_every_prompt_call_is_allowed_or_exempt` failed (`push.sh: no allow.sh rule matches`).
5. Deleted the question-bot start rule: `test_base_rules_cover...`, `test_every_prompt_call_is_allowed_or_exempt` and `test_question_bot_is_allowed_for_start_only` failed.

## Failures
None.

## Notes
- The `discovery.sh *` rule covers any subcommand. The ticket allows this ("one rule covering both"), so it is not a defect.
- `test_checks_evidence.py:157` emits a ResourceWarning for an unclosed file. It is pre-existing and out of scope.
