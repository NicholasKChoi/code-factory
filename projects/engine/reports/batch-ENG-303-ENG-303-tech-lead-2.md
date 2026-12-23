# Tech-lead gate: batch ENG-303-ENG-303

Decision: no blockers, no untested hotspots. Opened one draft PR.

PR #397 https://github.com/NicholasKChoi/code-factory/pull/397 (base main), new, head 69fe24b99b5c2f146a459527899d2d391db05d3e.

## Merge risk
**medium** - changes a script's name and path that three prompts call; backward-compatible in behavior and a revert restores the `.sh` and the call lines, and no `criticalPaths` symbol is touched.

## Review focus
- `scripts/mutation-items.py:99-115` - a failed git command treated as an empty diff would let a record pass - pinned by `tests/acceptance/test_mutation_items_port.py`: test_a_failed_git_command_is_not_an_empty_diff
- `scripts/mutation-items.py:56-61` - the `-I` isolation of the old heredocs: a stdlib-named sibling file could shadow an import - pinned by `tests/acceptance/test_mutation_items_port.py`: test_a_stdlib_named_module_beside_the_script_is_not_imported

## Reviewed
Range 2c1610790a35..69fe24b99b5c, 11 files, +1825/-404 (mostly the model JSON and tests). The PR description names the two divergences from the `.sh`: `--skip-item --` no longer crashes, and a `check` listing over about 128 KB no longer fails with "Argument list too long".

## Notes
No non-blocking notes.

## Verdict

verdict: OPENED
pr: ENG-303 397 69fe24b99b5c2f146a459527899d2d391db05d3e new
