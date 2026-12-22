# ENG-297 implementer report

- Ticket ENG-297, branch `eng-297-port-migration-check`, tip `5fbec3e0a19153d489fd78e5878a7bfd5e339f73`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-297-port-migration-check`. Base `origin/main` f04bd5d.

## Files touched
- `scripts/migration-check.py` (new): port with the old message text, plus the `.sh` above 019 rule (one line per file, independent of the other rules). Violation order: 000 and `.sh` lines in name order, then duplicates and gaps ascending, then the template lines (the bash associative-array order was unspecified).
- `scripts/migration-check.sh`: deleted.
- `.github/workflows/ci.yml`: "Migration numbers" step runs `python3 scripts/migration-check.py`.
- `commands/upgrade.md`: Writing a migration lists `.py` and `.md` as the new forms, says existing `.sh` migrations (up to 019) stay and a new one is never `.sh`, and the CI sentence names the `.py` with the new failure. The line on a missing `unattended:` now reads "a `.py` step (or an existing `.sh` one)".
- `tests/acceptance/models/migration-check.json`, `tests/acceptance/test_migration_check_model.py` (new): nine states, one input, exits 0 and 1. Each run uses a copy of the script beside a per-test plugin tree. No state holds a `.sh` above 019.
- `tests/acceptance/test_migration_check.py`: switched to the `.py` under `sys.executable`. Added `NewShRuleTest` and `CallerTest`.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_migration_check*.py'`: 35 tests, OK.
- The model ran first on the live `.sh` (sh impl passed all 9 rows, the py impl too). After deleting the `.sh` it ran again against the archive at origin.commit f04bd5d: OK.
- `test_load_budget.py` OK, `test_allow_coverage.py` OK, `test_modelcheck*.py` OK, `bot/tests` OK (66 skipped, no discord.py). `python3 scripts/migration-check.py` on the repo: no output, exit 0. `py_compile` OK.
- I did not run the whole acceptance suite (acceptance-test's) or shellcheck (none of the touched files is shell).

## Pre-existing tests edited
- `test_migration_check.py` `MigrationCheckCase.setUp` and `run_check`, `NumberingTest.test_the_repos_own_tree_passes`: copy and run `migration-check.py` under `sys.executable` instead of `migration-check.sh` under bash. Assertions unchanged. Allowed by ticket item 3. A search of `tests/` found no other test running it; `modelcheck.py` only lists the name in `BASE_NAMES`, unchanged.

## Doc claims
- `commands/upgrade.md`: "CI runs `scripts/migration-check.py`, which fails when two migrations share a number, a migration is numbered 000 ..., a number is missing, the highest number differs from `stateVersion`, or a `.sh` migration is numbered above 019." Backed by `migration-check.py:check`.
- "Existing `.sh` migrations (up to 019) stay as they are; a new migration is never `.sh`." Backed by the `.sh` rule in `check` (`LAST_SH = 19`).
- `migration-check.py` docstring: the old header with the new name plus "A migrations/NNN-*.sh with NNN above 019 is a violation: new migrations are .py or .md."

## Pinned outputs
None (no engine outputs pinned beyond the old message text).

## Mutation checks
`mutation-items.sh` line: `at 5fbec3e0a19153d489fd78e5878a7bfd5e339f73 78f5b3828f2b5205`. It skipped `models/migration-check.json` as an unrecognized test file kind; I broke its rows by hand through the model test (`test_py_<state>` fails for each, see the rows below the table).
Breaks ran in the `mutate-297` scratch (stdlib only, nothing to provision, no `commands.codegen`). `tree-record.py` of the task checkout before and after: clean status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. Breaks were driven by a script outside the repo that edited the scratch, ran the tests and ran `git checkout -- <file>` plus `git diff --exit-code` after each. The scratch is removed.

Rule: `n > LAST_SH` and `name.endswith(".sh")` in `migration-check.py` (the `if` before the `.sh` message). "own" line = the failing assertion in the item's test.

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_migration_check.py:111 | threshold `n > 20` (rejected alternative `>020`) | tests/acceptance/test_migration_check.py:39 (the `fails()` helper's exit-code assert, reached by line 113's call) |
| claim tests/acceptance/test_migration_check.py:111 "fails naming it" | message drops the name | tests/acceptance/test_migration_check.py:115 |
| claim tests/acceptance/test_migration_check.py:111 "020-x.py passes" | flag `.py` too | tests/acceptance/test_migration_check.py:124 |
| claim tests/acceptance/test_migration_check.py:111 "020-x.md passes" | flag `.md` too (py still passes) | tests/acceptance/test_migration_check.py:124 (ext=md) |
| tests/acceptance/test_migration_check.py:114 | emit the `.sh` line twice | tests/acceptance/test_migration_check.py:114 |
| tests/acceptance/test_migration_check.py:115 | message without the file name | tests/acceptance/test_migration_check.py:115 |
| tests/acceptance/test_migration_check.py:116 | message without ".py or .md" | tests/acceptance/test_migration_check.py:116 |
| tests/acceptance/test_migration_check.py:118 | flag any extension (`if n > LAST_SH`) | tests/acceptance/test_migration_check.py:124 |
| tests/acceptance/test_migration_check.py:124 | flag `.md` | tests/acceptance/test_migration_check.py:124 |
| tests/acceptance/test_migration_check.py:126 | `n >= LAST_SH` (rejected `>=019`) | tests/acceptance/test_migration_check.py:129 |
| tests/acceptance/test_migration_check.py:129 | `n >= LAST_SH` | tests/acceptance/test_migration_check.py:129 |
| tests/acceptance/test_migration_check.py:131 | flag `.py` too | tests/acceptance/test_migration_check.py:134 |
| tests/acceptance/test_migration_check.py:134 | flag `.py` too | tests/acceptance/test_migration_check.py:134 |
| tests/acceptance/test_migration_check.py:135 | message names `name[:3]` | tests/acceptance/test_migration_check.py:135 |
| tests/acceptance/test_migration_check.py:137 | `LAST_SH < n < 100` | tests/acceptance/test_migration_check.py:140 |
| tests/acceptance/test_migration_check.py:140 | `LAST_SH < n < 100` | tests/acceptance/test_migration_check.py:140 |
| tests/acceptance/test_migration_check.py:142 | the `.sh` rule drops its line when others exist | tests/acceptance/test_migration_check.py:145 |
| tests/acceptance/test_migration_check.py:145 | same | tests/acceptance/test_migration_check.py:145 |
| tests/acceptance/test_migration_check.py:146 | missing line reports `n + 1` | tests/acceptance/test_migration_check.py:146 |
| tests/acceptance/test_migration_check.py:147 | message without ".py or .md" | tests/acceptance/test_migration_check.py:147 |
| claim 142 "gap line reported" | gap line off by one | tests/acceptance/test_migration_check.py:146 |
| claim 142 ".sh line reported" | `.sh` rule skipped when others exist | tests/acceptance/test_migration_check.py:145 |
| tests/acceptance/test_migration_check.py:149 | the `.sh` file is left out of duplicate bookkeeping | tests/acceptance/test_migration_check.py:152 |
| tests/acceptance/test_migration_check.py:152 | same | tests/acceptance/test_migration_check.py:152 |
| tests/acceptance/test_migration_check.py:153 | duplicate line lists `files[n][1:]` | tests/acceptance/test_migration_check.py:153 |
| tests/acceptance/test_migration_check.py:154 | `.sh` line begins `{name} is a .sh` | tests/acceptance/test_migration_check.py:154 |
| claim 149 "duplicate line names it" | duplicate line lists `files[n][1:]` | tests/acceptance/test_migration_check.py:153 |
| claim 149 "own line also reported" | `.sh` line prefix changed | tests/acceptance/test_migration_check.py:154 |
| tests/acceptance/test_migration_check.py:158 | restore `migration-check.sh` | tests/acceptance/test_migration_check.py:159 |
| tests/acceptance/test_migration_check.py:159 | restore `migration-check.sh` | tests/acceptance/test_migration_check.py:159 |
| tests/acceptance/test_migration_check.py:160 | remove `migration-check.py` | tests/acceptance/test_migration_check.py:160 |
| tests/acceptance/test_migration_check.py:164 | CI step back to `bash scripts/migration-check.sh` | tests/acceptance/test_migration_check.py:164 |
| claim 158 "sh is gone" | restore the `.sh` | tests/acceptance/test_migration_check.py:159 |
| claim 158 "CI runs the py" | CI step reverted | tests/acceptance/test_migration_check.py:164 |
| tests/acceptance/test_migration_check_model.py:123 | restore `.sh` | tests/acceptance/test_migration_check_model.py:124 |
| tests/acceptance/test_migration_check_model.py:124 | restore `.sh` | tests/acceptance/test_migration_check_model.py:124 |
| tests/acceptance/test_migration_check_model.py:125 | remove the `.py` | tests/acceptance/test_migration_check_model.py:125 |
| claim 123 "sh is gone" | restore `.sh` | tests/acceptance/test_migration_check_model.py:124 |
| claim 123 "py exists" | remove the `.py` | tests/acceptance/test_migration_check_model.py:125 |

Model rows (JSON, no line numbers), each broken in the py and failed at its own transition: `version-ahead` (`!=` to `<`), `version-behind` (`!=` to `>`), `zero` (000 rule off), `duplicate` (dup rule off), `gap` and `not-from-001` (gap rule off), `no-template`, `no-version-line` (rule off). `consistent` is the all-pass baseline.

## Codegen, build, lint
No codegen or build set. Lint stages run by hand: `bash -n`, `py_compile` of `bot/*.py scripts/*.py tests/acceptance/*.py`, `test_allow_coverage.py`, `test_load_budget.py`, `python3 scripts/migration-check.py` (exit 0, no output), all OK. shellcheck not run (no shell touched). No acceptance spec in the ticket's sense; the model test and unit tests are plain acceptance-dir tests run via single-file `python3 -m unittest discover -s tests/acceptance -p <file>`.

## Invariant check
- State upgrades never skipped: upheld; the script enforces numbering and `stateVersion` as before.
- Rules agree across agents: only `upgrade.md` names the script; the no-`.sh`-for-new-migrations wording is stated there once.
- Plugin paths portable and no gh call: upheld (prose uses a relative `scripts/` name as before; the script calls nothing).

## Unverified assumptions added
None. The ticket's listed ones hold: the model builder places the script copy beside `migrations/` and `templates/`; test names differ at their first character after the number.

## Defects fixed in code this ticket adds or changes
None found.

## Out-of-scope findings
- `commands.lint` in REPO.md still runs `bash scripts/migration-check.sh`; the On merge edit covers it. Until it lands, lint fails on a missing file.
- No test pins that a dangling symlink in `migrations/` is skipped (the port keeps that behavior; the break `dangling` passed all tests).

## Verdict
verdict: needs_review
tip: 5fbec3e0a19153d489fd78e5878a7bfd5e339f73
