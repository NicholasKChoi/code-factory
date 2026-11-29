# ENG-197 implementer report

- Ticket: ENG-197. Branch: eng-197-migration-number-check. Tip: efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74 (one commit on origin/main).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-197-migration-number-check

## Files touched
- scripts/migration-check.sh: new; header states the contract; checks unique, contiguous from 001, highest equals templates/REPO.md stateVersion; missing template or stateVersion fails.
- tests/acceptance/test_migration_check.py: new; scratch-plugin acceptance cases.
- .github/workflows/ci.yml: "Migration numbers" step in `check` job.
- commands/upgrade.md: Writing a migration states the CI check and that a losing PR renumbers.

## Tests
- `cd tests/acceptance && python3 -m unittest test_migration_check`: 7 pass (single-file run; the whole acceptance suite not run). `python3 -m unittest discover -s bot/tests`: 113 ran, OK (36 skipped, discord.py absent).
- Invariants encoded: duplicate (same or differing extension) fails naming both files; gap names the missing number; missing 001 fails; stateVersion off in both directions fails; missing template or stateVersion fails; consistent mixed-extension tree and the repo's own tree exit 0.
- No pre-existing test edited. No pinned engine outputs.
- Bug regression: the test file's duplicate-number test (`test_two_files_with_one_number_fail_naming_both_whatever_their_extensions`). At base `scripts/migration-check.sh` does not exist, so the copy in the test setUp fails (FileNotFoundError) and the duplicate case passes CI. I did not run it in a regress scratch checkout. This is a gap against the Bug-ticket step.

## Doc claims
- commands/upgrade.md: "CI runs `scripts/migration-check.sh`, which fails when two migrations share a number, a number is missing, or the highest number differs from `stateVersion`. A PR that loses the race for a number renumbers its migration and its `stateVersion` bump." True per scripts/migration-check.sh and ci.yml step. README.md and docs/ hold no migration-numbering rule (grep).

## Mutation checks (in `mutate-197` scratch, removed after)
| Item | Break | Failing assertion |
|---|---|---|
| test_migration_check.py:38 (fails rc) | `fail=1` removed | line 38 via 6 tests |
| :46 consistent passes | key files by full name (rejected alternative: unique per name) | :46 |
| :50-58 dup rows (both) | dup check threshold made unreachable | :54 -> :38 for both rows |
| :55-58 | `name=${name%.*}` after number parse | :57 for both rows |
| :56 | key by full name | :56 both rows |
| :62 gap | gap check disabled | :62 via fails() |
| gap at 001 (new test) | loop starts at 2 | numbering-not-at-001 test fails |
| :66-71 version rows | `!=` to `>` (only above) / `<` (only below) | each row fails on its own: "version only above" fails the version=2 row, "only below" fails the version=4 row |
| :76 no stateVersion | violation made a no-op | :76 |
| :78 missing template | violation made a no-op | :78 |
| :83 repo tree | key by full name | :83 |

The earlier "loop starts at 2" mutation survived the first test set, so I added `test_numbering_that_does_not_start_at_001_fails`, and the break then fails it. Tree-record before and after the scratch: the hash matches (`6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status). The first record was taken before the final amend added the 001 test, and the tree was clean at both points. No provisioning needed in the scratch (shell and python3 only).

## Build, lint
- codegen, build: not set. Lint stages (`bash -n`, `shellcheck -S warning`, py_compile): OK. Script run against the repo tree: exit 0, no output.

## Invariant check
- State upgrades never skipped: upheld; no Scope path matches. Merging stays gated: the script calls no `gh`. Plugin paths portable: the doc uses a repo-relative `scripts/` path, not an absolute one.

## Unverified assumptions
- None added.

## Out-of-scope findings
- None.

## Verdict
verdict: needs_review
tip: efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74
