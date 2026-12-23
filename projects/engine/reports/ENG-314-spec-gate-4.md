# ENG-314 spec gate (report 4)

Read at origin/main plus the ENG-307 branch tip (`eng-307-drive-loop-model`, via its task checkout).

## Checks

- ticket-lint: no errors. One warning, sibling-overlap with ENG-309 on `tests/acceptance/modelcheck.py`. ENG-309 Scope excludes `modelcheck.py` "other than what ENG-307 already made" and only reads its script list as ENG-307's end state. ENG-314 edits `_transition`, `_generate`, and the docstring. The two touch different code and can run in parallel.
- Grounded scope: `scripts/stale-body.py` has `usage()` and the validation block, and the `host, slug = repo.split("/", 1)` line (194). ENG-307's `modelcheck.py` has `_transition` (fixed key tuple, so `impls` is rejected as unknown today), `_generate` (makes `sh` and `py` tests for every transition), `run_path`, and the "One test per transition and impl" docstring. `Transition` is a frozen dataclass, so adding a field is clean. The model JSON, `test_stale_body_model.py`, `UsageTest`, `BAD_MODELS`, `GeneratedTestsTest`, and `edited_models` exist.
- Testable criteria: each has an observable outcome and none pins a stale count or list. Existing-test search: nothing outside `modelcheck.py` constructs `Transition(` or pins the generated test count of a model other than the toy. The tests that mention `test_sh_` or `test_py_` (`test_modelcheck.py`, `test_merge_model.py`) use the toy or their own model, which is unmarked. The ticket's rule for existing tests covers them.
- Invariants, contracts, and Decisions: consistent. The ticket leaves the `origin.commit` mechanism alone. Design M7's per-model `retired` flag is out of scope and is not reworked here.
- Risk: standard fits. No `criticalPaths` are set and no strong-model trigger applies.
- On merge: `CONTEXT.md` Key surfaces item is stated, and it is the only item.
- Docs: the ticket searched for stale docs; the only stale text is the `modelcheck.py` docstring, and it is in Scope.
- No throwaway work: ENG-309 does not touch these seams.
- Item 17 does not apply: the ticket adds no rule exception.

## Notes

- Criterion 1's "writes a stderr message naming `stale-body.py`" matches the existing `UsageTest` assertion. The model row's stderr pattern uses the `{script}` placeholder form the other usage inputs use.

## Verdict
verdict: READY
