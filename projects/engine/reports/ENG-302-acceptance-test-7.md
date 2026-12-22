# ENG-302 acceptance-test report

Branch eng-302-port-fold-knowledge, tip c8ff891615fd18df12d9bc75d68aa15fb0b51d0e. Task checkout clean at that tip.

## Tests written

None. The diff already adds `tests/acceptance/test_fold_knowledge_model.py` and `tests/acceptance/models/fold-knowledge.json`. They cover every criterion observable through the script boundary:

- Missing and empty-string argument exit 1 with usage naming the script; a directory with no `projects/` exits 1 with the `no projects/` message and writes nothing.
- Root file created with title and marker, or appended under the marker; project source removed (full tree compare).
- CONTEXT routing in three heading cases, with a lookalike heading that must go to PROJECT.md; PROJECT.md created or appended.
- Empty-body and zero-byte files are removed, nothing is appended, and they are listed in `changed:` with the `by hand:` block.
- Two projects in sorted order, with a non-directory entry skipped.
- Rerun after every fold prints `nothing to fold`.
- Origin test: the `.sh` is gone, and the `.py` has the shebang and a docstring without `.sh`.

I judged them thorough. Nothing is uncovered, so I added nothing and no duplicates.

## Run

The harness ran with `run.sh`. `commands.acceptanceSetup` is empty. Results, each OK:

- `test_fold_knowledge_model`: 37 tests.
- `test_allow_coverage`: 20 tests.
- `test_load_budget`: 8 tests.
- `test_model`: 11 tests.
- `test_modelcheck`: 35 tests.
- `test_allow_model`: 21 tests.

Commit SHA: none, no test files were written. Tip stays c8ff891615fd18df12d9bc75d68aa15fb0b51d0e.

## Skipped tests

None. No run printed a skip.

## Mutation checks

None required. I added no test, row, case, or assertion, so no scratch checkout was created, and no tree-record was needed.

## Criteria not expressible

- The criterion that no file in `commands/`, `references/` and the other prompt dirs names `fold-knowledge.sh` is review-checked text. A test of it would assert prompt wording, which CLAUDE.md forbids.

## Failures

None.

## Verdict
verdict: PASS
tip: c8ff891615fd18df12d9bc75d68aa15fb0b51d0e
