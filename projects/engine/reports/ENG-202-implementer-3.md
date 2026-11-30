# ENG-202 implementer report 3

- Ticket ENG-202, branch eng-202-migration-check-rejects-000, tip 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-202-migration-check-rejects-000
- Base: origin/main 587b5b3. ENG-197's check is already on main.

## Files touched
- scripts/migration-check.sh: violation for any migration numbered 000, naming the file; header says 000 is rejected.
- tests/acceptance/test_migration_check.py: `test_a_000_migration_fails_naming_it_whatever_its_extension_or_company`, rows `000-z.sh`+`001-a.sh`, `000-z.md`+`001-a.sh`, `000-z.sh` alone.
- commands/upgrade.md: Writing a migration CI sentence now says a migration numbered 000 fails and numbering starts at 001.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_migration_check.py`: 9 tests, OK. This is the single-file run of the added spec. Existing tests are unchanged.
- `python3 -m unittest discover -s bot/tests`: 147 tests, OK (56 skipped, no discord.py locally).
- The repo's own tree: `bash scripts/migration-check.sh` printed nothing and exited 0.
- Invariants encoded: the 000 rule judges the number only, so `.md` is rejected like `.sh`. A lone 000 with `stateVersion: 0` also fails. The rule gives exactly one line, and that line names the file.

## Bug regression
- Test: the new case above.
- Base SHA: 587b5b3, run in scratch `regress-eng202` with the spec copied in.
- Command: `python3 -m unittest discover -s tests/acceptance -p test_migration_check.py`.
- Result at base: all 3 rows fail at test_migration_check.py:74 (the `self.fails()` helper, assertion `0 != 1`).
- The scratch was removed.

## Doc claims
- scripts/migration-check.sh header: "numbered from 001 (000 is rejected), contiguous". Backed by the `(( n == 0 )) && violation` line.
- commands/upgrade.md: "a migration is numbered 000 (numbering starts at 001)". Backed by the same line.
- No other doc in `docs/` or README.md states the numbering rule.

## Mutation checks
Source: `mutation-items.sh` printed `at 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba 39a21a95534ef8a6`. A second run at the final tip printed the same hash.

All breaks ran in the `mutate-eng202` scratch. It needed no provisioning: no dependencies are installed, and it needed no codegen. `tree-record.sh` on the task checkout printed an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before the scratch was created. It printed the same after removal.

| Item | Break | Failing assertion |
|---|---|---|
| test:68 (all rows) | migration-check.sh:17 changed to `n == 99` (rule dropped, base behavior) | test_migration_check.py:74 via `fails()` line 38, rows 1, 2, 3 |
| row `000-z.md` (:70) | rejected alternative: rule only for `*.sh` | :74 (`fails()` line 38), `.md` row only |
| row `000-z.sh` alone (:70) | rule only when `001-a.sh` exists | :74 (`fails()` line 38), alone row only |
| assertion :75 | a second violation line printed | :75, rows 1, 2, 3 |
| assertion :76 | message does not name the file | :76, rows 1, 2, 3 |

## Build, lint
- Codegen and build: not set.
- Lint (`bash -n`, shellcheck -S warning, py_compile): clean.

## Invariant check
- State upgrades are never skipped: the check now guards 000 migrations. Upheld.
- Rules agree across agents: the upgrade.md text matches the script. Upheld.
- Merging stays gated: the script calls no `gh pr` command. Upheld.
- Plugin paths stay portable: no absolute paths added. Upheld.

## Unverified assumptions
None added.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba
