# ENG-222 acceptance-test 11

Branch eng-222-link-py-urls. Reviewed tip 0ca8f2675ed60bdf9d864aab37ef63a5ffa8092d; tip after my work 182373ea89b26a7d645798af5f703715ba1bff08.

## Tests written

`tests/acceptance/test_link.py` already covers every criterion (implementer's spec file, judged and kept). I added only gaps, in commit 182373ea:

- `test_preview_picks_the_newest_qualifying_deployment`, row "the newest of three statuses wins wherever it sits in the list": pins newest status by `created_at`, not first or last in the list.
- Same table, row "an older success with a url does not rescue a newer failure": pins that only the newest status counts (exit 3, empty stdout).
- `test_space_and_hash_in_a_path_are_encoded_and_resolve`, assertion `n#L1b.txt#L1`: pins that the `#L` suffix is parsed at the end only, not at the first `#L`.

## Run

`python3 -m unittest discover -s tests/acceptance -p test_link.py` via run.sh: 29 tests, OK (before and after my commit). `commands.acceptanceSetup` is empty. Harness ran (ScratchCase). Lint pieces for the files (bash -n, py_compile, test_allow_coverage): OK.

Skipped tests: none.

## Mutation checks

Run in scratch `mutate-ENG-222` (checkout.sh scratch, branch tip; no dependency install needed, stdlib only; no provisioning commands). Each break was applied to `scripts/link.py`, the file run, and reset with `git checkout --`. Task checkout `tree-record.sh` before: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (clean status); after the commit and scratch removal: identical.

Each break failed the named test on its own check (full failing-test lists are in the run output; named test is the one tied to the item):

- `link.py:182` URL built from branch name instead of sha: fails url-uses-origin-tip, state tip, and failed-fetch tests.
- `:293` pr calls gh: `test_pr_prints_the_pull_url_without_calling_gh`.
- `:277` pr accepts 0: `test_pr_number_must_be_a_positive_integer` (n='0'). `:289` preview skips `positive_int`: same test, preview leg.
- `:175` final `\n` opens a line: line-count test rows (final-newline `#L3`, blank-line `#L2`, empty `#L1`). Only `\n` counted: no-final-newline rows. Empty file allows L1: empty row.
- `:177` b<a allowed: `#L3-L2`. Line 0 allowed: `#L0`, `#L0-L2`. Past end: `#L4` and the rows above.
- `:182` no URL encoding: space and hash test.
- Rejected alternative, split at the first `#L` (regex `.*?` with trailing `.*`): fails the new `n#L1b.txt#L1` assertion. (An equivalent non-greedy regex alone survives, so it was replaced by a working first-split implementation.)
- `:149` fetch failure fatal: both failed-fetch tests. No fetch: `test_fetch_brings_in_a_newer_origin_tip`.
- Working-copy lines instead of the blob: `test_lines_come_from_the_blob_not_the_working_copy`.
- `:209` state with branch name: `test_relative_and_absolute_paths_link_the_pushed_tip`. `:218` relative resolved against cwd: same test. State rejects absolute paths: same test and symlink test. No realpath: symlink test.
- `:206` unpushed-edit check dropped: `test_state_exits_3_for_an_unpushed_edit`, `..._for_a_deleted_working_copy`.
- `:198` pushState ignored: `test_state_exits_3_unless_push_state_is_true`. State without line check: `test_state_applies_the_line_check`. State skips repo identity: `test_missing_or_unknown_repo_md_values_exit_3`.
- Missing REPO.md tolerated: `test_missing_repo_md_and_missing_key_exit_3`.
- `:260` preview list order instead of `created_at`: newest-wins test and table. `:267` status list order, last-in-list, first-in-list, any-success-url (working alternatives): the status rows, including the two new ones (last-in-list and any-success fail the new rows; before them last-in-list survived).
- `:271` empty url accepted: empty-url row and no-qualifying test. Environment filter: environment row and newest-wins test.
- `:233` status gh call failure treated as no statuses: `test_a_failed_gh_call_exits_3_even_when_an_older_deployment_qualifies`.
- stderr line on success: `ok()` stderr assertion (many tests). Unknown subcommand accepted, FACTORY_DIR unchecked: `test_usage_errors_exit_2`. Directory path accepted (`cat-file -p`): `src` and `notes` rows.

Survivors (no break fails them), judged equivalent, so no row or test is added or deleted for them:
- `..` guards (`link.py:161`, `:220`): redundant, since `git cat-file` of `<sha>:../x` fails anyway; the rows stay as behavior pins of exit 3.
- Unknown REPO.md form treated as missing (`:102`), and a failed deployments call treated as an empty list (`:259`): both still end in exit 3.

## Criteria not expressible

None.

## Required fixes / Spec gaps

None.

## Verdict

verdict: PASS
tip: 182373ea89b26a7d645798af5f703715ba1bff08
