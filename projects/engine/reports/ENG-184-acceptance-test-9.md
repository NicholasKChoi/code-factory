# ENG-184 acceptance-test report 9

Branch eng-184-rebase-above-hand-merged-pr, tip 7d5c8ed72377e882510f305a288e2695293957a1. No tests added and no commit made: the implementer's `BaseTest` in `tests/acceptance/test_pr.py` already covers every criterion that the harness can express, so nothing was left uncovered.

## Tests written

None (tip unchanged).

## Existing tests run (harness ran)

- `python3 -m unittest discover -s tests/acceptance -p test_pr.py`: 23 tests, OK.
- `python3 -m unittest discover -s tests/acceptance -p test_rebase.py`: 24 tests, OK.
- `test_rebase.py` is unchanged by the diff.

## Mutation checks

Run in scratch `mutate-eng-184` (a checkout of the branch). The harness needs no provisioning, so no commands were run in the scratch. `tree-record.sh` of the task checkout before and after: status listing empty, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, so they match. Every break was reset with the file rewritten from the original text, and `git diff --exit-code` was clean after the run. The scratch was removed.

All breaks are in `scripts/pr.sh`:

| Break (`scripts/pr.sh`, line of the changed code) | Test, row, or assertion | Failed on |
|---|---|---|
| `-f base=` swapped to `-F base=` (:155) | `test_retargets_a_pr_whose_base_is_the_merged_branch`, PATCH args | `-F` != `-f` in patch list |
| Read field `baseRefName` swapped to `headRefName` (:147) | same test, view-args assertion | `--json headRefName` != `baseRefName` |
| `unchanged` compare replaced with `false` (:150) | `test_a_pr_already_on_the_target_sends_no_patch` | `set to main` != `unchanged` |
| Failed read falls through to PATCH (:147-149) | `test_failed_read_sends_no_patch` | `(0, set to main)` != `(1, failed: gh pr view: view boom)` |
| Failed PATCH swallowed (:155-158) | `test_failed_patch_is_reported` | `(0, set to main)` != `(1, failed: gh api: patch boom)` |
| Numeric pr check removed (:77) | usage rows `non-numeric pr`, `zero pr` | `0 != 2` on each |
| Numeric check loosened to `^[0-9]+$` (:77) | row `zero pr` | `0 != 2` |
| Dash check and `check-ref-format` replaced with `-n $base` (:78) | rows `branch starting with a dash`, `branch git rejects`, `empty branch` | `0 != 2` on each |
| `check-ref-format` removed alone (:78) | rows `branch git rejects`, `empty branch` | `0 != 2` |
| Empty branch allowed (:78) | row `empty branch` | `0 != 2` |
| Arg count `>= 3` with default base (:75) | rows `too few arguments`, `empty branch` | `0 != 2`, and a gh call was recorded |
| Arg count `>= 4` (:75) | row `too many arguments` | `0 != 2` |
| `-f "base=$base"` replaced with `-f "base=${base//[^a-z\/]/}"` (:155) | `test_a_branch_with_shell_characters_is_one_argument` | `base=feat/xyzq` != the full branch |
| `eval gh api ... -f "base=$base"` (:155), the shell-splitting alternative | same test | `1 != 0` (eval of the specials fails) |

Findings from the checks:

- **Dash row.** Removing only the explicit `[[ $base != -* ]]` check leaves the dash row passing, because `git check-ref-format --branch` also rejects `-main`. The explicit check is redundant, but the row does fail when both are removed. The test is kept, since the row pins the observable contract.
- **Unquoted word-splitting.** Replacing `"base=$base"` with an unquoted `base=$base` is not observable: every name `check-ref-format` accepts has no whitespace or glob characters. An `eval` break is what fails the test.

## Failures

None.

## Criteria not expressible in this harness

- The `commands/manage.md` reconcile caller prose and the `agents/rebase.md` and `docs/guide.md` edits are prompt prose. The criterion marks them review-checked, and the tests assert no wording.

## Lint

`commands.lint` was not run by me. Review-8 recorded it as exit 0 at this tip, and I changed no files.

## Verdict
verdict: PASS
tip: 7d5c8ed72377e882510f305a288e2695293957a1
