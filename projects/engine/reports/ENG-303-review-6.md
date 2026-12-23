# ENG-303 review 6

- Branch `eng-303-port-mutation-items`, tip 69fe24b99b5c2f146a459527899d2d391db05d3e, base `origin/main` 2c1610790a35209e655113371b8a35fe4e1da1ad.
- Review after rework 1. Review 4 bounced tip 69c515745e6948cad7e0835310b257448925b835. The delta `69c51574..69fe24b9` is one commit. It touches `agents/implementer.md`, `agents/review.md`, and `tests/acceptance/test_mutation_items_model.py` (docstring only). `scripts/mutation-items.py`, `test_mutation_items_port.py`, the model JSON, `commands/manage.md`, and the three `SCRIPT` edits are unchanged since review 4, which checked them in full. They are treated as already checked.
- Scratch: `review-eng-303-port-mutation-items`.

## Blocking findings

None.

## Required fixes from review 4

1. `tests/acceptance/test_mutation_items_model.py:6-9`: **landed verbatim**. It is wrapped across lines at word boundaries, and every word matches the given text. The sentence is true:
   - `listed_hash()` (:95-99) runs the live `.py` when it exists, whichever impl is under test.
   - `ITEM = "a.test.ts:1"` (:19) is the item row (:110).
2. `agents/implementer.md:76`, `agents/implementer.md:164`, `agents/review.md:105`: **landed verbatim**. Each line now reads `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`, and nothing else on those lines changed. A grep of `agents/`, `commands/`, `pipelines/`, and `references/` finds every call in the quoted form. The only other mention is a bare `mutation-items.py` name at implementer.md:160, which is prose, not a call.
3. Mutation record: **landed**. `ENG-303-implementer-5.md` keys the seven problem claim rows as `claim ...port.py:72 <problem>`. It adds `claim ...port.py:101` (break `del sys.path[0]` to `pass`, failing :109) and `claim ...port.py:112` (break `if code:` to `if False:`, failing :121). The line numbers match the tip:
   - The port test lines are unchanged.
   - The model rows moved +2, to :194-196, and match `ModelOriginTest`.

The delta touches nothing else.

## Acceptance criteria

1. Model loads and passes, `origin.commit` is the base tip: **pass** (review 4; the delta is docstring only). Run: implementer-5 ran 243 `test_mutation_items*` tests OK.
2. The model covers Scope item 1 and every exit code: **pass** (review 4; unchanged).
3. Listing and hash parity: **pass** (review 4; unchanged).
4. `check` parity, skips, numeric newest: **pass** (review 4; unchanged).
5. No second copy of the script: **pass** (review 4; unchanged).
6. Exit codes and messages name `.py`: **pass** (review 4; unchanged).
7. A failed git command exits 1 with no items: **pass** (review 4; unchanged; its claim row is now recorded).
8. Stdlib-named module isolation: **pass** (review 4; unchanged; its claim row is now recorded).
9. The three existing tests pass with their assertions unchanged: **pass** (review 4; unchanged).
10. No `mutation-items.sh` in the three prompts, and the calls run through `python3`: **pass**. The quoting now matches Scope 3 and `commands/manage.md`.
11. Suite, allow coverage, load budget, `py_compile`: **pass**. I ran `commands.lint` in the scratch at this tip: `bash -n`, py_compile, allow coverage 20 OK, load budget 8 OK, migration-check. The suite result rests on the implementer record.
12. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- Rules agree across agents: **holds**. The three changed calls now use the same quoted form as `commands/manage.md`.
- Plugin paths stay portable: **holds**. Every call keeps `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: **holds**. The script is unchanged since review 4: it only reads a work tree and report files.

## Mutation record

- I ran `mutation-items.sh check <task checkout> origin/main ENG-303-implementer-3.md ENG-303-implementer-5.md`. It printed only the stderr skip line for `models/mutation-items.json`, exit 0. No acceptance-test report exists, so I passed no skips.
- The same call with the branch's `mutation-items.py` printed the same line and exited 0.
- The hash in `7dbf80743206f687` is current at 69fe24b9.
- I read the new and re-keyed claim rows. Each failing line is the assertion that checks that claim (:109, :121, :195, :196), or the `assert_same` assertion (:41/:42) reached from :72.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- The review 4 notes still stand: `--skip-item --` and the argv-length `.sh` failure, both worth naming in the PR description; and the `-I` environment variables.

## Coverage

- Files reviewed: the full delta (three files), checked against the review 4 Required fixes. The rest of the branch was reviewed in full in review 4 and is byte-identical since then.
- No UI: `commands.preview` is empty and the diff has no UI.
- I ran no acceptance tests (role rule).

## Verdict

verdict: APPROVE
tip: 69fe24b99b5c2f146a459527899d2d391db05d3e
