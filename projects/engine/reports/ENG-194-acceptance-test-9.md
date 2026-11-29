# ENG-194 acceptance-test 9

Checkout: eng-194-lint-sibling-overlap-warning at 3e68ca4. Base main.

## Tests written

None added. The diff already adds `tests/acceptance/test_ticket_lint_siblings.py` (6 tests on ScratchCase). It covers every criterion observable through the lint CLI (criteria 1 to 6), so I wrote nothing duplicate. Criterion 7 (prompt text) is not testable by rule (CLAUDE.md). Pre-existing lint tests were not edited.

## Run

`python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint*.py'` in the task checkout: 35 tests, OK. Harness ran. No commit made; tip unchanged at 3e68ca4. `commands.lint` ran with no issues reported (shellcheck is skipped if absent).

## Mutation checks

Run in scratch `mutate-eng-194` (branch tip), then removed. No dependencies to provision (stdlib Python), no acceptanceSetup. `tree-record.sh` on the task checkout before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, empty status listing. Each break was reset with `git checkout --` and `git diff --exit-code` before the next one.

Each break is in scripts/ticket-lint.py (`sibling_overlap`, `scope_paths`, `lint`). Every break failed the named test on its own check.

- `sibling_overlap` (line ~177), a sibling with no graph row is treated as open (`(row or {}).get("status") in DONE`): `test_done_or_missing_sibling_is_ignored_and_an_open_one_warns`, missing-row assertion, `Lists differ ... != []`.
- `sibling_overlap`, DONE narrowed to `== "integrated"`: same test, subtests `superseded` and `discarded` fail.
- `sibling_overlap`, reachability only linted-to-sibling: `test_dependency_in_either_direction_silences_the_warning`, the "sibling depends" subtests fail.
- Reachability only sibling-to-linted: the "linted depends" subtests fail. This is the rejected alternative for "either direction".
- Direct dependency check only, no walk (rejected alternative to transitive): the two "indirect" subtests fail.
- Dependency check removed: all four subtests fail.
- `scope_paths`, Out of scope split removed: `test_different_files_and_out_of_scope_paths_do_not_count` fails.
- Shared paths computed as union instead of intersection: `test_different_files...` and `test_single_ticket_path_warns_against_an_open_sibling` control assertion fail.
- Rule runs without a graph (gate dropped, `graph or {}`): `test_without_graph_the_rule_does_not_run` fails, `Lists differ ... != []`.
- Dedup guard in `sibling_overlap` removed: `test_open_siblings_sharing_a_file_warn_once...` fails with `2 != 1`.
- Message omits the file: same test, `'src/util.py' not found`. Message omits the ids: `'T-002' not found`.
- `warn=True` changed to `warn=False`: exit code assertion `1 != 0` in `test_open_siblings...` and `test_single_ticket_path...`.

An early mutant of mine was malformed (it also rewrote the function signature). I discarded it and reran correctly, shown above.

## Not expressible

Criterion 7 (ticket.md rule, manage.md lint calls pass `--graph`) is prompt wording. Review reads it, and CLAUDE.md forbids a wording test.

## Verdict
verdict: PASS
tip: 3e68ca47f7a8fb7b9a3977082bf047751efffc74
