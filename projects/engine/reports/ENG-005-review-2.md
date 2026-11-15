# ENG-005 review 2

- Branch: `eng-005-migration-005-task-clones`, tip `d3638a8`, base `origin/main` (`1d369b7`, which includes ENG-004)
- Mode: delta. The last approved tip was `b751917` (review 1). The only change since then is a rebase onto ENG-004 with conflicts resolved, plus one test line deleted (Rework 1).
- Method: I compared the old branch (`6420584..f121f20`) with the rebased one (`origin/main..d3638a8`) using `git range-diff`, read `git diff origin/main...d3638a8`, and ran lint and unit in a detached review worktree.
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Rework 1 required fixes

| Fix | Verdict | Evidence |
|---|---|---|
| Rebase onto `origin/main` so `task`, `fetch`, `remove`, `scratch`, `clean`, and `convert` all work; keep both CHANGELOG entries; reuse ENG-004 helpers only where behavior stays the same | pass | The range-diff shows commit 1 changed only in the conflict hunks: the header's convert block (now after the `clean` block), the Stdout paragraph, exit-code rows 0, 1, and 3, `usage_text`, and the dispatch `case`. Every ENG-004 clause is still there word for word: the `scratch`/`clean` signatures, the `kept` reason list, "a clean with nothing to do or no <root>", "clean exits 0 after a `kept <path> (remove failed)`", "clean when a graph or archive cannot be read", and "<ref>, or a fetched or listed branch". The convert clauses are appended to each row. Lines removed from `scripts/checkout.sh` against `origin/main` are only header lines that were rewritten with ENG-004's text kept, the old `usage_text`, and lines from `load_context`/`clone_into_tmp` that moved into `load_factory`/`load_origin`/`drop_origin_refs`/`set_clone_config`. `cmd_scratch` (`checkout.sh:599`) and `cmd_clean` (`:668`) still call `load_context`/`clone_into_tmp`, which do the same steps as before: slug check, REPO.md, worktreeRoot, code repo, origin URL; then clone, drop branches and origin refs, config, fetch. The dispatch keeps `scratch` and `clean` and adds `convert`. `die_legacy` (`:303`, `:421`, `:532`, `:559`, including `clear_scratch_path` for `scratch`) names both `/code-factory:upgrade` and the convert rerun. Usage smoke: `convert`, `clean`, and `scratch` with no args each exit 2 with the full usage line naming all six subcommands. Both CHANGELOG entries are present under Unreleased, with the migration 005 entry right after ENG-004's `scratch`/`clean` entry. Convert did not adopt `remove_path`, which is correct: that helper also runs `cleanup_parents`, so it would change the detached row's behavior. |
| Lint, unit, and full acceptance pass | pass (lint and unit run by me) / recorded (acceptance) | Lint OK. Unit: 71 ran, OK, 18 skipped. I did not run acceptance (common.md, Processes). `ENG-005-implementer-3.md` records "full acceptance 233 OK (1 expected failure)". The expected failure is the documented `graph.sh list` case from `origin/main`. |
| Delete only `self.assertNotIn("checkout.sh convert", header)` in `ScratchDocsTest`; change no other assertion | pass | `git diff origin/main...d3638a8 -- tests/acceptance/test_checkout.py` is exactly that one deleted line (`test_checkout.py:1519` at base). The other assertions in that test (the scratch/clean header checks and the six reasons) are unchanged and still hold against the merged header. |

## Acceptance criteria

No criterion carries a `(rework N)` tag. Rework 1 is rebase-only. The approval of every criterion in review 1 still holds, because the convert code paths (`mount_points`, `classify_legacy`, `remove_admin_dir`, `convert_worktree`, `convert_one`, `cmd_convert`), `migrations/005-task-clones.sh`, and `templates/REPO.md` came through the range-diff unchanged. The header criterion (scope item 1) still passes against the merged header, which documents convert's signature, its exit codes 0/1/2/3 with their meanings, its output lines, the four skip reasons, the `removed` data-loss note, and the `CODE_FACTORY_MOUNTINFO` test-only override.

Test-file Bar check across the branch: `tests/acceptance/test_task_clones_migration.py` is identical between `f121f20` and `052e4d4` (range-diff `=`), and acceptance-test already gated it. The only other test change is the line deletion that Rework 1 requires. No test was weakened beyond it.

## Invariants touched

- **State upgrades are never skipped**: holds. Migration 005 is still `required: yes`, and the template still has `stateVersion: 5`. The base `origin/main` added no migration, so 005 is still the highest.
- **Rules agree across agents**: holds. The header's `clean` and `convert` contracts sit side by side without contradiction. The exit 5 message is shared by all four legacy callers.
- **Merging stays gated**: holds. No `gh` call and no push.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section is skipped.

## UI inspection

Not run. The diff has no UI, and `commands.preview` is empty.

## Non-blocking notes

1. `load_context` now checks the slug before it resolves the factory dir (`checkout.sh:104-110`). Both checks exit 2 and change nothing, so the only difference is which message appears when both inputs are bad. This was already in `b751917`.
2. Review 1's notes 1, 2, 4, and 5 still apply unchanged. That includes the header sentence "FACTORY_DIR is realpath <PROJECT_DIR>/../..", which predates this branch and does not cover `convert <FACTORY_DIR>`. The signature line covers it.

## Coverage

- Reviewed: the range-diff of both original commits against their rebased versions; `git diff origin/main...d3638a8` for `scripts/checkout.sh`, `CHANGELOG.md`, and `tests/acceptance/test_checkout.py`; the callers of `load_context`, `clone_into_tmp`, `die_legacy`, `remove_path`, and `refuse_holding_checkouts` at the tip.
- Ran: lint, unit, and a usage-dispatch smoke check. I did not run acceptance, by role. The review worktree has been removed.
- Not re-reviewed: convert's logic and the migration, which are unchanged since review 1.
