# ENG-307 spec-gate report (4)

Ticket: tickets/ENG-307-drive-loop-model.md (Re-spec 1). Read at `origin/main` (c4a1099); ENG-264, 266, 267 are integrated. `ticket-lint.py` reports no errors. Its warnings are all sibling-overlap, judged below. No scratch checkout was made; I judged from file reads.

## Checked

- Grounding: `modelcheck.py` at the base resolves the path before the builder (`_make_test` passes `path or self._sh_path()` to `_run_transition`). `_generate` gives a `py` impl a fixed `py_path`. The `{script}` check uses `os.path.basename(path)`. The module docstring states what `py` and `sh` run. Item 4's hook matches this. `ToyModel` and `toy_class(SCRIPTS_DIR=...)` exist in `test_modelcheck.py`. `STUB`, `DRIVER_STUB`, `DriveLoopTest.start`, and `driver_plugin` exist in `test_drive_loop.py`. `models/drive-loop.json` is new.
- Header claims in `drive-loop.sh` match the ticket. `plugin_files` holds drive-loop.sh, code-repo.sh, next.sh, discovery.sh, usage-cap.py, run-pass.py, and plugin.py. `plugin_resolved` holds lock and the guards. `plugin_missing` runs before `code-repo` is called. The install-incomplete stop and the `plugin-updated` lease wait on `lock` or `plugin.py` are as described. Both gaps from report 2 are closed.
- The earlier gaps (the `set -e` claim, the hard-coded set, the missing path hook, the unobservable criteria, the lease wait, the port-ticket rule) are each fixed in Re-spec 1.
- Risk `standard` is right: test-only, no `criticalPaths` symbol. Diagram: not needed. On merge `none`. Open questions `none`. Docs: the `modelcheck.py` docstring is in Scope (item 4).
- Sibling-overlap with ENG-269, 270, 271, 289, 290, 291, 292, 293 (`drive-loop.sh`, `test_drive_loop.py`): item 8 states how each keeps the model passing on its own branch, and the callee-name predicates accept both spellings. They can run in parallel. The overlaps on `origin/main`, `plugin.py`, and `modelcheck.py` or `test_modelcheck.py` (ENG-278, 280, 301) are string matches.

## Notes

- Item 8 binds tickets other than ENG-307. Make sure ENG-269, 270, 271, and 289 to 293 carry the "keep the model test passing" duty in their own Scope, or the manager enforces it at review.
- The criterion "tests run once under discover (a test counts them)" and "no test file other than ... is added" are checkable only loosely. The implementer can satisfy them with a small count test or by review of the diff. This is not blocking.

## Verdict
verdict: READY
