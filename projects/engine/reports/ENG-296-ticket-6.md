# ENG-296 ticket report 6 (Re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md`

## Summary

ENG-296, "Port migrate-state.sh to migrate-state.py behind a total state-machine model", component scripts, Milestone M7, Risk high, about 80 business-logic lines. Depends on ENG-264, ENG-266, ENG-268, ENG-269 (unchanged). This re-spec folds in all six gaps from `reports/ENG-296-spec-gate-4.md` and the owner's answer Q230 A:

- **Model and exit 3 (owner gap, Q230 A).** The model leaves out the mount state, the exit-3 transition, and any `impossible` entry for exit 3, and `exits` does not list `3`. This keeps it loadable, since `load_model` rejects an exit that no transition uses. Scope says this departs from the design's `exits` row for this one model by the owner's decision, and that the shared model checker and its tests stay unchanged. Criteria 1 and 7 were reworded.
- **Docstring (mechanical).** The docstring's "older init-state.sh" now names whichever init-state script exists. The criterion now reads "names `migrate-state.py` and not `migrate-state.sh`".
- **Fail closed (mechanical).** A table-driven test now fails each pre-move git call in turn through a stub `git` on `PATH`: the clone, `remote set-url`, `remote remove`, `config branch.<b>.remote`, and `config branch.<b>.merge`.
- **Admin-dir hotspot.** Scope states the removal target is the `--git-dir` path only. A new criterion requires that the code repo's refs and `git status` still work, and that a second worktree's admin dir and checkout survive.
- **Unremovable `.git` mechanism.** The test imports the `.py` and runs its entry function in process, with the removal of `<dir>/.git` patched to raise EBUSY. Scope now requires the file to be importable, with an entry function and a mount-lookup function. The cleanup-line case also has a named mechanism: the code repo's `.git/worktrees` is set to mode 0555 and restored afterwards. Tests run as uid 1000, so the chmod does block the removal.
- **Default mount table.** A test calls the lookup function with an environment mapping that has no `CODE_FACTORY_MOUNTINFO` and with `open` patched. It must open `/proc/self/mountinfo` by default, the named file when the variable is set, and report no mount for a missing file, which matches the base's `-r` check.

Also folded in from the gate's notes:
- The seam reuses `CODE_FACTORY_MOUNTINFO`, the name and contract the checkout script already uses.
- The migration-001 test reuses `FakePlugin` from `tests/acceptance/test_state_clone_migration.py`.
- Scope now states that migration 001 needs no edit (verified at the base).

## Diagrams

None. The change is in one component outside the core control loop.

## Open questions

None. Q230 was answered. It was never listed on the ticket, so there was nothing to delete.

## Overlap

- `ticket-lint` gives a `sibling-overlap` warning with ENG-295, the init-state port, on `scripts/init-state.{sh,py}` and `scripts/migrate-state.{sh,py}`. It stands for the reason spec-gate 4 accepted: both tickets edit the shared `worktree:` line in whichever init-state file exists, whichever lands second makes it read `migrate-state.py`, and ENG-295's model accepts either name. The two can run in parallel.
- `ticket-lint` also gives `code-search` warnings on two criteria. They are test runs (a test asserts that the `.sh` is absent and the `.py` exists; a test runs init-state), not code searches. Spec-gate 4 judged them the same way.
- I removed the path names `tests/acceptance/modelcheck.py`, `test_modelcheck.py`, and `scripts/checkout.sh` from Scope, because naming them created new false overlaps with ENG-278, ENG-280, ENG-281, ENG-283, and ENG-307. Scope now refers to them only to say they stay unchanged, or to cite the seam name.

Lint: `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with only the warnings above. A `high` ticket skips the self-check, because spec-gate runs it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md
risk: high
questions: 0
