# ENG-230: Add a size ratchet test for commands/manage.md

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable (adjacent only: the test reads `commands/manage.md`, never edits it)
- **Unverified assumptions**: none
- **LOC estimate**: 30 (one new acceptance test file; no production code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #308 part 1; BACKLOG.md item for the load-budget ratchet; projects/engine/retros/20261212.md Pattern 2

## Context

`commands/manage.md` is loaded into every drive pass's fixed prefix and grew from about 102k to 175k characters over three windows, with no check that stops the next fix from adding to it. A byte-size ratchet holds the file at its current size until the planned split lowers it.

## Scope

- Add `tests/acceptance/test_load_budget.py`, a `unittest` case in the style of its siblings (it imports `PLUGIN_ROOT` from `fixture`, as `test_fetch_wording.py` does).
- The test measures the size of `commands/manage.md` in bytes (the file read as bytes, not decoded characters; the two differ for this file) and compares it with a module-level limit constant of 175146, the file's size at `origin/main` ee92991.
- The comparison lives in a small helper that takes a path and a limit, so a test can drive it with a temporary file just over and exactly at a limit, apart from the real file.
- The failure message names the file, its size, the limit, and says that a change which grows the file must instead lower it, and that a split lowers the constant.
- The constant's comment states only the rule: lower it whenever the file shrinks; never raise it.
- Chore: no behavior the owner sees changes and no existing test assertion is edited.

**Out of scope:** the split of `commands/manage.md` itself; budgets for other command, agent, or pipeline files; any assertion on the file's wording; the ~81k-token prefix measurement; docs changes (no doc names this test).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `commands/manage.md` at its current size, the new test passes under `python3 -m unittest discover -s tests/acceptance`.
- [ ] A test of the helper shows a file one byte over the limit fails and a file exactly at the limit passes; a test fails if the comparison is `>=` or if the size is taken in decoded characters (use a file with multibyte characters whose character count is under the limit and byte count over it).
- [ ] The real-file test fails when a byte is appended to `commands/manage.md` (mutation check in a scratch checkout) and the failure message names the file, its size, and the limit.
- [ ] Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
