# ENG-203 acceptance-test report

## Tests written

None added. The implementer's six new cases in `tests/acceptance/test_ticket_lint_siblings.py` already cover every criterion observable through the CLI (code names, bare/dir both directions, `./`, different dirs, README.md and deploy/Dockerfile, placeholder/glob/dot-only, one warning per file). Criterion 7 (other checks unchanged) is covered by the unchanged pre-existing specs. Nothing was left uncovered, so there is no commit.

## Run

- Harness ran: `python3 -m unittest test_ticket_lint_siblings test_ticket_lint_args test_ticket_lint_invariants test_ticket_lint_spec` in `tests/acceptance`: 47 tests, all OK.
- `commands.lint` (`py_compile` part, no shellcheck needed for these files): OK. `commands.acceptanceSetup` is empty.
- Tip unchanged: e5136e57be4a99b4e15a3a06d1ba5009856feacb. No commit.

## Mutation checks

Run in scratch `mutate-ENG-203` (branch checked out via `checkout.sh scratch`, nothing to provision: stdlib Python only). `tree-record.sh` on the task checkout before and after: hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, clean status listing, matching. After each break the file was reset and `git diff --exit-code` was clean. Scratch removed.

All breaks are in `scripts/ticket-lint.py` (`scope_files`, `shared_files`, `sibling_overlap`), run against `test_ticket_lint_siblings`:

- Remove `<` and `>` from the placeholder regex: `test_placeholder_glob_and_dot_only_tokens_do_not_count [docs/<id>.md]` failed. Removing `<` alone passes, since `>` still drops that token; the two characters are redundant for the row.
- Remove `*` from the regex: same test `[src/*.py]` failed.
- Any dotted name counts (rejected alternative to the extension set): `test_code_names_share_no_file [sys.path]` and `[0.3]` failed.
- Extension set plus numeric extensions: `[0.3]` alone failed.
- Any `.` in name counts: `[sys.path]` and `[0.3]` failed.
- No-stem names count (`ext in FILE_EXTENSIONS or not stem`): the `[.git]` and `[.md]` rows failed.
- Stem not required: the `[.md]` row failed.
- Bare names dropped: `test_bare_name_matches_..._in_both_directions` failed in both directions.
- Slash tokens need a known extension: `test_real_file_names_still_warn [deploy/Dockerfile]` failed (0 != 1). The `[README.md]` row is caught by "bare names dropped".
- No `./` strip: `test_leading_dot_slash_is_the_same_file_and_other_directories_are_not` failed (0 != 1) and the two-forms count test failed (3 != 2).
- `./` strip only when no further slash: the same test failed on the `./a/util.py` row, which is the row the first-row case cannot catch.
- Drop the bare-a clause: the both-directions test failed when linting T-001 only.
- Drop the bare-b clause: the both-directions test failed when linting T-002 only.
- Compare by final segment alone (rejected alternative in criterion 3): the leading-dot-slash test failed on the `a/util.py` vs `b/util.py` assertion.
- Remove the final filter in `shared_files` (keep both forms): `test_one_file_in_two_forms_...` failed (3 != 2).
- Prefer the bare form: the both-directions test failed on `assertIn("`scripts/allow.sh`")`.
- Dedupe key ordered by (mine, sib) instead of the pair set: the two-forms test failed (4 != 2).

Every row and claimed case has a break that failed it on its own check. The `$` in the placeholder regex has no test row; the criterion asks for one token each of `<id>`, `*`, and dot-only, so none was added.

Criteria not expressible: none.

## Verdict
verdict: PASS
tip: e5136e57be4a99b4e15a3a06d1ba5009856feacb
