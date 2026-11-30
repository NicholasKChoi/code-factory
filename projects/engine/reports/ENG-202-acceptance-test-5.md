# ENG-202 acceptance-test 5

## Tests written
None. The implementer's `tests/acceptance/test_migration_check.py` (in the diff) already covers every criterion observable at the CLI boundary:
- `test_a_000_migration_fails_naming_it_whatever_its_extension_or_company`: `000-z.sh`+`001-a.sh`, `000-z.md`+`001-a.sh`, and `000-z.sh` alone each exit 1 with one line naming the 000 file.
- `test_the_repos_own_tree_passes`, `test_a_consistent_tree_mixing_extensions_passes`: a consistent tree and the repo's own tree exit 0 with no output.
- Pre-existing tests (gap, start not at 001, duplicate, stateVersion, base-10) are unchanged in assertions.

No commit made; tip stays 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba. Task checkout clean.

## Run
- `python3 -m unittest discover -s tests/acceptance -p test_migration_check.py -v` (via run.sh, no acceptanceSetup configured): 9 tests, all OK, 0 skipped.
- `bash -n` and `shellcheck -S warning` on `scripts/migration-check.sh`: rc 0.
- Full acceptance discover hit my 500 s timeout (rc 124); every test that ran printed a pass dot and none failed. The full suite is out of scope; the component's file passed.

## Skipped tests
None in the migration-check file.

## Mutation checks
I added no tests, rows, or assertions, so I had no unit to mutate and created no scratch. The implementer's report (ENG-202-implementer-3) records breaks for the 000 test: the rule dropped, a `.sh`-only rule, a rule needing `001-a.sh` present, a second output line, and a message that omits the file name. Each failed on its own check. I did not rerun them.

## Criteria not expressible
Doc criterion (`commands/upgrade.md` states numbering starts at 001): a wording check, which repo rules forbid testing. The diff text shows it says so; grep of README.md and docs/ found no contradicting numbering statement.

## Verdict
verdict: PASS
tip: 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba
