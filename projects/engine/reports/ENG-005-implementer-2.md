# ENG-005 implementer 2 (Rework 1: rebase onto ENG-004)

- Ticket: ENG-005-migration-005-task-clones
- Branch: eng-005-migration-005-task-clones
- Tip SHA: 052e4d47a32fccd73043a33d4056a01c6ad11fa9 (parent fc34620, on origin/main 1d369b7)
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-005-migration-005-task-clones

## Status: needs_spec

The rebase is done and committed. One pre-existing acceptance test from ENG-004 fails, and it
directly contradicts this ticket's Scope item 1:

- `tests/acceptance/test_checkout.py:ScratchDocsTest.test_header_documents_scratch_and_clean_with_the_closed_reason_list`
  ends with `self.assertNotIn("checkout.sh convert", header)`. It asserts that the checkout.sh
  usage header does not document `convert`. Scope item 1 requires that the header documents
  `checkout.sh convert <FACTORY_DIR>`.
- The ticket's rule for existing tests ("Pre-existing acceptance tests keep their assertions,
  except any that pins the template's `stateVersion` or the `worktreeRoot` comment") does not
  allow changing this assertion. Per the implementer rules I left it unchanged.
- Suggested fix for the spec: allow deleting that one `assertNotIn` line, which only recorded
  ENG-004's own scope, or change it to assertIn. That is one line in `tests/acceptance/test_checkout.py`.

## Rework 1 checklist

- [x] Rebased onto origin/main (41da798 tree / 1d369b7). There were conflicts in `CHANGELOG.md` and
  `scripts/checkout.sh`, and I resolved both:
  - Header: kept ENG-004's `scratch` and `clean` descriptions and added `convert` after them.
    The stdout paragraph lists all six subcommands. Exit codes 0, 1, and 3 merge both texts
    (`clean` clauses, then `convert` clauses). Exit code 2 keeps ENG-004's `scratch` clause.
  - `usage_text` lists `task | scratch | fetch | remove | clean | convert`.
  - Body: ENG-004's `refuse_holding_checkouts`, `remove_path`, `clear_scratch_path`,
    `resolve_ref`, `cmd_scratch`, `read_rows`, `clean_remove`, `judge_checkout`, and `cmd_clean`
    are kept unchanged. After them come convert's `mount_points`, `classify_legacy`,
    `remove_admin_dir`, `convert_worktree`, `convert_one`, and `cmd_convert`, also unchanged.
  - Dispatch has both `clean)` and `convert)`.
  - The helpers I factored out earlier (`load_factory`/`load_origin` from `load_context`, and
    `drop_origin_refs`/`set_clone_config` from `clone_into_tmp`) merged automatically, and
    ENG-004's `cmd_scratch` uses them through `load_context` and `clone_into_tmp` as before.
    `die_legacy` on main already names the `convert` rerun, so it merged with no edit.
  - Convert's detached-row removal was not switched to ENG-004's `remove_path`.
    `remove_path` also runs `cleanup_parents`, which would rmdir empty parent dirs, so
    convert's behavior would change. The rework allowed reusing a helper only when behavior
    stays the same.
  - CHANGELOG: both entries kept, ENG-004's `scratch`/`clean` entry first, then migration 005.
  - No other conflict-marker lines remain in either file, and there are no duplicate function definitions.
- [ ] Lint, unit, and the full acceptance suite all pass. They do not, because of the one test above.

## Files touched (diff vs origin/main)

- `scripts/checkout.sh`: the `convert` subcommand, header, usage, dispatch, and the helper splits.
- `migrations/005-task-clones.sh`: new migration (unchanged by the rebase).
- `templates/REPO.md`: `stateVersion: 5` and the `worktreeRoot` comment (unchanged by the rebase).
- `CHANGELOG.md`: the migration 005 entry next to ENG-004's.
- `tests/acceptance/test_task_clones_migration.py`: acceptance-test's file (unchanged by the rebase).

## Gates (run from the worktree)

- lint (`commands.lint`): pass.
- unit (`commands.unit`): 71 tests, OK, 18 skipped (discord.py is not installed).
- acceptance (`commands.acceptance`): 233 tests: 231 pass, 1 expected failure, 1 failure.
  - The expected failure is test_graph.py:115, which was already present on main.
  - The failure is the ENG-004 test named above.
  - Everything in test_task_clones_migration.py and the rest of test_checkout.py passed,
    including scratch and clean.
- codegen and build are not set in REPO.md.

## Pre-existing tests edited

None.

## Doc claims (header text reworded by the merge)

- "0 done, including no-ops (... convert with nothing to convert or only skips)". Source:
  checkout.sh `cmd_convert` returns 0 when there is no root, no checkouts, or no legacy entries,
  and `convert_one`'s skip rows print without failing.
- "1 ... convert stops at the first worktree it fails to convert or remove, and those before it
  stay done". Source: `convert_worktree`/`convert_one` call `die 1`, and earlier iterations are
  not rolled back.
- "3 ... For convert: a legacy .git file is a mount point ... prints `normal-shell:` and the
  command, before any change". Source: `cmd_convert` runs the mount loop before
  `load_origin`/`convert_one`.

The convert description text is the same as at b751917, which was review-approved.

## Mutation checks

None this pass. I wrote no new tests, and the rework changed no logic.

## Invariant check

- State upgrades are never skipped: the migration is `required: yes` and `stateVersion: 5`,
  both unchanged.
- Rules agree across agents: the header documents every subcommand's exit codes and output lines.
- Merging stays gated: no `gh` calls were added.

## Unverified assumptions added

None.

## Out-of-scope findings

None new.
