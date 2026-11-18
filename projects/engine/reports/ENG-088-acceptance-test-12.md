# ENG-088 acceptance-test 12

Verdict: PASS. Tip tested 9fa1566; one test row rewritten, committed as f79fba55f165290b0cbf3f22c322c17dd55c9ef9.

## Run
Harness ran: `python3 -m unittest discover -s tests/acceptance` in the task checkout, 401 tests, OK (before my edit). After the edit, `test_simplify_proof` 12 tests OK.

## Tests written
None new; the diff's specs (`test_simplify_proof.py`, new rows in `test_manage_next_calls.py`) cover every ticket criterion. Reviewed them: they run the script as a subprocess on real branches and cover range, other-branch SHA, SHA kinds, once-only bound, no-trim pass, each proof kind, exit codes, allow rule and doc lists, manage.md call/exit lines, header-vs-manage exit-code match.

One rewrite: the `malformed` row of `test_sha_proof_cases` used `not-a-sha`, which git rejects anyway, so dropping the hex-format check did not fail it (dead row). It is now `main` (a ref name git accepts as an ancestor), so only the format check can reject it.

## Mutation checks (all undone; `git diff --exit-code` clean)
- simplify-proof.sh range start `missing[0]` -> 0 / min(...,1): range test fails.
- `merge-base --is-ancestor` -> `cat-file -e`: `test_sha_on_another_branch_counts_as_missing` fails.
- relaunch branch disabled: `test_missing_proof_on_relaunch_is_stop` fails.
- no-change `/simplify` check removed: `test_no_change_without_the_skill_name_is_missing` fails.
- skill kind returns False: the skill subtest, range test, and missing-line test fail.
- commit proof always true: other-branch test and the `unknown` row fail.
- hex-format check removed: originally survived (dead row, above); after the rewrite the `a ref name that is not a SHA` row fails.
- `trimmed and` removed: stop, no-trim, and range tests fail.
- rebase label -> rerun: range and missing-line tests fail.
- exit 3 -> 4: relaunch-code assertions fail, including the `malformed` and `unknown` rows.
- unreadable-report error swallowed: `test_exit_codes_differ_and_an_unreadable_report_is_error` fails.
- duplicate-branch check removed: `duplicate branch` row of `test_bad_arguments_are_error` fails.
- allow.sh rule removed: `test_plain_allow_adds_the_simplify_proof_rule` fails.
- upgrade.md cost sentence reworded: the `upgrade.md missing-rule cost` subtest fails.
- manage.md stop line drops "nothing is pushed": `test_manage_holds_every_required_call_and_rule_in_its_section` fails.
- manage.md relaunch call passes `first`: same test fails.

Not individually broken: the remaining header/doc-list rows (allow.sh header, init.md, upgrade.md lookup and no-flag lists) rely on the same `assertIn` per row; only the cost-sentence row was broken.

## Failures
None.

## Not expressible
A live `/simplify` Skill invocation by a general-purpose agent (ticket's unverified assumption); only observable in a real batch gate.
