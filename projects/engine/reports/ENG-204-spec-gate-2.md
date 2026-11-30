# ENG-204 spec-gate report 2

ticket-lint: no errors or warnings. Base `origin/main`, read directly (no scratch checkout).

## Notes

- Context says no test pins the `directory_state` branches. `tests/acceptance/test_mutation_items.py` `test_submodule_under_a_test_dir_is_hashed_by_its_head` already pins the initialized nested repo's HEAD in the hash. The first half of criterion 4 already holds at the base, so it is a pin, not a regression test. That is acceptable, but the Context sentence is inaccurate.
- The untracked loop in `scripts/mutation-items.sh` does not filter by language, so an untracked directory outside a test dir gets the same noise. The fix as scoped (skip any directory entry) covers it.
- The uninitialized submodule is a tracked gitlink. It reaches `state_hash` through `git diff --name-only`, not the untracked loop, so this ticket's code change does not touch it. Its test needs a committed gitlink (for example `git update-index --add --cacheinfo 160000,<sha>,tests/sub`) with an empty dir.
- The existing `test_directory_symlink_under_a_test_dir_follows_its_target` already covers the hash half of criterion 2.
- Item 3 (open questions): none open. Items 4, 5, 8, 9, 10 and 12 to 17 are fine. Risk `standard` fits a script change with no critical path.

## Spec gaps

- Scope / Acceptance criteria (uninitialized submodule stderr) - Scope asks for cases "pinning stderr and hash" for an uninitialized submodule dir, but no criterion says what stderr is expected. A tracked gitlink path such as `tests/sub` has no extension, so `language()` returns `skip` and the script prints `skipped tests/sub: unrecognized test file kind` today. That line is out of scope, so an implementer would guess whether to assert it, assert empty stderr (which fails), or leave it unpinned. Fix: add a criterion that for an uninitialized submodule dir the script exits 0 and writes no `unreadable` line (the unrecognized-kind line is out of scope and not asserted either way). [mechanical]
- Acceptance criterion 2 - "the `at` hash changes when the link's target changes" is ambiguous. `directory_state` hashes the link's target path (`readlink`), not the target directory's contents. An implementer could read it as a content change and write a test that fails. Fix: reword it as "the `at` hash changes when the link is repointed at a different path". [mechanical]
- LOC estimate vs Scope - the LOC estimate lists `docs/guide.md` wording, but Scope says no doc changes, and the GATES row does not mention skipped entries. Fix: drop `docs/guide.md` from the LOC estimate. Keep the Context `Docs:` line only if the row is to be edited; otherwise remove it, so the ticket does not contradict itself. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=3
