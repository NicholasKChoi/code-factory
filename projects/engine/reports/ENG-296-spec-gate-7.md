# ENG-296 spec-gate report 7

Read at `origin/main` (fetched). `ticket-lint.py` exited 0 with warnings only. No scratch checkout was made. Re-spec 2 closed every gap in report 4 (the exit-3 model, the docstring wording, per-call fail-closed rows, the code-repo-intact criterion, the unlink mechanism, and the default mount table). I re-checked each against the base.

## Notes

- Lint `sibling-overlap` with ENG-295: the shared `worktree:` line and the init-state header are handled by "edit whichever file exists", and ENG-295 says the same. Parallel is fine.
- Lint `code-search` on criteria 10 and 12: neither is a code search. Criterion 10 is a test run plus a reader search. Criterion 12 is the pre-existing-tests rule plus lint.
- Base facts confirmed. `scripts/migrate-state.sh` matches the ticket's description. `scripts/init-state.sh:23` is the only other mention of `migrate-state.sh`, apart from migration 001's extensionless `resolve migrate-state`. Migration 001 already has the `.py`-else-`.sh` resolver. `CODE_FACTORY_MOUNTINFO` already exists in `scripts/checkout.sh` (lines 55 and 870). `FakePlugin` exists in `tests/acceptance/test_state_clone_migration.py`.
- `modelcheck.py` rejects an `exits` code that no transition uses (line 230), so leaving `3` out of the model is consistent. Its transition `stderr` is a pattern list, so "non-empty stderr" is expressible as a catch-all pattern.
- The `.sh` runs `git reset -q` after the move, and `set -e` makes it fatal. The ticket's "no other `|| true` equivalent" keeps that, so the port must not swallow it. No test exercises it. It is not a named hotspot, so I did not add a gap.
- The exit-3 mount check must run "before any git call". The listed tests observe that only through `<dir>/.git` and `.migrate.*`, so the tests cannot tell it from a check run after the clone. Covered by the gap below if the fixer wants the stub to record calls.

## Spec gaps

- Scope item 3 Tests / criterion 7 - Criterion 7 says a test fails "if the mount line is matched on a prefix of the path", but the Scope test list has only positive mount rows (the line equal to `<dir>/.git`, and the `\040` form). A `.py` that matched by prefix or substring would pass every listed test, and would exit 3 on an unrelated mount. Fix: add negative rows to the seam test. A table listing mount points that are not `<dir>/.git` (a longer path starting with `<dir>/.git`, `<dir>` itself, and a path that differs only by a space) must convert normally and exit 0. Also have the stub `git` on `PATH` record its calls, and assert none ran in the matching-mount case, since the check is "before any git call". [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
