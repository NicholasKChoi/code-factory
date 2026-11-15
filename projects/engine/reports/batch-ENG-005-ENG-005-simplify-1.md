# ENG-005 simplify pass 1

Verdict: no trim. Tip unchanged: d3638a81faca45e3cee4b3918ae2fa42f3fb8703. Nothing committed or pushed.

Reviewed `git diff origin/main` (CHANGELOG.md, migrations/005-task-clones.sh, scripts/checkout.sh, templates/REPO.md, tests/acceptance files) against common.md, CLAUDE.md, and the style sources.

- Reuse: `load_factory`/`load_origin` and `drop_origin_refs`/`set_clone_config` already factor the shared clone logic out of `clone_into_tmp`. No duplication left.
- Comments: each one records a constraint or ordering (admin-dir guard, restore of the .git file, allow.sh before convert). None restates code.
- Code shape: no single-call helper with a longer doc than body. `remove_admin_dir` is used 2 times; `mount_points` has a real fallback.
- Efficiency: no issue worth changing.
- Acceptance assertions left untouched.

Checks run in the worktree: lint (bash -n on scripts and migrations, py_compile) OK; unit (`python3 -m unittest discover -s bot/tests`) 71 tests OK, 18 skipped. Worktree clean.
