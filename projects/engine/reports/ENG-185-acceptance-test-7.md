# ENG-185 acceptance-test report

Branch eng-185-standalone-pr-base-check, tip 163485c005b3b6916cfbd19e638ef4447df119ca. Harness ran: `python3 -m unittest discover -s tests/acceptance -p test_pr.py` (20 tests, OK). `acceptanceSetup` is empty.

## Tests written

None. The implementer's spec file `tests/acceptance/test_pr.py` already covers every criterion through the `pr.sh create` boundary, so I added nothing and made no commit:
- `test_standalone_pr_on_another_rows_branch_is_refused`: exit 2, stderr names the base, no gh call.
- `test_batch_with_one_standalone_id_refuses_the_stacked_base`: a batch with one standalone id is refused.
- `test_base_branch_and_milestone_ids_still_open` (two subTests): a standalone id on `main` and a milestone id on a dependency branch each open one PR with the given base.
- The pre-existing create tests pass unchanged.

All 20 pass.

## Mutation checks

I ran each break in scratch `mutate-ENG-185` (branch checkout, nothing to provision since the harness is stdlib python). I reset after each with `git checkout -- scripts/pr.sh` and `git diff --exit-code`. Each break failed the named check on its own:

| Break | Failed check |
|-------|--------------|
| scripts/pr.sh:134 refuse every base for a standalone id (rejected alternative) | `test_base_branch_and_milestone_ids_still_open` subTest "standalone on the base branch" (2 != 0). Also fails `test_create_failure` and `test_create_passes_title_as_one_argument`. |
| scripts/pr.sh:133 `standalone = True`, so every milestone row is refused too (rejected alternative) | the same test, subTest "milestone on a dependency branch" (2 != 0) |
| scripts/pr.sh:133 check only `ids[0]`, so a batch looks only at its first id (rejected alternative) | `test_batch_with_one_standalone_id_refuses_the_stacked_base` (0 != 2) |
| scripts/pr.sh:134 check disabled, which reproduces the base's behavior | both refusal tests (0 != 2) |
| scripts/pr.sh:146 exit 3 instead of 2 | both refusal tests, returncode assertion (3 != 2) |
| scripts/pr.sh:145 message drops the base name | both refusal tests, `assertIn("eng-1", stderr)` |
| scripts/pr.sh:145 a gh call made before the exit | both refusal tests, `gh_calls() == []` |

Every assertion and subTest of the three new tests is matched. The task-checkout `tree-record.sh` hash was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before the scratch and after its removal, with an empty status listing both times. The two match.

## Failures

None.

## Criteria not expressible in this harness

The prose criterion on `agents/tech-lead.md`, `commands/manage.md`, and `docs/guide.md` is review-checked and not testable (CLAUDE.md bars wording tests).

## Verdict
verdict: PASS
tip: 163485c005b3b6916cfbd19e638ef4447df119ca
