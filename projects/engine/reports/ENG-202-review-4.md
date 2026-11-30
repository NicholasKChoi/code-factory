# ENG-202 review 4

Branch `eng-202-migration-check-rejects-000`, tip 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba, base `origin/main` (587b5b3; ENG-197 is already on main, so the task is not stacked). Full review (first review of this ticket).

## Blocking findings

None.

## Acceptance criteria

1. Regression test: pass. `test_a_000_migration_fails_naming_it_whatever_its_extension_or_company` (tests/acceptance/test_migration_check.py:68), row `["000-z.sh", "001-a.sh"]` with stateVersion 1, asserts exit 1 (`fails()`, :38), one line (:75), and that the line names `000-z.sh` (:76). The implementer's Bug regression record shows all rows failing at the base (587b5b3) on the exit-code assertion (:74 via :38, `0 != 1`). That assertion is the one that names the bug, because the bug is that the script accepts the tree and exits 0. A by-hand probe of the script at the tip printed `migration 000-z.sh is numbered 000; numbering starts at 001` and exited 1.
2. Number-only rule: pass. Rows `000-z.md`+`001-a.sh` and `000-z.sh` alone (stateVersion 0, since `tree()` sets the highest number) are in the table. The mutation record includes the rejected alternatives (a `.sh`-only rule, and a rule that needs `001` present), and each fails only its own row. The probe confirms both rows exit 1 with one line.
3. Consistent tree and the repo's own tree: pass. `test_a_consistent_tree_mixing_extensions_passes` and `test_the_repos_own_tree_passes` are unchanged. Running `bash scripts/migration-check.sh` on the branch tree exited 0 with no output. No pre-existing assertion changed in the diff.
4. `bash -n` and `shellcheck -S warning`: pass. `commands.lint` exited 0, and shellcheck was present and ran, since the "skipped" note did not print.
5. Docs: pass. commands/upgrade.md:120-122 now says the check fails when "a migration is numbered 000 (numbering starts at 001)". upgrade.md:110 says "numbered one above the last", which is still true. `docs/` and README.md contain no numbering rule (grep found only `migrations/NNN-*` and the `001-state-clone.sh` name in docs/guide.md:138).
6. No INVARIANTS.md regressions: pass (see below).

## Invariants

- State upgrades are never skipped: holds. The diff touches no path under this invariant's `Paths:`. The new rule makes the check stricter in exactly the case where `state-version.sh` would silently skip a migration (a 000 migration).
- Rules agree across agents: holds. A grep of agents/, commands/, references/, and pipelines/ turned up no other statement of the migration numbering rule. The upgrade.md sentence matches the script.
- Merging stays gated: holds. The script makes no `gh` call.
- Plugin paths stay portable: holds. No paths were added to commands or agents.

## Contract and correctness

- scripts/migration-check.sh:17 `(( n == 0 )) && violation ...`: under `set -e`, a false `(( ))` on the left of `&&` does not exit. The pattern matches lines 23 and 25. The loop body's last command is the assignment on :18, so the loop's status is unaffected. Probed trees:
  - two 000 files: one 000 line per file, plus the existing duplicate line;
  - `000`+`002`: the 000 line plus `missing migration number 001`;
  - `001`+`002` at stateVersion 2: exit 0.
  The other rules' output is unchanged, as Scope requires.
- Header (lines 2-6): "numbered from 001 (000 is rejected), contiguous" keeps the earlier "contiguous from 001" fact, and the code makes it true. "Prints one line per violation naming the files or numbers" still holds, since the new line names the file.
- Scope: state-version.sh is untouched and nothing was renumbered. No constant was invented: the only new value is 0, which the ticket names.
- Doc claims in the implementer report: both claims checked against :17 and confirmed.

## Mutation record

`mutation-items.sh <scratch> origin/main` printed `at 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba 39a21a95534ef8a6`, the same hash as implementer-3's Mutation checks. No acceptance-test report exists for this ticket. Every item has a row with a failing break at its own line:

- test :68: the dropped rule (base behavior) fails all rows at :74/:38;
- row :70: the `.md` and alone rows each have a rejected-alternative break that fails only that row, and the first row fails on the base-behavior break;
- assertion :75: a second violation line;
- assertion :76: a message that does not name the file.

## Linter

`commands.lint` exited 0 with no findings.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- The new test follows the clear-and-subTest table shape of `test_two_files_with_one_number_fail_naming_both_whatever_their_extensions` (test_migration_check.py:48-58) and uses the file's `tree`/`fails` helpers.
- The violation message follows the lowercase, no-prefix form of :25 and :28.
- The header line runs past 100 characters, but scripts/ already has 351 such lines, so this is not a departure.

## Non-blocking notes

- tests/acceptance/test_migration_check.py:1: the module docstring still lists only duplicate, missing, and stateVersion failures. The diff does not edit it, so it is not a contradicted sentence. Adding "a 000 number" would keep it complete.
- The "remove every file in migrations" loop now appears in two tests (:51-52, :71-72). A third copy should move into a helper (for example, a `clear()` on `MigrationCheckCase`).

## Coverage

- Files reviewed: scripts/migration-check.sh (full), tests/acceptance/test_migration_check.py (full), commands/upgrade.md (Writing a migration).
- Also searched: docs/ and README.md for numbering statements.
- REPO.md Review checklist: the Every diff steps and the Scripts section were applied.
  - Usage header against parsing and exit codes: consistent.
  - No git commands, no destructive steps, no systemd or bot path.
- No UI, so no inspection. No acceptance tests were run (review rule). The implementer's single-file run (9 OK) and base run are recorded in implementer-3.
- REVIEW.md does not exist.

## Verdict
verdict: APPROVE
tip: 27c7e9383fd7a10f5fada1c0aa7f5e1ebc4121ba
