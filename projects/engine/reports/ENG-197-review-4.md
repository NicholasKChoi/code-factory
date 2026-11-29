# ENG-197 review 4

Branch eng-197-migration-number-check, tip efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74, base origin/main (one commit). Full review, not delta mode.

## Blocking findings

- tests/acceptance/test_migration_check.py:55 - test - The mutation record has no row whose failing line is this assertion (`assertEqual(len(lines), 1, lines)` in the duplicate test). The rows that cover the duplicate test fail at :38 (rc, through `fails()`), :56, and :57, never :55. mutation-items.sh lists :55 as its own item. - The record does not show that this assertion can fail on its own. - Direction: run a break that makes :55 fail first and record it. Example: in scripts/migration-check.sh:24, report each file of a duplicate number on its own line (`for x in "${names[@]}"; do violation "duplicate migration number $(printf '%03d' "$n"): $x"; done`). rc stays 1 and lines[0] still names a file, so before the break len(lines) is 1, after it len(lines) is 2, and the test fails at :55 for both rows.
- tests/acceptance/test_migration_check.py:74 - test - No record row fails at this line (`assertEqual(len(lines), 1, lines)` in the stateVersion test). The record row ":66-71 version rows" (line numbers from before the 001 test was inserted) gives `!=` to `>`/`<` as its breaks. Each of those removes the violation for one row, so the row fails at :38 (rc), not at :74. - Same gap as above. - Direction: record a break that keeps rc 1 and adds a line. Example: at scripts/migration-check.sh:27, loop to the larger of `highest` and `version`, so a version above the highest also prints `missing migration number 004`. For the `stateVersion: 4` row, len(lines) goes from 1 to 2, and the test fails at :74.
- tests/acceptance/test_migration_check.py:75 - test - No record row fails at this line (`assertIn("stateVersion", lines[0])`). - It is the only assertion that ties the mismatch line to the version check rather than to another violation. - Direction: record the rejected alternative as a working implementation. Treat a version above the highest as missing migrations: loop `n` to `version` at :27 and drop the mismatch violation at :37-38. For the `stateVersion: 4` row the output is `["missing migration number 004"]`: len is 1, so :74 passes, and the test fails at :75.

## Acceptance criteria

1. Regression: a duplicate number with matching stateVersion exits 1 and names both files. pass: `test_two_files_with_one_number_fail_naming_both_whatever_their_extensions` checks rc 1, one line, "002", and both names. The base run was not recorded (see notes).
2. A gap exits 1 and names the missing number. pass: `test_a_gap_fails_naming_the_missing_number` checks the exact line `missing migration number 003`. The record's "gap check disabled" break fails it. A missing 001 is also covered.
3. A stateVersion mismatch in both directions exits 1. pass: subTest rows for version 4 and version 2 against highest 3. The record shows `>` failing one row and `<` failing the other.
4. A consistent mixed `.sh`/`.md` tree exits 0; a missing template or stateVersion exits 1. pass: `test_a_consistent_tree_mixing_extensions_passes` and `test_a_missing_template_or_stateversion_fails`. My probe confirmed the script output.
5. Two files sharing a number fail whatever their extensions. pass: row 2 (`002-x.sh`, `002-y.md`). Script line 17 keys on the number alone.
6. The repo's own tree exits 0. pass: `bash scripts/migration-check.sh` at the tip gave exit 0 and no output (001-012, stateVersion 12). `test_the_repos_own_tree_passes` covers it.
7. A CI step in the `check` job; bash -n and shellcheck pass. pass: ci.yml step "Migration numbers" is in `check`. `commands.lint` (shellcheck present) exited 0, and shellcheck at default severity is also clean.
8. upgrade.md states the CI check and what a losing PR does; no doc contradicts it. pass: commands/upgrade.md:117-119. A grep of docs/, README.md, agents/, commands/, pipelines/, references/, and CLAUDE.md found no other numbering statement except upgrade.md:107 ("numbered one above the last"), which agrees.
9. No INVARIANTS.md regressions. pass (below).

## Invariants touched

- State upgrades are never skipped: holds. No guarded path changed (migration-check.sh does not match `scripts/*state*.sh`). The check enforces this invariant.
- Rules agree across agents: holds. The new upgrade.md sentence agrees with CLAUDE.md ("add a migration ... bump stateVersion") and upgrade.md:107. No agent states a renumbering rule that conflicts.
- Merging stays gated: holds. The script calls no `gh`.
- Plugin paths stay portable: holds. No absolute path (see the note on the unprefixed path).

## Doc claims

- commands/upgrade.md:117-119 "CI runs `scripts/migration-check.sh`, which fails when two migrations share a number, a number is missing, or the highest number differs from `stateVersion`." True. ci.yml runs it, and script lines 24, 28, and 37-38 make each violation exit 1. The "renumbers" sentence is a rule for authors, not a code claim.
- Script header lines 2-6: true against the code. It reads the tree it lives in, takes the leading three digits base 10 the way state-version.sh:14-16 does, prints one line per violation, and exits 0 or 1.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- Bug regression at base: the implementer did not record a run at the base. The ticket defines the base failure as the script's absence, so any base run fails at setUp (FileNotFoundError on the copy). A setup failure would not satisfy the rule either, so no record could. The record's "dup check threshold made unreachable" break reproduces the base behavior (a duplicate passes) and fails both duplicate rows on rc. I accept that break in place of the base run.
- Rejected alternative for criterion 5 ("whatever their extensions"): the record has no break that groups duplicates by number plus extension. I reasoned it through: under that working alternative, row 2 has no duplicate line and rc 0 (version 2 equals highest 2), so it fails at :38. The row is live, but the record should carry this break.
- Record line numbers: the rows for the version, template, and repo-tree tests cite lines from before the 001 test was inserted, 4 lines earlier: :76 is now :80, :78 is :82, :83 is :87. Those tests did not change, so I mapped the rows and accepted them.
- scripts/migration-check.sh:13-17: a `000-*` file is accepted silently (probe: `000-z.sh 001-a.sh` with stateVersion 1 exits 0). state-version.sh would never run it, because 0 is never above the current version. The ticket does not cover it, so it could go to BACKLOG.
- scripts/migration-check.sh:21: the order of duplicate lines across several numbers follows associative-array iteration, which is unspecified. Only humans read those lines, and the order within one number is the sorted glob order.
- scripts/migration-check.sh:17,23: a file name with whitespace would be split by `read -ra` into a false duplicate. Migration names hold no whitespace.
- commands/upgrade.md:117 cites `scripts/migration-check.sh` without `${CLAUDE_PLUGIN_ROOT}/`, while the same paragraph (line 111) prefixes `upgrade-plan.sh`. This is descriptive prose about CI, and manage.md has the same precedent (`scripts/drive-loop.sh` at :1338, `scripts/next.sh` at :1345). Not a finding.
- The script is mode 100644; 31 of the 35 scripts/*.sh are 100755. CI calls it as `bash scripts/...`, so nothing breaks.

## Coverage

- Reviewed: scripts/migration-check.sh, tests/acceptance/test_migration_check.py, .github/workflows/ci.yml, and commands/upgrade.md (Writing a migration section in full). Siblings compared: scripts/state-version.sh:10-16 (same sed and number parse) and tests/acceptance/test_state_version.py:12-38 (same scratch-plugin setUp and helper shape).
- Ran: `commands.lint` (exit 0, shellcheck installed), shellcheck at default severity on the new script (clean), the script on the tip tree (exit 0), and edge probes in /tmp (an empty tree, a three-way duplicate across extensions, ten migrations, a zero-padded stateVersion, stateVersion below the highest, a `000-` file, a run from another cwd). All behaved as the header states except the `000-` note.
- mutation-items.sh on origin/main..HEAD: 23 items. Each has a record row except :55, :74, and :75, which have no row failing at their own line.
- REPO.md review checklist: applied Every diff and Scripts (no git commands, no destructive steps, no systemd or PATH reliance). Engine prompts: upgrade.md is prose only, with no new step to trace.
- UI inspection: not run. `commands.preview` is empty and the diff has no UI.
- I ran no acceptance or mutation tests (the gate's rules forbid them).

## Required fixes

- [ ] tests/acceptance/test_migration_check.py:55 - Run a break that fails this assertion first and add its row to the Mutation checks. Example: in scripts/migration-check.sh:24, print one `duplicate migration number 002: <file>` line per file; len(lines) goes from 1 to 2 for both rows.
- [ ] tests/acceptance/test_migration_check.py:74 - Run a break that keeps rc 1 but adds a line and add its row. Example: loop the contiguity check at scripts/migration-check.sh:27 up to max(highest, version); for the `stateVersion: 4` row, lines go from 1 to 2 (an added `missing migration number 004`).
- [ ] tests/acceptance/test_migration_check.py:75 - Run the rejected alternative and add its row: report a version above the highest as missing migrations (loop to version at :27, drop the mismatch violation at :37-38). For the `stateVersion: 4` row the output is `["missing migration number 004"]`, which fails at :75.

## Verdict
verdict: REQUEST_CHANGES
tip: efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74
text-only: no
