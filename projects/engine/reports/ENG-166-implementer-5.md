# ENG-166 implementer 5 (Rework 1)

Branch `eng-166-rebase-footer-keeps-pr-body`, tip `e266f9c398215b5d81c5cfaf7beed6a7b83d6c30`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-166-rebase-footer-keeps-pr-body`. Base main. Status: needs_review.

## Files touched (one new commit on top of f8d7923)
- `scripts/pr.sh`: header sentence replaced with the required text (wrapped over two comment lines).
- `tests/acceptance/test_pr.py`: `test_failed_read_sends_no_patch` now asserts `patches() == []` before the `(returncode, stdout)` tuple. No other change.

## Required fixes
- [x] One break per uncovered assertion (review breaks a-g), recorded below.
- [x] Header sentence: "A failed read, a failed check, or a failed PATCH prints one line `failed: <why>`, and the first two send no PATCH, so a failed read never sends the footer as the whole body."

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_pr.py`: 17 tests OK (single-file run; no whole-suite run). Lint (`commands.lint`) exit 0. No codegen or build set.

## Mutation checks
Ran in scratch `mutate-eng-166` (branch tip e266f9c; pure stdlib, no provisioning). `tree-record.sh` on the task checkout taken before the scratch and after its removal: empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times, identical. Each break was made in `scripts/pr.sh` of the scratch, the file test_pr.py run, then reset (`git diff --exit-code` rc 0 after each).

| Break | Assertion covered | Before -> after, failing assertion |
|---|---|---|
| a: path `repos/$slug/pulls/$pr` -> `repos/$repo/pulls/$pr` | `call[:6]` in keeps_the_text_above... | `.../repos/owner/repo/pulls/57` -> `repos/github.com/owner/repo/pulls/57`; `call[:6]` fails |
| b: dropped `--repo "$repo"` on `gh pr view` | `args()[0][:5]` | `[pr, view, 57, --repo, github.com/owner/repo]` -> `[pr, view, 57, --json, body]`; fails |
| c1: failed read ignored (falls through to splice and PATCH) | `patches() == []` (now first) in test_failed_read_sends_no_patch | `[]` -> one PATCH; fails on the patches assertion, not the tuple |
| c2: `failed: gh pr view` printed without the stderr line | the stdout part of the tuple | `failed: gh pr view: view boom` -> `failed: gh pr view`; tuple fails |
| d: empty read treated as failed (rejected alternative) | `returncode == 0` in test_empty_body_read_sends_the_footer_alone | exit 0 -> 1 (`failed: empty body`) |
| e: empty read exits 0 without PATCH | `len(patches()) == 1` in the same test | rc stays 0, PATCH count 1 -> 0; `0 != 1` fails |
| f: prefix check inverted (`&& head -c` without `!`) | `returncode == 0` in test_no_marker_appends_the_footer, test_marker_twice_replaces_from_the_first, test_marker_is_plain_text_not_a_pattern | exit 0 -> 1 in each (`1 != 0`); also fails the keeps_the_text and failed_patch tests |
| g: footer-file grep moved from the arg parse to just after the read | final `gh_calls() == []` in test_bad_footer_file_is_a_usage_error_without_gh | `[]` -> `pr view` call recorded; fails (all rows still exit 2) |

No item left unmatched.

## Doc claims
- `scripts/pr.sh` header: the required sentence above. True: the read failure path (`exit 1` before any PATCH), the check failure path (`exit 1` before PATCH), and the PATCH failure each print one `failed: ...` line; the c1 break shows `test_failed_read_sends_no_patch` guards the no-PATCH claim.

## Pre-existing tests edited
`test_pr.py:test_failed_read_sends_no_patch`: assertion order swapped (it was added in this branch, not at base); no assertion text changed. Allowed by the Rework 1 required fix.

## Invariant check
Unchanged from review 4: no new gh create/ready/merge call, rebase.md unchanged, plugin paths unchanged.

## Unverified assumptions / out-of-scope
No new ones. Review 4's non-blocking notes (prefix check computed by the same Python as the splice; unquoted `<stackMarker>` in rebase.md) were not in the required fixes and are left as is.

Own-commit check: checkout had no `origin/<branch>` ref before the call, so skipped; tip unchanged by `checkout.sh task`.
