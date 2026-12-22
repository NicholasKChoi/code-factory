# ENG-297 spec-gate report 2

Read at `origin/main`. The base `scripts/migration-check.sh`, `tests/acceptance/test_migration_check.py`, `modelcheck.py`, `commands/upgrade.md` "Writing a migration" and `ci.yml` were all read.

## Lint

- `ticket-lint.py` printed no errors.
- Its many `sibling-overlap` warnings are shared files only (`commands/upgrade.md`, `README.md`, `test_allow_coverage.py`, `ci.yml`). The ticket changes one sentence in `upgrade.md` and one `ci.yml` line, so the edits are disjoint and the tickets can run in parallel.
- The `ENG-298` overlap on `ci.yml` is a different step. ENG-298 changes `CLAUDE.md` and `ci.yml` lines for `test-parallel`, not the "Migration numbers" step.
- The `review-only` warning on criterion 56 concerns `upgrade.md` prose. That is text no test can run, so a reviewer may confirm it.

## Checks

1. **Grounded scope.** Every named file exists at the base.
   - Present: `scripts/migration-check.sh`, `test_migration_check.py`, `ci.yml` (step "Migration numbers" runs `bash scripts/migration-check.sh`), `upgrade.md`, and `modelcheck.py` (`BASE_NAMES` already lists `migration-check`).
   - New and said to be new: the `.py`, the model JSON, and the model test.
   - `test_migration_check.py` line 19 (the copy), line 33 (`run_check`) and line 100 (`test_the_repos_own_tree_passes`) match what the ticket says.
   - A grep of `tests/`, `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, `CLAUDE.md`, `templates/` and `hooks/` finds only `upgrade.md:132`, `ci.yml:28`, `test_migration_check.py` and `modelcheck.py` (the name list). That agrees with the ticket's "no other site" claim.
2. **Testable criteria.** Each criterion names a test or a runnable check.
   - Criterion 53 covers the boundary and the realistic wrong implementations: string compare, `>=019`, `>020`, highest-only, and octal.
   - Criterion 54 requires the new rule and the old ones to appear together, with membership asserted, not order.
   - No criterion pins a count, a line number or a closed list.
   - Criterion 56's search for `migration-check.sh` is over doc and comment wording only, which is allowed.
3. **Open questions.** None.
4. **Invariants.** The field lists the relevant entries, and no criterion contradicts them.
5. **Contracts.** The ticket matches `design/M7.md`: the Contracts "migration-check" bullet, M7.5, and the "Migrations" frozen-shell rule.
6. **Dependencies and size.** The LOC estimate is about 60. ENG-264, ENG-266 and ENG-268 are integrated.
   - ENG-272 is not integrated. It is listed in Depends-on and only affects the docstring wording, so the dependency is stated and consistent.
7. **Diagrams.** Not required.
8. **Decisions.** No conflict.
9. **On merge.** The `REPO.md` `commands.lint` edit is named and well-formed.
10. **Risk.** `standard` is right. `migration-check` is not in `criticalPaths` or the strong-model triggers.
11. **Docs.** The only stale statements are `upgrade.md:117` (offers `.sh` for a new migration) and `upgrade.md:132` (names the `.sh` script and its failure list). Scope fixes both. A grep for other statements offering `.sh` as a migration form found none.
12. **Input validation.** Not applicable: the script takes no input at a trust boundary beyond its own tree.
13. **Correct as written.**
    - The base behavior the ticket describes matches the `.sh`: the glob `[0-9][0-9][0-9]-*`, `[[ -e ]]` skipping dangling symlinks, base-10 numbers, the first `stateVersion:` line, and the per-rule messages.
    - It is a Feature, as it should be, since it adds a failing rule.
    - The ticket's "no `.sh` row above 019 in the model, pinned by plain tests" is consistent, because the old `.sh` cannot fail it.
14. **No throwaway work.** ENG-308 (CI lint) and ENG-310 both depend on this ticket. Nothing open removes what it writes.
15. **Unverified assumptions.** The archive-tree layout, the glob collation, and the CI interpreter are listed. The model checker's `sh`-from-archive behavior matches `modelcheck.py` (the live `.sh` while it exists, otherwise the copy at `origin.commit`).
16. **Untested hotspots.** Not applicable at `standard` risk.
17. **Rule exceptions.** The ticket adds no exception clause against an existing rule. "The `.sh` branch of step 2 stays" keeps current behavior.

## Notes (non-blocking)

- The base bash script emits duplicate-number lines in associative-array order, which is unspecified, and the 000 lines in glob order. Scope does not fix an order for multi-violation output, and the criteria assert membership only, so no test should rely on order. The implementer should pick one deterministic order, for example sorted by number.
- `origin.commit` is "the PR's base tip" and must be advanced on rebase. The ticket says review checks it, which is enough.
- `commands.lint` still runs the `.sh` until the On merge edit lands. Criterion 58 already tells the implementer to run the `.py` by hand.

## Verdict
verdict: READY
