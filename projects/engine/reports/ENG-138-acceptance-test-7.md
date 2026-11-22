# ENG-138 acceptance-test 7

Verdict: PASS. No new tests written; no commit.

Tip tested: 2c1d0677d4ccac19077085d853a58cca98eb56e3 (task checkout, clean status).

Harness: `python3 -m unittest discover -s tests/acceptance` ran in the task checkout: 663 tests, OK (309 s). It includes the implementer's `tests/acceptance/test_tree_record.py` and the allow-coverage test.

Coverage judged against the criteria (all already in the implementer's spec, so nothing duplicated):
- Untracked create then edit changes the hash: `test_editing_an_untracked_file_changes_the_hash`.
- Clean vs new untracked file, two tracked edits, ignored file appearing and changing: the same test, `test_two_edits_of_a_tracked_file_differ`, `test_ignored_file_does_not_change_the_hash`.
- Non-repo dir, missing dir, empty dir, and unborn-HEAD repo (failed `git diff`): exit 1 or 2 and no hash line.
- Identical output on repeat: `test_unchanged_tree_prints_identical_output`.
- Allow rule: `scripts/allow.sh` adds `Bash(bash $scripts/tree-record.sh *)`; allow-coverage passes.
- The doc-wording criterion is not expressible as a test (CLAUDE.md forbids wording tests on agent and command files); it is review's check.

Mutation checks: none, since I added no tests, rows, or assertions. No scratch was created and the task checkout was not touched.

Failures: none. Criteria not expressible: the doc-wording check above.
