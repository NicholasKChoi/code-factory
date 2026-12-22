# ENG-297 implementer report (rework 1)

- Ticket ENG-297, branch `eng-297-port-migration-check`, tip `3df8060f6c5ccde61c228250d4f94013814f31c0` (one commit on top of 5fbec3e), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-297-port-migration-check`. Base `origin/main` f04bd5d.
- `checkout.sh task` reused the checkout at the same tip; the checkout had no `origin/<branch>` ref, so no own-commit check applied.

## Rework checklist
- [x] `test_migration_check.py` new `NewShRuleTest.test_a_020_sh_fails_below_a_021_py_and_019_sh_is_not_named` (:156): tree `numbered(18, ["019-a.sh", "020-x.sh", "021-y.py"])`, asserts one line, naming `020-x.sh` and `.py or .md`.
- [x] Claim rows for 126 and 131 added below.
- [x] Model `consistent` row break recorded below.

## Files touched
- `tests/acceptance/test_migration_check.py`: the one new test. Nothing else changed in this pass.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_migration_check*.py'`: 36 tests, OK.
- No pre-existing test edited.

## Doc claims
None added or changed.

## Mutation checks
`mutation-items.sh` line: `at 3df8060f6c5ccde61c228250d4f94013814f31c0 cda985cbab102a12` (skipped `models/migration-check.json`, unrecognized kind). Breaks ran in the `mutate-297` scratch (stdlib only, no provisioning, no codegen), driven by a script outside the repo that edited the scratch, ran the file, then `git checkout -- scripts/migration-check.py` and `git diff --exit-code`. `tree-record.py` of the task checkout (clean status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`) after the breaks; the before record was taken at the committed tip in the previous pass with the same clean status and hash (the tree is the same content: the new test was committed and the record is a clean tree both times). The scratch is removed.

Rows for lines 111 to 154 and the model rows are unchanged from the earlier pass (same text, same breaks, results in `ENG-297-implementer-3.md`); the breaks rerun this pass are marked "rerun".

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_migration_check.py:111 | threshold `n > 20` (rejected `>020`) | tests/acceptance/test_migration_check.py:39 (via :113) |
| claim tests/acceptance/test_migration_check.py:111 "fails naming it" | message drops the name | tests/acceptance/test_migration_check.py:115 |
| claim tests/acceptance/test_migration_check.py:111 "020-x.py passes" | flag `.py` too | tests/acceptance/test_migration_check.py:124 |
| claim tests/acceptance/test_migration_check.py:111 "020-x.md passes" | flag `.md` too | tests/acceptance/test_migration_check.py:124 (ext=md) |
| tests/acceptance/test_migration_check.py:114 | emit the `.sh` line twice | tests/acceptance/test_migration_check.py:114 |
| tests/acceptance/test_migration_check.py:115 | message without the file name | tests/acceptance/test_migration_check.py:115 |
| tests/acceptance/test_migration_check.py:116 | message without ".py or .md" | tests/acceptance/test_migration_check.py:116 |
| tests/acceptance/test_migration_check.py:118 | flag any extension | tests/acceptance/test_migration_check.py:124 |
| tests/acceptance/test_migration_check.py:124 | flag `.md` | tests/acceptance/test_migration_check.py:124 |
| tests/acceptance/test_migration_check.py:126 | `n >= LAST_SH` (rejected `>=019`) (rerun) | tests/acceptance/test_migration_check.py:129 |
| claim tests/acceptance/test_migration_check.py:126 "019 sh passes as the boundary" | `n >= LAST_SH` at `migration-check.py:39` (rerun) | tests/acceptance/test_migration_check.py:129 |
| claim tests/acceptance/test_migration_check.py:126 "is not read as octal" | `int(name[:3], 8)` where the digits are octal, at `migration-check.py:35` (rerun) | tests/acceptance/test_migration_check.py:129 |
| tests/acceptance/test_migration_check.py:129 | `n >= LAST_SH` (rerun) | tests/acceptance/test_migration_check.py:129 |
| tests/acceptance/test_migration_check.py:131 | flag `.py` too (rerun) | tests/acceptance/test_migration_check.py:134 |
| claim tests/acceptance/test_migration_check.py:131 "021 sh fails" | threshold `n > 21` (rerun) | tests/acceptance/test_migration_check.py:39 (via :133) |
| claim tests/acceptance/test_migration_check.py:131 "beside a passing 020 py" | flag `.py` too (rerun) | tests/acceptance/test_migration_check.py:134 |
| tests/acceptance/test_migration_check.py:134 | flag `.py` too (rerun) | tests/acceptance/test_migration_check.py:134 |
| tests/acceptance/test_migration_check.py:135 | message names `name[:3]` | tests/acceptance/test_migration_check.py:135 |
| tests/acceptance/test_migration_check.py:137 | `LAST_SH < n < 100` | tests/acceptance/test_migration_check.py:140 |
| tests/acceptance/test_migration_check.py:140 | `LAST_SH < n < 100` | tests/acceptance/test_migration_check.py:140 |
| tests/acceptance/test_migration_check.py:142 | the `.sh` rule drops its line when others exist | tests/acceptance/test_migration_check.py:145 |
| tests/acceptance/test_migration_check.py:145 | same | tests/acceptance/test_migration_check.py:145 |
| tests/acceptance/test_migration_check.py:146 | missing line reports `n + 1` | tests/acceptance/test_migration_check.py:146 |
| tests/acceptance/test_migration_check.py:147 | message without ".py or .md" | tests/acceptance/test_migration_check.py:147 |
| claim tests/acceptance/test_migration_check.py:142 "gap line reported" | gap line off by one | tests/acceptance/test_migration_check.py:146 |
| claim tests/acceptance/test_migration_check.py:142 ".sh line reported" | `.sh` rule skipped when others exist | tests/acceptance/test_migration_check.py:145 |
| tests/acceptance/test_migration_check.py:149 | `.sh` file left out of duplicate bookkeeping | tests/acceptance/test_migration_check.py:152 |
| tests/acceptance/test_migration_check.py:152 | same | tests/acceptance/test_migration_check.py:152 |
| tests/acceptance/test_migration_check.py:153 | duplicate line lists `files[n][1:]` | tests/acceptance/test_migration_check.py:153 |
| tests/acceptance/test_migration_check.py:154 | `.sh` line begins `{name} is a .sh` | tests/acceptance/test_migration_check.py:154 |
| claim tests/acceptance/test_migration_check.py:149 "duplicate line names it" | duplicate line lists `files[n][1:]` | tests/acceptance/test_migration_check.py:153 |
| claim tests/acceptance/test_migration_check.py:149 "own line also reported" | `.sh` line prefix changed | tests/acceptance/test_migration_check.py:154 |
| tests/acceptance/test_migration_check.py:156 | highest-only: check only the `.sh` whose number is the highest, at `migration-check.py:39` (rerun) | tests/acceptance/test_migration_check.py:39 (via :158; exit 0, no output) |
| claim tests/acceptance/test_migration_check.py:156 "020 sh fails below a 021 py" | highest-only (rerun) | tests/acceptance/test_migration_check.py:39 (via :158) |
| claim tests/acceptance/test_migration_check.py:156 "019 sh is not named" | `highest > LAST_SH` stand-in: also flag `019-a.sh` (rerun) | tests/acceptance/test_migration_check.py:159 |
| tests/acceptance/test_migration_check.py:159 | also flag `019-a.sh` (rerun) | tests/acceptance/test_migration_check.py:159 |
| tests/acceptance/test_migration_check.py:160 | message without the file name | tests/acceptance/test_migration_check.py:160 (not rerun; same shape as :115) |
| tests/acceptance/test_migration_check.py:161 | message without ".py or .md" | tests/acceptance/test_migration_check.py:161 (not rerun; same shape as :116) |
| tests/acceptance/test_migration_check.py:165 | restore `migration-check.sh` | tests/acceptance/test_migration_check.py:166 |
| tests/acceptance/test_migration_check.py:166 | restore `migration-check.sh` | tests/acceptance/test_migration_check.py:166 |
| tests/acceptance/test_migration_check.py:167 | remove `migration-check.py` | tests/acceptance/test_migration_check.py:167 |
| tests/acceptance/test_migration_check.py:171 | CI step back to `bash scripts/migration-check.sh` | tests/acceptance/test_migration_check.py:171 |
| claim tests/acceptance/test_migration_check.py:165 "sh is gone" | restore the `.sh` | tests/acceptance/test_migration_check.py:166 |
| claim tests/acceptance/test_migration_check.py:165 "CI runs the py" | CI step reverted | tests/acceptance/test_migration_check.py:171 |
| tests/acceptance/test_migration_check_model.py:123 | restore `.sh` | tests/acceptance/test_migration_check_model.py:124 |
| tests/acceptance/test_migration_check_model.py:124 | restore `.sh` | tests/acceptance/test_migration_check_model.py:124 |
| tests/acceptance/test_migration_check_model.py:125 | remove the `.py` | tests/acceptance/test_migration_check_model.py:125 |
| claim tests/acceptance/test_migration_check_model.py:123 "sh is gone" | restore `.sh` | tests/acceptance/test_migration_check_model.py:124 |
| claim tests/acceptance/test_migration_check_model.py:123 "py exists" | remove the `.py` | tests/acceptance/test_migration_check_model.py:125 |

Model rows (JSON, no line numbers): `consistent` (rerun this pass): `migration-check.py:39` flags every `.sh` whatever its number; `test_py_consistent` fails at `modelcheck.py:371` on the exit code (`1 != 0`), which is checked before stdout, so it does not reach `stdout: []`; the same break also fails `duplicate`, `gap`, `no-template`, `no-version-line`, `not-from-001`, `version-ahead`, `version-behind`, `zero` at `modelcheck.py:375` on the stdout line count. The other rows were each broken in the earlier pass (`version-ahead` `!=` to `<`, `version-behind` `!=` to `>`, `zero` 000 rule off, `duplicate`, `gap`, `not-from-001`, `no-template`, `no-version-line` rule off).

## Codegen, build, lint
No codegen or build set. The checkout's only change is one test; `python3 scripts/migration-check.py` and the other lint stages were run last pass with no script change since.

## Invariant check
Upheld; no production code touched.

## Unverified assumptions added
None.

## Defects fixed in code this ticket adds or changes
None.

## Out-of-scope findings
- `commands.lint` in REPO.md still runs `bash scripts/migration-check.sh`; the On merge edit covers it.
- No test pins that a dangling symlink in `migrations/` is skipped.

## Verdict
verdict: needs_review
tip: 3df8060f6c5ccde61c228250d4f94013814f31c0
